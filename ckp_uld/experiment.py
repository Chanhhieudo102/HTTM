import importlib.metadata
from collections import Counter
from contextlib import nullcontext

import torch
from filelock import FileLock
from tqdm.auto import tqdm

from .common import (
    GREEDY_DECODING, METHODS, PUBMEDQA_PAPER_TRAIN_SIZE, SMOKE_MAX_STEPS, bind_json, load_split,
    read_json, read_jsonl, sha256, write_json, write_jsonl, write_splits,
)
from .data import prepare_splits
from .evaluation import AnswerMetric, evaluate_variant, generate_records, generation_seconds, paired_interval, write_table
from .modeling import (
    check_boundaries, completion_ids, end_token, fit_prompt, fixed_sequence, load_model,
    load_tokenizer, prompt_text, release_memory, require_cuda, resolve_backbones,
)
from .parallel import primary, rank, read_if_exists, world_size
from .training import Example, FitConfig, checkpoint_path, fit, latest_checkpoint, seed_all, training_batch


def stage_lock(run, name):
    if rank() != 0:
        return nullcontext()
    run.root.mkdir(parents=True, exist_ok=True)
    return FileLock(str(run.root / f".{name}.lock"), timeout=1)


def prepare_data(run):
    with stage_lock(run, "prepare"):
        run.bind()
        return prepare_splits(run)


def prepare_prompts(run, token=False):
    with stage_lock(run, "prepare"):
        run.bind()
        source = prepare_splits(run)
        folder = run.root / "prompts"
        if (folder / "manifest.json").exists():
            return read_json(folder / "manifest.json")
        models = resolve_backbones(run, token)
        tokenizers = {
            role: load_tokenizer(backbone, token=token if role == "teacher" else False)
            for role, backbone in models.items()
        }
        splits, stats = {}, {}
        for split in source["splits"]:
            if run.smoke and split == "test":
                continue
            if split == "train_reserve" and run.pubmedqa_train_size < PUBMEDQA_PAPER_TRAIN_SIZE:
                continue
            rows = load_split(run.root / "splits", split)
            splits[split] = [fit_prompt(row, run, tokenizers) for row in tqdm(rows, desc=f"Prepare {split} prompts")]
            prepared = splits[split]
            stats[split] = {
                "count": len(prepared),
                "truncated_contexts": sum(row["context_truncated"] for row in prepared),
                "truncation_rate": sum(row["context_truncated"] for row in prepared) / len(prepared),
            }
            if run.dataset == "qed":
                stats[split]["gold_visible_rate"] = sum(row["gold_visible"] for row in prepared) / len(prepared)
        boundaries = check_boundaries(run.dataset, splits["train"][0], tokenizers)
        return write_splits(folder, splits, {
            "models": models, "truncation": stats,
            "boundary_check": boundaries,
            "source_sha256": {key: value["sha256"] for key, value in source["splits"].items()},
        })


def runtime_info(device):
    versions = {}
    for package in ("torch", "transformers", "peft", "accelerate", "bitsandbytes", "bert-score", "rouge-score"):
        versions[package] = importlib.metadata.version(package)
    return {
        "gpu": torch.cuda.get_device_name(device),
        "gpu_total_mib": torch.cuda.get_device_properties(device).total_memory / 2**20,
        "world_size": world_size(),
        "cuda": torch.version.cuda,
        "packages": versions,
    }


def load_prompts(run, split):
    return load_split(run.root / "prompts", split)


def teacher_adapter(run, selection):
    return run.root / selection["adapter"] if selection["adapter"] else None


def score_on_device(run, models, role, token, adapter, tokenizer, rows, folder, metric, device):
    summary = primary(read_if_exists, folder / "metrics.json")
    if summary is not None:
        return summary
    model = load_model(models[role], role, token=token if role == "teacher" else False, adapter=adapter)
    try:
        return evaluate_variant(model, tokenizer, role, rows, run, device, folder, metric)
    finally:
        del model
        release_memory()


def fit_job(run, job, role, models, token, examples, device, *, selection=None, pause_at=None):
    folder = job / "fit"
    report = primary(read_if_exists, folder / "fit_report.json")
    if report is not None:
        return report
    teacher = role == "teacher"
    distiller = None
    if selection is not None:
        distiller = load_model(models["teacher"], "teacher", token=token, adapter=teacher_adapter(run, selection))
    checkpoint = primary(latest_checkpoint, folder)
    seed_all(run.seed)
    model = None
    try:
        model = load_model(
            models[role], role, token=token if teacher else False, trainable=True,
            adapter=checkpoint / "adapter" if checkpoint else None,
        )
        batch = training_batch(run, role, model, distiller, examples, device)
        config = FitConfig(
            seed=run.seed, learning_rate=run.teacher_lr if teacher else run.student_lr,
            epochs=run.teacher_epochs if teacher else run.student_epochs,
            accumulation=run.accumulation(batch), save_every=5 if run.smoke else run.checkpoint_every,
            max_steps=SMOKE_MAX_STEPS if run.smoke else None, batch_size=batch,
        )
        result = fit(folder, model, examples, config, device, teacher=distiller,
                     weight=run.uld_weight, checkpoint=checkpoint, pause_at=pause_at)
    finally:
        del model, distiller
        release_memory()
    return result


