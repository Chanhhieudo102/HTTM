import gc
import time

import torch
import torch.distributed as dist

from .common import read_json


def rank():
    return dist.get_rank() if dist.is_initialized() else 0


def world_size():
    return dist.get_world_size() if dist.is_initialized() else 1


def primary(fn, *args, **kwargs):
    value = [fn(*args, **kwargs) if rank() == 0 else None]
    if world_size() > 1:
        dist.broadcast_object_list(value, src=0)
    return value[0]


def read_if_exists(path):
    return read_json(path) if path.exists() else None


def max_across_ranks(values, device):
    tensor = torch.tensor(values, dtype=torch.float64, device=device)
    if world_size() > 1:
        dist.all_reduce(tensor, op=dist.ReduceOp.MAX)
    return tensor.tolist()


class NoFeasibleBatch(RuntimeError):
    def __init__(self, trials):
        super().__init__("No tested batch fits the memory target. Try a smaller manual batch.")
        self.trials = trials


def benchmark_batches(candidates, trial, warmup, cleanup, samples, device, vram_fraction):
    """Measure identical work on all ranks and use the slowest GPU's time."""
    if device.type != "cuda":
        raise ValueError("Automatic batch tuning requires CUDA. Set a fixed batch size for CPU tests.")
    rows = []
    for size in candidates:
        gc.collect()
        torch.cuda.empty_cache()
        free, capacity = torch.cuda.mem_get_info(device)
        external = max(0, capacity - free - torch.cuda.memory_reserved(device))
        torch.cuda.reset_peak_memory_stats(device)
        seconds, oom = 0.0, 0
        try:
            warmup(size)
            torch.cuda.synchronize(device)
            started = time.perf_counter()
            trial(size)
            torch.cuda.synchronize(device)
            seconds = time.perf_counter() - started
        except torch.cuda.OutOfMemoryError:
            oom = 1
        finally:
            peak_bytes = torch.cuda.max_memory_reserved(device)
            cleanup()
        if oom:
            gc.collect()
            torch.cuda.empty_cache()
        seconds, fraction, peak, failed = max_across_ranks(
            (seconds, (peak_bytes + external) / capacity, peak_bytes / 2**20, oom), device,
        )
        rate = samples / seconds if not failed and seconds else None
        row = {
            "batch_per_gpu": size, "samples_per_second": rate,
            "peak_reserved_mib_per_gpu": peak, "vram_fraction": fraction,
            "status": "OOM" if failed else "OK" if fraction <= vram_fraction else "VRAM limit",
        }
        rows.append(row)
        if rank() == 0:
            speed = f"{rate:.1f} samples/s" if rate is not None else "unavailable"
            print(f"  batch/GPU={size:>2}: {speed}, {row['status']}", flush=True)
        if failed:
            break
    valid = [row for row in rows if row["status"] == "OK" and row["samples_per_second"] is not None]
    torch.cuda.empty_cache()
    if not valid:
        raise NoFeasibleBatch(rows)
    fastest = max(valid, key=lambda row: row["samples_per_second"])
    return fastest["batch_per_gpu"], rows
