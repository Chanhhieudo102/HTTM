import math
import os
import random
import re
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import torch
import torch.distributed as dist
from tqdm.auto import tqdm

from .common import bind_json, read_json, write_json
from .modeling import Sequence, batch_objective
from .parallel import (
    NoFeasibleBatch, benchmark_batches, max_across_ranks, primary, rank, read_if_exists, world_size,
)


@dataclass(frozen=True)
class FitConfig:
    seed: int
    learning_rate: float
    epochs: int
    accumulation: int
    save_every: int
    max_steps: int | None = None
    batch_size: int = 1


@dataclass(frozen=True)
class Example:
    id: str
    target: Sequence
    teacher: Sequence | None = None


def seed_all(seed):
    random.seed(seed)
    torch.random.default_generator.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)


def capture_rng(device):
    return {
        "python": random.getstate(),
        "torch": torch.get_rng_state(),
        "cuda": torch.cuda.get_rng_state(device) if device.type == "cuda" else None,
    }


def restore_rng(state, device):
    random.setstate(state["python"])
    torch.set_rng_state(state["torch"])
    if device.type == "cuda":
        torch.cuda.set_rng_state(state["cuda"], device)


def checkpoint_path(folder, step):
    return folder / "checkpoints" / f"step_{step:06d}"


def latest_checkpoint(folder):
    checkpoints = folder / "checkpoints"
    if not checkpoints.exists():
        return None
    candidates = [path for path in checkpoints.iterdir() if path.is_dir() and re.fullmatch(r"step_\d{6}", path.name)]
    return max(candidates, default=None)


def save_checkpoint(folder, step, model, optimizer, scheduler, scaler, state, rng_by_rank):
    path = checkpoint_path(folder, step)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="pending_", dir=path.parent) as temp:
        staging = Path(temp)
        model.save_pretrained(staging / "adapter", safe_serialization=True, save_embedding_layers=False)
        torch.save({
            "optimizer": optimizer.state_dict(),
            "scheduler": scheduler.state_dict(),
            "scaler": scaler.state_dict(),
            "rng_by_rank": rng_by_rank,
            "step": step,
        }, staging / "training_state.pt")
        write_json(staging / "progress.json", state)
        os.replace(staging, path)


def restore_checkpoint(checkpoint, optimizer, scheduler, scaler, device):
    state = torch.load(checkpoint / "training_state.pt", map_location="cpu", weights_only=True)
    optimizer.load_state_dict(state["optimizer"])
    scheduler.load_state_dict(state["scheduler"])
    scaler.load_state_dict(state["scaler"])
    rng = state["rng_by_rank"]
    if len(rng) != world_size():
        raise ValueError("Resume this checkpoint with the original process count.")
    restore_rng(rng[rank()], device)
    progress = read_json(checkpoint / "progress.json")
    if state["step"] != len(progress["history"]) or int(checkpoint.name.split("_")[-1]) != state["step"]:
        raise ValueError(f"Checkpoint state and step disagree: {checkpoint}")
    return state["step"], progress


def local_backward(model, teacher, group, device, scaler, weight, batch_size, example_count):
    stats = torch.zeros(5, dtype=torch.float32, device=device)
    scaler.scale(stats[0])  # Initialize the scaler even if this rank gets no examples in the tail.
    for start in range(0, len(group), batch_size):
        batch = group[start:start + batch_size]
        with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=scaler.is_enabled()):
            loss, ce, uld, count = batch_objective(
                model, [example.target for example in batch], device, teacher=teacher,
                teacher_encodings=[example.teacher for example in batch], weight=weight,
            )
        size = len(batch)
        scaler.scale(loss * (size / example_count)).backward()
        stats[0].add_(loss.detach() * size)
        stats[1].add_(ce.detach() * size)
        if uld is not None:
            stats[2].add_(uld.detach() * size)
            stats[3].add_(count)
            stats[4].add_(sum(example.target.content_length != example.teacher.content_length for example in batch))
    return stats


def reduce_gradients(trainable, stats):
    if world_size() == 1:
        return stats
    # Pack only LoRA gradients and the metrics. Frozen 4-bit weights stay local.
    packed = torch.cat([stats, *(
        (p.grad if p.grad is not None else torch.zeros_like(p)).reshape(-1)
        for p in trainable
    )])
    dist.all_reduce(packed, op=dist.ReduceOp.SUM)
    offset = stats.numel()
    for parameter in trainable:
        count = parameter.numel()
        parameter.grad = packed[offset:offset + count].view_as(parameter)
        offset += count
    return packed[:stats.numel()]