def choose_checkpoint(run, job, fit_result, models, role, token, tokenizer, rows, metric, device):
    candidates = []
    for step in fit_result["candidate_steps"]:
        adapter = checkpoint_path(job / "fit", step) / "adapter"
        scores = score_on_device(run, models, role, token, adapter, tokenizer, rows,
                                 job / "validation" / f"step_{step:06d}", metric, device)
        candidates.append({"step": step, "adapter": adapter.relative_to(run.root).as_posix(), "metrics": scores})
    best = max(candidates, key=lambda item: item["metrics"][item["metrics"]["primary_metric"]])
    return best, candidates


def make_teacher_examples(rows, tokenizer, answer_cap):
    examples, truncated = [], 0
    stop_id = end_token(tokenizer)
    for row in rows:
        target = completion_ids(tokenizer, row["references"][0], "teacher")
        if set(target) & set(tokenizer.all_special_ids):
            raise ValueError(f"Special token in gold answer for ID {row['id']}.")
        truncated += len(target) > answer_cap
        examples.append(Example(row["id"], fixed_sequence(row["prompt_ids"]["teacher"], target[:answer_cap], stop_id)))
    return examples, truncated


def lock_teacher_answers(run, models, tokenizers, token, selection, train_rows, device):
    folder = run.root / "teacher"
    manifest = folder / "synthetic_manifest.json"
    existing = primary(read_if_exists, manifest)
    if existing is not None:
        return existing

    target = run.pubmedqa_train_size if run.uses_pubmedqa_paper and not run.smoke else None
    if target is not None and len(train_rows) != target:
        raise ValueError(f"Expected {target:,} locked PubMedQA training prompts, got {len(train_rows):,}.")

    kept, dropped = [], Counter()
    reserve_prompts = []
    elapsed = 0.0
    cap = run.limits[1]
    special = {role: set(tokenizer.all_special_ids) for role, tokenizer in tokenizers.items()}

    def collect(rows, predictions, *, save_reserve_prompts=False):
        nonlocal elapsed
        if [row["id"] for row in rows] != [row["id"] for row in predictions]:
            raise ValueError("Teacher predictions and training prompts have different IDs or order.")
        elapsed += generation_seconds(predictions)
        for row, prediction in zip(rows, predictions):
            answer = prediction["prediction"]
            if not answer:
                dropped["empty"] += 1
                continue
            if prediction["hit_length_limit"]:
                dropped["generation_reached_cap_without_eos"] += 1
                continue
            ids = {role: completion_ids(tokenizer, answer, role) for role, tokenizer in tokenizers.items()}
            if any(not tokens or set(tokens) & special[role] for role, tokens in ids.items()):
                dropped["empty_or_special_after_encoding"] += 1
                continue
            if any(len(tokens) > cap for tokens in ids.values()):
                dropped["recoded_answer_over_budget"] += 1
                continue
            kept.append({
                "id": row["id"], "prompt": prompt_text(run.dataset, row["question"], row["context"]),
                "answer": answer, "answer_ids": ids, "teacher": models["teacher"],
                "teacher_variant": selection["variant"], "teacher_adapter": selection["adapter"],
            })
            if save_reserve_prompts:
                reserve_prompts.append({"id": row["id"], "prompt_ids": row["prompt_ids"]})
        return len(kept)

    model = load_model(models["teacher"], "teacher", token=token, adapter=teacher_adapter(run, selection))
    try:
        generated = folder / "generate_train"
        predictions = generate_records(
            run, model, tokenizers["teacher"], "teacher", train_rows, device, generated / "predictions.jsonl",
        )
        initial_count = accepted = primary(collect, train_rows, predictions)
        if target is not None and accepted < target:
            prompt_splits = read_json(run.root / "prompts" / "manifest.json")["splits"]
            reserve_prepared = "train_reserve" in prompt_splits
            if reserve_prepared:
                reserve = load_prompts(run, "train_reserve")
            elif (run.root / "splits" / "train_reserve.jsonl").exists():
                reserve = load_split(run.root / "splits", "train_reserve")
            else:
                reserve = []
            offset, part = 0, 1
            while accepted < target and offset < len(reserve):
                rows = reserve[offset:offset + max(256, target - accepted)]
                if not reserve_prepared:
                    rows = [fit_prompt(row, run, tokenizers) for row in rows]
                if rank() == 0:
                    print(f"PubMedQA has {accepted:,}/{target:,} valid targets. Generating {len(rows):,} reserves.",
                          flush=True)
                predictions = generate_records(
                    run, model, tokenizers["teacher"], "teacher", rows, device,
                    generated / f"reserve_{part:04d}.jsonl",
                )
                accepted = primary(collect, rows, predictions, save_reserve_prompts=not reserve_prepared)
                offset += len(rows)
                part += 1
            if accepted < target:
                raise ValueError(
                    f"PubMedQA has only {accepted:,} valid teacher answers after the reserve was exhausted. "
                    f"Need {target:,}. See {generated} for the cached predictions."
                )
    finally:
        del model
        release_memory()

    def save():
        if not kept:
            raise ValueError(f"Teacher produced no eligible answers. See {generated}. {dict(dropped)}")
        answers = kept[:target]
        path = folder / "teacher_answers.jsonl"
        write_jsonl(path, answers)
        result = {
            "count": len(answers), "dropped": dict(dropped), "answer_file_sha256": sha256(path),
            "ids": [row["id"] for row in answers], "teacher": models["teacher"], "selection": selection,
            "unequal_token_lengths": sum(
                len(row["answer_ids"]["teacher"]) != len(row["answer_ids"]["student"]) for row in answers
            ),
            "generation_seconds": elapsed,
            "decoding": dict(GREEDY_DECODING, max_new_tokens=cap),
        }
        if target is not None:
            result["reserve_answers_used"] = len(answers) - initial_count
        if reserve_prompts:
            prompt_file = folder / "reserve_prompts.jsonl"
            write_jsonl(prompt_file, reserve_prompts[:result["reserve_answers_used"]])
            result["reserve_prompt_file_sha256"] = sha256(prompt_file)
        write_json(manifest, result)
        return result

    return primary(save)


