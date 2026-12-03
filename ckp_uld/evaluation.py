import csv
import importlib.metadata
import os
import random
import re
import string
import time
from collections import Counter

import torch
from tqdm.auto import tqdm

from .common import atomic_output, json_line, read_json, read_jsonl, write_json, write_jsonl
from .data import text_key
from .modeling import generate_batch
from .parallel import benchmark_batches, primary, rank, read_if_exists, world_size


def normalized_answer(text):
    text = text.lower().translate(str.maketrans("", "", string.punctuation))
    return " ".join(re.sub(r"\b(a|an|the)\b", " ", text).split())


def qed_scores(prediction, refs):
    prediction = normalized_answer(prediction)
    if not prediction:
        return 0.0, 0.0
    guess = prediction.split()
    f1, exact = 0.0, 0.0
    for ref in refs:
        expected = normalized_answer(ref)
        terms = expected.split()
        shared = sum((Counter(guess) & Counter(terms)).values())
        f1 = max(f1, 200.0 * shared / (len(guess) + len(terms)))
        exact = max(exact, 100.0 * (prediction == expected))
    return f1, exact


def generation_batch(run, model, tokenizer, role, rows, device):
    path = run.root / "performance" / f"{role}_generation_batches.json"
    cached = primary(read_if_exists, path)
    if cached is not None:
        return cached["selected_batch_per_gpu"]
    size, measurements = run.generation_batch_size, []
    if not size:
        ordered = sorted(rows, key=lambda row: len(row["prompt_ids"][role]))
        sample_count = min(64 * world_size(), len(ordered))
        indices = [i * (len(ordered) - 1) // max(1, sample_count - 1) for i in range(sample_count)]
        sample = [ordered[index] for index in indices][rank()::world_size()]
        candidates = [batch for batch in (4, 8, 16, 32, 64) if batch * world_size() <= sample_count] or [1]

        def exercise(batch, prompts):
            for offset in range(0, len(prompts), batch):
                generate_batch(model, tokenizer, role, prompts[offset:offset + batch], run.limits[1], device)

        if rank() == 0:
            print(f"Tuning {role} greedy generation batch", flush=True)
        size, measurements = benchmark_batches(
            candidates, lambda batch: exercise(batch, sample), lambda batch: exercise(batch, sample[-batch:]),
            lambda: None, sample_count, device, run.vram_fraction,
        )
    primary(write_json, path, {
        "selected_batch_per_gpu": size, "gpus": world_size(),
        "mode": "manual" if run.generation_batch_size else "auto", "trials": measurements,
    })
    return size


def generate_shard(model, tokenizer, role, rows, answer_cap, device, path, batch_size):
    """Retain each rank's progress if a notebook disconnects during generation."""
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".partial.jsonl")
    if partial.exists():
        with partial.open("r+b") as handle:
            payload = handle.read()
            if payload and not payload.endswith(b"\n"):
                handle.truncate(payload.rfind(b"\n") + 1)
    existing = path if path.exists() else partial
    records = read_jsonl(existing) if existing.exists() else []
    ids = [row["id"] for row in rows]
    if [record["id"] for record in records] != ids[:len(records)]:
        raise ValueError(f"Prediction IDs do not match the locked data in {existing}.")
    if path.exists():
        if len(records) != len(rows):
            raise ValueError(f"Completed predictions are incomplete: {path}")
        return
    model.eval()
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats(device)
    with partial.open("a", encoding="utf-8", newline="\n") as handle:
        offset = len(records)
        with tqdm(total=len(rows), initial=offset, desc=f"{path.parent.name} GPU 0", disable=rank() != 0) as progress:
            while offset < len(rows):
                batch = rows[offset:offset + batch_size]
                start = time.perf_counter()
                out_of_memory = False
                try:
                    predictions = generate_batch(model, tokenizer, role, batch, answer_cap, device)
                except torch.cuda.OutOfMemoryError:
                    if batch_size == 1:
                        raise
                    out_of_memory = True
                if out_of_memory:
                    batch_size = max(1, batch_size // 2)
                    torch.cuda.empty_cache()
                    continue
                elapsed = (time.perf_counter() - start) / len(batch)
                peak = torch.cuda.max_memory_allocated(device) / 2**20 if device.type == "cuda" else None
                handle.writelines(
                    json_line(dict(prediction, id=row["id"], seconds=elapsed, peak_vram_mib=peak, gpu_rank=rank()))
                    for row, prediction in zip(batch, predictions)
                )
                handle.flush()
                offset += len(batch)
                progress.update(len(batch))
    os.replace(partial, path)


def generate_records(run, model, tokenizer, role, rows, device, path):
    if primary(path.exists):
        return read_jsonl(path) if rank() == 0 else None
    batch_size = generation_batch(run, model, tokenizer, role, rows, device)
    ordered = sorted(rows, key=lambda row: len(row["prompt_ids"][role]))
    shards = [path.with_name(f"{path.stem}.rank{index}.jsonl") for index in range(world_size())]
    generate_shard(model, tokenizer, role, ordered[rank()::world_size()], run.limits[1], device,
                   shards[rank()], batch_size)
    if world_size() > 1:
        torch.distributed.barrier()

    def merge():
        records = [record for shard in shards for record in read_jsonl(shard)]
        by_id = {record["id"]: record for record in records}
        ids = [row["id"] for row in rows]
        if len(records) != len(ids) or set(by_id) != set(ids):
            raise ValueError("Multi-GPU prediction IDs are missing, extra or duplicated.")
        write_jsonl(path, [by_id[identifier] for identifier in ids])
        for shard in shards:
            shard.unlink(missing_ok=True)

    primary(merge)
    return read_jsonl(path) if rank() == 0 else None


def generation_seconds(records):
    by_rank = Counter()
    for row in records:
        by_rank[row.get("gpu_rank", 0)] += row["seconds"]
    return max(by_rank.values(), default=0.0)


class AnswerMetric:
    def __init__(self, dataset, device="cpu"):
        self.dataset = dataset
        self.device = device
        self.bert = None
        self.rouge = None

    @property
    def names(self):
        return ("token_f1", "exact_match") if self.dataset == "qed" else ("bertscore_f1", "rouge_l")

    def score(self, rows, predictions):
        if len(rows) != len(predictions) or any(row["id"] != pred["id"] for row, pred in zip(rows, predictions)):
            raise ValueError("Expected one prediction for every reference ID in order.")
        if self.dataset == "qed":
            values = [qed_scores(pred["prediction"], row["references"]) for row, pred in zip(rows, predictions)]
            definition = {"token_f1_max_over_gold": True, "scale": "0–100"}
        else:
            values, definition = self.pubmed_scores(rows, predictions)

        primary, secondary = self.names
        scored = []
        for row, pred, (first, second) in zip(rows, predictions, values):
            prediction = pred["prediction"]
            valid = bool(prediction) and not pred["hit_length_limit"]
            if self.dataset == "qed":
                valid = valid and len(prediction.splitlines()) == 1
            scored.append(dict(pred, references=row["references"], format_valid=valid, **{primary: first, secondary: second}))
        count = len(scored)
        summary = {
            "n": count,
            "primary_metric": primary,
            "secondary_metric": secondary,
            primary: sum(row[primary] for row in scored) / count,
            secondary: sum(row[secondary] for row in scored) / count,
            "format_rate": sum(row["format_valid"] for row in scored) / count,
            "empty_count": sum(not row["prediction"] for row in scored),
            "length_limit_count": sum(row["hit_length_limit"] for row in scored),
            "generation_seconds": generation_seconds(scored),
            "metric_settings": definition,
        }
        if self.dataset == "qed":
            summary["extractive_rate"] = sum(
                bool(pred["prediction"]) and text_key(pred["prediction"]) in text_key(row["context"])
                for row, pred in zip(rows, predictions)
            ) / count
        return summary, scored

    def pubmed_scores(self, rows, predictions):
        from bert_score import BERTScorer
        from rouge_score.rouge_scorer import RougeScorer

        if self.bert is None:
            self.bert = BERTScorer(
                model_type="roberta-base", num_layers=10, lang="en", idf=False,
                rescale_with_baseline=False, batch_size=16, device=self.device,
            )
            self.rouge = RougeScorer(["rougeL"], use_stemmer=True)
        refs = [row["references"][0] for row in rows]
        texts = [row["prediction"] for row in predictions]
        matches = [index for index, text in enumerate(texts) if text]
        bert_scores = [0.0] * len(texts)
        if matches:
            _, _, f1 = self.bert.score([texts[i] for i in matches], [refs[i] for i in matches])
            for index, score in zip(matches, f1.tolist()):
                bert_scores[index] = score * 100
        values = [
            (score, 100 * self.rouge.score(ref, text)["rougeL"].fmeasure)
            for ref, text, score in zip(refs, texts, bert_scores)
        ]
        return values, {
            "model": "roberta-base", "layer": 10, "rescale_with_baseline": False, "idf": False,
            "bertscore_version": importlib.metadata.version("bert-score"),
            "rouge_score_version": importlib.metadata.version("rouge-score"),
            "bertscore_hash": self.bert.hash, "rouge_use_stemmer": True, "scale": "F1 × 100",
        }


def evaluate_variant(model, tokenizer, role, rows, run, device, folder, metric):
    summary_path = folder / "metrics.json"
    predictions = generate_records(run, model, tokenizer, role, rows, device, folder / "predictions.jsonl")

    def score():
        summary, scored = metric.score(rows, predictions)
        summary["generation_peak_vram_mib"] = max(
            (row["peak_vram_mib"] for row in predictions if row.get("peak_vram_mib") is not None), default=None,
        )
        write_jsonl(folder / "scored.jsonl", scored)
        write_json(summary_path, summary)
        return summary

    return primary(score)


def paired_interval(raw, uld, key, seed, repeats=1000):
    if [row["id"] for row in raw] != [row["id"] for row in uld]:
        raise ValueError("Paired scores must use the same evaluation IDs.")
    deltas = [right[key] - left[key] for left, right in zip(raw, uld)]
    rng = random.Random(seed)
    size = len(deltas)
    draws = sorted(sum(rng.choices(deltas, k=size)) / size for _ in range(repeats))
    return [draws[int(0.025 * repeats)], draws[int(0.975 * repeats) - 1]]


def write_table(path, rows):
    with atomic_output(path) as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