def optimizer_update(model, teacher, group, optimizer, scaler, trainable, device, weight, batch_size=1):
    amp = scaler.is_enabled()
    rng = capture_rng(device) if amp else None
    local_group = group[rank()::world_size()]
    for attempt in range(8):
        if attempt:
            restore_rng(rng, device)
        optimizer.zero_grad(set_to_none=True)
        stats = local_backward(model, teacher, local_group, device, scaler, weight, batch_size, len(group))
        total, ce_total, uld_total, aligned, unequal_lengths = reduce_gradients(trainable, stats).tolist()
        if not math.isfinite(total):
            raise FloatingPointError(f"Non-finite loss for IDs {[example.id for example in group]}.")
        scaler.unscale_(optimizer)
        grad = torch.nn.utils.clip_grad_norm_(trainable, 1.0, error_if_nonfinite=not amp)
        grad_norm = grad.item()
        old_scale = scaler.get_scale()
        if not math.isfinite(grad_norm) and all(
            parameter.grad is None or torch.isfinite(parameter.grad).all().item() for parameter in trainable
        ):
            raise FloatingPointError("Gradient norm overflowed with finite individual gradients.")
        scaler.step(optimizer)
        scaler.update()
        if scaler.get_scale() >= old_scale:
            if not math.isfinite(grad_norm) or grad_norm == 0:
                raise FloatingPointError("No finite, nonzero gradient reached the trainable parameters.")
            optimizer.zero_grad(set_to_none=True)
            return {
                "ce": ce_total / len(group), "uld": uld_total / len(group) if teacher is not None else None,
                "loss": total / len(group), "examples": len(group), "grad_norm": grad_norm,
                "aligned_answer_tokens": int(aligned), "examples_with_unequal_answer_lengths": int(unequal_lengths),
                "fp16_overflow_retries": attempt,
            }
    raise FloatingPointError("FP16 gradient scaling could not recover after eight attempts.")


def training_batch(run, role, model, teacher, examples, device):
    path = run.root / "performance" / f"{role}_train_batches.json"
    cached = primary(read_if_exists, path)
    if cached is not None:
        return cached["selected_batch_per_gpu"]
    size = run.batch_size
    measurements = []
    if not size:
        if role == "student" and teacher is None:
            raise RuntimeError("Run CE + ULD first to tune the common student batch.")
        local_target = run.global_batch_size // world_size()
        candidates = [size for size in (1, 2, 4, 8, 16, 32) if local_target % size == 0]
        fallback = [candidate for candidate in candidates if candidate < 4 and local_target >= 16]
        candidates = [candidate for candidate in candidates if candidate not in fallback]
        ordered = sorted(examples, key=lambda ex: max(len(ex.target.ids), len(ex.teacher.ids) if ex.teacher else 0))
        group_size = run.global_batch_size
        shuffled = list(examples)
        random.Random(run.seed).shuffle(shuffled)

        def shard(source):
            return [source[i % len(source)] for i in range(group_size)][rank()::world_size()]

        typical = shard(shuffled[:group_size])
        long = shard(ordered[-group_size:])
        objectives = (None, teacher) if role == "student" else (None,)
        rng = capture_rng(device)
        model.train()
        scaler = torch.amp.GradScaler(device.type, init_scale=1024.0)

        def exercise(micro_batch, groups):
            for objective_teacher in objectives:
                for group in groups:
                    model.zero_grad(set_to_none=True)
                    local_backward(model, objective_teacher, group, device, scaler, run.uld_weight,
                                   micro_batch, group_size)

        if rank() == 0:
            print(f"Tuning {role} training batch at global batch {group_size}", flush=True)

        def benchmark(sizes):
            return benchmark_batches(
                sizes, lambda batch: exercise(batch, (typical, long)),
                lambda batch: exercise(batch, (typical[:batch],)),
                lambda: model.zero_grad(set_to_none=True),
                2 * group_size * len(objectives), device, run.vram_fraction,
            )

        try:
            size, measurements = benchmark(candidates)
        except NoFeasibleBatch as error:
            if not fallback:
                raise
            size, smaller_trials = benchmark(fallback)
            measurements = error.trials + smaller_trials
        finally:
            restore_rng(rng, device)
    primary(write_json, path, {
        "selected_batch_per_gpu": size, "grad_accum_steps": run.accumulation(size),
        "effective_batch_size": run.effective_batch_size, "gpus": world_size(),
        "mode": "manual" if run.batch_size else "auto", "trials": measurements,
    })
    return size