def run_teacher(run, token=False, *, pause_at=None):
    primary(prepare_prompts, run, token)
    with stage_lock(run, "teacher"):
        job = run.root / "teacher"
        cached = primary(read_if_exists, job / "result.json")
        if cached is not None:
            return cached
        device = require_cuda()
        models = read_json(run.root / "models.json")
        teacher_tok = load_tokenizer(models["teacher"], token=token)
        train_rows = load_prompts(run, "train")
        val_rows = load_prompts(run, "validation")
        metric = AnswerMetric(run.dataset, device)
        base = score_on_device(run, models, "teacher", token, None, teacher_tok, val_rows,
                               job / "validation" / "base", metric, device)
        examples, truncated = make_teacher_examples(train_rows, teacher_tok, run.limits[1])
        trained = fit_job(run, job, "teacher", models, token, examples, device, pause_at=pause_at)
        if not trained["complete"]:
            return {"complete": False, "steps": trained["steps"], "planned_steps": trained["planned_steps"]}
        best, _ = choose_checkpoint(run, job, trained, models, "teacher", token, teacher_tok, val_rows, metric, device)
        tuned = best["metrics"]
        main_metric = base["primary_metric"]
        use_tuned = (
            tuned[main_metric] > base[main_metric]
            and tuned["format_rate"] > 0
            and tuned["format_rate"] >= base["format_rate"]
        )
        selection = {"variant": "qlora" if use_tuned else "base", "adapter": best["adapter"] if use_tuned else None}
        tokenizers = {"teacher": teacher_tok, "student": load_tokenizer(models["student"])}
        synthetic = lock_teacher_answers(run, models, tokenizers, token, selection, train_rows, device)
        result = {
            "complete": True, "base_validation": base, "qlora_validation": tuned,
            "validation_delta": tuned[main_metric] - base[main_metric], "qlora_adapter": best["adapter"],
            "selection": selection, "teacher_gold_answers_truncated": truncated,
            "synthetic_count": synthetic["count"], "dropped_synthetic": synthetic["dropped"],
            "unequal_token_lengths": synthetic["unequal_token_lengths"],
            "fit": trained, "runtime": runtime_info(device),
        }
        primary(write_json, job / "result.json", result)
        return result


def lock_student_inputs(run):
    folder = run.root / "teacher"
    if not (folder / "result.json").exists():
        raise RuntimeError("Finish notebook 01 for this dataset and mode first.")
    manifest = read_json(folder / "synthetic_manifest.json")
    path = folder / "teacher_answers.jsonl"
    if sha256(path) != manifest["answer_file_sha256"]:
        raise ValueError("Teacher answers changed after they were locked.")
    answers = read_jsonl(path)
    if [row["id"] for row in answers] != manifest["ids"]:
        raise ValueError("Teacher-answer IDs do not match the locked list.")
    if run.uses_pubmedqa_paper and not run.smoke and len(answers) != run.pubmedqa_train_size:
        raise ValueError(f"The PubMedQA student pair requires {run.pubmedqa_train_size:,} teacher answers.")
    prompts = read_json(run.root / "prompts" / "manifest.json")["splits"]
    signature = {
        "answer_file_sha256": manifest["answer_file_sha256"],
        "train_prompt_sha256": prompts["train"]["sha256"],
        "validation_prompt_sha256": prompts["validation"]["sha256"],
        "models": read_json(run.root / "models.json"),
        "teacher_selection": manifest["selection"],
        "seed": run.seed,
    }
    if "reserve_prompt_file_sha256" in manifest:
        signature["reserve_prompt_file_sha256"] = manifest["reserve_prompt_file_sha256"]
    elif manifest.get("reserve_answers_used"):
        signature["train_reserve_prompt_sha256"] = prompts["train_reserve"]["sha256"]
    primary(bind_json, run.root / "students" / "paired_inputs.json", signature)
    return answers, signature


def make_student_examples(answers, train_rows, tokenizers, use_uld):
    by_id = {row["id"]: row for row in train_rows}
    end = {role: end_token(tokenizer) for role, tokenizer in tokenizers.items()}
    examples = []
    for row in answers:
        identifier = row["id"]
        prompts = by_id[identifier]["prompt_ids"]
        target = fixed_sequence(prompts["student"], row["answer_ids"]["student"], end["student"])
        teacher = fixed_sequence(prompts["teacher"], row["answer_ids"]["teacher"], end["teacher"]) if use_uld else None
        examples.append(Example(identifier, target, teacher))
    return examples


def run_student(run, method, token=False, *, pause_at=None):
    if method not in METHODS:
        raise ValueError("Student method must be raw_text or uld.")
    with stage_lock(run, "students"):
        primary(run.bind)
        answers, signature = lock_student_inputs(run)
        job = run.root / "students" / method
        cached = primary(read_if_exists, job / "result.json")
        if cached is not None:
            return cached
        device = require_cuda()
        models = signature["models"]
        tokenizer = load_tokenizer(models["student"])
        tokenizers = {"student": tokenizer}
        use_uld = method == "uld"
        if use_uld:
            tokenizers["teacher"] = load_tokenizer(models["teacher"], token=token)
        train_rows = load_prompts(run, "train")
        if "reserve_prompt_file_sha256" in signature:
            path = run.root / "teacher" / "reserve_prompts.jsonl"
            if sha256(path) != signature["reserve_prompt_file_sha256"]:
                raise ValueError("Reserve prompts changed after they were locked.")
            train_rows += read_jsonl(path)
        elif "train_reserve_prompt_sha256" in signature:
            train_rows += load_prompts(run, "train_reserve")
        val_rows = load_prompts(run, "validation")
        examples = make_student_examples(answers, train_rows, tokenizers, use_uld)
        trained = fit_job(run, job, "student", models, token, examples, device,
                          selection=signature["teacher_selection"] if use_uld else None, pause_at=pause_at)
        if not trained["complete"]:
            return {"complete": False, "steps": trained["steps"], "planned_steps": trained["planned_steps"]}
        best, candidates = choose_checkpoint(run, job, trained, models, "student", token, tokenizer, val_rows,
                                             AnswerMetric(run.dataset, device), device)
        result = {
            "complete": True, "method": method, "inputs": signature, "best": best,
            "candidates": candidates, "uld_weight": run.uld_weight if use_uld else 0,
            "fit": trained, "runtime": runtime_info(device),
        }
        primary(write_json, job / "result.json", result)
        return result


def verify_student_pair(run, students):
    ce, uld = (students[method] for method in METHODS)
    if ce["inputs"] != uld["inputs"]:
        raise ValueError("The student branches have different training inputs.")
    ce_schedule, uld_schedule = (
        read_json(run.root / "students" / method / "fit" / "schedule.json")
        for method in METHODS
    )
    if ce_schedule != uld_schedule:
        raise ValueError("The student branches have different training schedules.")
    ce_fit, uld_fit = ce["fit"], uld["fit"]
    fit_fields = ("steps", "planned_steps", "training_examples", "candidate_steps", "trainable_parameters")
    if any(ce_fit[field] != uld_fit[field] for field in fit_fields):
        raise ValueError("The student branches have different training budgets.")
    step_fields = ("step", "epoch", "examples", "learning_rate")
    ce_history, uld_history = ce_fit["history"], uld_fit["history"]
    if len(ce_history) != len(uld_history) or any(
        left[field] != right[field]
        for left, right in zip(ce_history, uld_history)
        for field in step_fields
    ):
        raise ValueError("The student branches have different optimizer step histories.")
    return ce_schedule