def fit(folder, model, examples, config, device, *, weight=1.5, teacher=None, checkpoint=None, pause_at=None):
    from transformers import get_linear_schedule_with_warmup

    if not examples:
        raise ValueError("No eligible training examples.")
    if min(config.batch_size, config.accumulation, config.epochs) < 1:
        raise ValueError("Batch size, accumulation and epochs must be positive.")
    if teacher is not None and (teacher.training or any(p.requires_grad for p in teacher.parameters())):
        raise ValueError("The ULD teacher must be in eval mode with every parameter frozen.")
    trainable = [p for p in model.parameters() if p.requires_grad]
    if not trainable or any(p.dtype != torch.float32 for p in trainable):
        raise ValueError("Expected trainable FP32 adapter parameters.")
    update_size = config.batch_size * config.accumulation * world_size()
    updates_per_epoch = math.ceil(len(examples) / update_size)
    total_updates = updates_per_epoch * config.epochs
    if config.max_steps is not None:
        total_updates = min(total_updates, config.max_steps)
    limit = total_updates if pause_at is None or total_updates < 2 else min(total_updates - 1, pause_at)
    candidates = list(range(updates_per_epoch, total_updates, updates_per_epoch)) + [total_updates]
    schedule = dict(asdict(config), total_updates=total_updates, world_size=world_size(),
                    effective_batch_size=update_size)
    primary(bind_json, folder / "schedule.json", schedule)
    optimizer = torch.optim.AdamW(trainable, lr=config.learning_rate, weight_decay=0.0)
    scheduler = get_linear_schedule_with_warmup(optimizer, max(0, int(total_updates * 0.05)), total_updates)
    scaler = torch.amp.GradScaler(device.type, enabled=device.type == "cuda", init_scale=1024.0)
    seed_all(config.seed + rank())
    step = 0
    progress = {"history": [], "resume_from_steps": [], "peak_vram_mib": None}
    if checkpoint is not None:
        step, progress = restore_checkpoint(checkpoint, optimizer, scheduler, scaler, device)
        if step < limit:
            progress["resume_from_steps"].append(step)
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)

    model.train()
    active_epoch = None
    for current in tqdm(range(step, limit), initial=step, total=limit, desc=folder.parent.name + " optimizer",
                        disable=rank() != 0):
        epoch, batch = divmod(current, updates_per_epoch)
        if active_epoch != epoch:
            order = list(range(len(examples)))
            random.Random(config.seed + epoch).shuffle(order)
            active_epoch = epoch
        start = batch * update_size
        group = [examples[index] for index in order[start:start + update_size]]
        used_lr = optimizer.param_groups[0]["lr"]
        started = time.perf_counter()
        log = optimizer_update(
            model, teacher, group, optimizer, scaler, trainable, device, weight, batch_size=config.batch_size,
        )
        scheduler.step()
        step = current + 1
        progress["history"].append(dict(log, step=step, epoch=epoch + 1, learning_rate=used_lr, seconds=time.perf_counter() - started))
        if step % config.save_every == 0 or step in candidates or step == limit:
            local_rng = capture_rng(device)
            rng_by_rank = [None] * world_size() if rank() == 0 else None
            if world_size() > 1:
                dist.gather_object(local_rng, rng_by_rank, dst=0)
            else:
                rng_by_rank[0] = local_rng
            if device.type == "cuda":
                peak, = max_across_ranks((torch.cuda.max_memory_allocated(device) / 2**20,), device)
                progress["peak_vram_mib"] = max(peak, progress["peak_vram_mib"] or 0)
            primary(save_checkpoint, folder, step, model, optimizer, scheduler, scaler, progress, rng_by_rank)

    result = {
        "complete": step == total_updates, "steps": step, "planned_steps": total_updates,
        "candidate_steps": candidates, "training_examples": len(examples),
        "optimizer_seconds": sum(item["seconds"] for item in progress["history"]),
        "trainable_parameters": sum(p.numel() for p in trainable), **progress,
    }
    if result["complete"]:
        primary(write_json, folder / "fit_report.json", result)
    return result