def demo_cases(rows, scores, key):
    variants = list(scores)
    raw, uld = scores["raw_text"], scores["uld"]
    deltas = [right[key] - left[key] for left, right in zip(raw, uld)]
    gains = sorted((i for i, value in enumerate(deltas) if value > 0), key=lambda i: -deltas[i])[:2]
    losses = sorted((i for i, value in enumerate(deltas) if value < 0), key=lambda i: deltas[i])[:2]
    ties = [i for i, value in enumerate(deltas) if value == 0 and raw[i]["prediction"] != uld[i]["prediction"]][:1]
    return [
        dict(id=rows[i]["id"], question=rows[i]["question"], context=rows[i]["context"],
             gold=rows[i]["references"], delta=deltas[i],
             **{variant: scores[variant][i]["prediction"] for variant in variants})
        for i in (gains + losses + ties or [0])
    ]


def run_demo(run, token=False):
    with stage_lock(run, "demo"):
        primary(run.bind)
        dirs = {method: run.root / "students" / method / "result.json" for method in METHODS}
        if not all(path.exists() for path in dirs.values()):
            raise RuntimeError("Complete both student branches in notebook 02 before evaluation.")
        students = {method: read_json(path) for method, path in dirs.items()}
        student_schedule = verify_student_pair(run, students)
        folder = run.root / "evaluation"
        if (folder / "summary.json").exists():
            return dict(read_json(folder / "summary.json"), student_schedule=student_schedule)
        teacher = read_json(run.root / "teacher" / "result.json")
        variants = {
            "teacher_base": ("teacher", None, None),
            "teacher_qlora": ("teacher", run.root / teacher["qlora_adapter"], teacher["fit"]),
            **{method: ("student", run.root / result["best"]["adapter"], result["fit"]) for method, result in students.items()},
        }
        split = "validation" if run.smoke else "test"
        rows = load_prompts(run, split)
        device = require_cuda()
        models = students["raw_text"]["inputs"]["models"]
        tokenizers = {role: load_tokenizer(model, token if role == "teacher" else False) for role, model in models.items()}
        metric = AnswerMetric(run.dataset, device)
        main_metric, secondary_metric = metric.names
        metrics, scores, table = {}, {}, []
        for variant, (role, adapter, trained) in variants.items():
            metrics[variant] = summary = score_on_device(run, models, role, token, adapter, tokenizers[role], rows,
                                                          folder / variant, metric, device)
            if rank() == 0:
                scores[variant] = read_jsonl(folder / variant / "scored.jsonl")
            table.append({
                "model": variant, "split": split, "n": summary["n"],
                main_metric: summary[main_metric], secondary_metric: summary[secondary_metric],
                "generation_seconds": summary["generation_seconds"],
                "train_examples": trained["training_examples"] if trained else None,
                "optimizer_steps": trained["steps"] if trained else None,
                "optimizer_seconds": trained["optimizer_seconds"] if trained else None,
            })
        return save_demo_summary(run, split, teacher, student_schedule, metrics, scores, rows, table, folder, device)


def save_demo_summary(run, split, teacher, student_schedule, metrics, scores, rows, table, folder, device):
    def save():
        main_metric, secondary_metric = AnswerMetric(run.dataset).names
        cases = demo_cases(rows, scores, main_metric)
        write_jsonl(folder / "demo_cases.jsonl", cases)
        write_table(folder / "summary.csv", table)
        result = {
            "dataset": run.dataset, "mode": run.mode, "split": split, "seed": run.seed,
            "teacher_selection": teacher["selection"], "primary_metric": main_metric, "secondary_metric": secondary_metric,
            "student_schedule": student_schedule,
            "metrics": metrics, "table": table,
            "delta_uld": {key: metrics["uld"][key] - metrics["raw_text"][key] for key in (main_metric, secondary_metric)},
            "paired_bootstrap_95ci_primary": paired_interval(scores["raw_text"], scores["uld"], main_metric, run.seed),
            "demo_cases": len(cases), "runtime": runtime_info(device),
        }
        write_json(folder / "summary.json", result)
        return result

    return primary(save)
