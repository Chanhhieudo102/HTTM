import logging
import random
import shutil
import unicodedata
import urllib.request
from collections import Counter
from itertools import combinations

from .common import PUBMEDQA_PAPER_TRAIN_SIZE, atomic_output, read_json, read_jsonl, sha256, write_splits


QED_SOURCE = "https://raw.githubusercontent.com/google-research-datasets/QED/master/"
PQA_SOURCE = "https://raw.githubusercontent.com/pubmedqa/pubmedqa/master/data/"
SOURCES = {
    "qed": {name: QED_SOURCE + name for name in ("qed-train.jsonlines", "qed-dev.jsonlines")},
    "pubmedqa": {name: PQA_SOURCE + name for name in ("ori_pqal.json", "test_ground_truth.json")},
}
PQA_50K_SOURCES = {
    "uld_paper_train.parquet": (
        "https://huggingface.co/datasets/Nicolas-BZRD/uld_loss_Mistral-7B-Instruct-v0.2-pubmed_qa_50k"
        "/resolve/91d8366270f4f87aec63f70d39d5dd44593514e3/data/train-00000-of-00001-40e3a93827f3a9cb.parquet"
    ),
    "pqa_unlabeled_train.parquet": (
        "https://huggingface.co/datasets/qiaojin/PubMedQA"
        "/resolve/323752ad243ce751ba75c9222d34a3130d080030/pqa_unlabeled/train-00000-of-00001.parquet"
    ),
}
LOGGER = logging.getLogger(__name__)


def download(path, url):
    if not path.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "CKP-ULD-demo"})
        with urllib.request.urlopen(request, timeout=60) as source, atomic_output(path, "wb") as out:
            shutil.copyfileobj(source, out)
    return path


def text_key(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def span_groups(value):
    # A flat list is a multi-span answer. Nested groups retain independent references.
    if isinstance(value, (str, dict)):
        return [[value]]
    if not value:
        return []
    if all(isinstance(item, (str, dict)) for item in value):
        if all(isinstance(item, dict) and "short_answers" in item for item in value):
            return [item["short_answers"] for item in value]
        return [value]
    return value


def extract_span(passage, span):
    if isinstance(span, str):
        return passage.find(span), span.strip()
    if not isinstance(span, dict):
        return -1, ""
    start, end = span.get("start"), span.get("end")
    text = span.get("string", span.get("text"))
    if isinstance(text, str) and text.strip():
        found = passage.find(text.strip())
        if found >= 0:
            return start if isinstance(start, int) else found, text.strip()
    if text is None and isinstance(start, int) and isinstance(end, int) and 0 <= start < end <= len(passage):
        return start, passage[start:end].strip()
    return -1, ""


def qed_rows(raw_rows):
    by_id = {}
    stats = Counter(raw=len(raw_rows), dropped_missing_or_invalid_nq_spans=0, duplicate_ids_merged=0)
    for raw in raw_rows:
        identifier = str(raw["example_id"])
        question = raw.get("question_text") or raw["question"]
        passage = raw["paragraph_text"]
        references = {}
        for group in span_groups(raw.get("original_nq_answers")):
            spans = [extract_span(passage, span) for span in group]
            if not spans or any(start < 0 or not text for start, text in spans):
                continue
            parts = [text for _, text in sorted(dict.fromkeys(spans))]
            references[" ".join(parts)] = parts
        if not question.strip() or not passage.strip() or not references:
            stats["dropped_missing_or_invalid_nq_spans"] += 1
            continue
        if identifier in by_id:
            stats["duplicate_ids_merged"] += 1
            existing = by_id[identifier]
            if existing["question"] != question.strip() or existing["context"] != passage.strip():
                raise ValueError(f"Conflicting question/context for QED ID {identifier}")
            known = dict(zip(existing["references"], existing["reference_parts"]))
            known.update(references)
            existing["references"] = list(known)
            existing["reference_parts"] = list(known.values())
            continue
        by_id[identifier] = {
            "id": identifier,
            "question": question.strip(),
            "context": passage.strip(),
            "references": list(references),
            "reference_parts": list(references.values()),
        }
    stats["eligible"] = len(by_id)
    return list(by_id.values()), dict(stats)


def overlap_report(splits):
    attributes = ("id", "question", "context")
    keys = {
        split: {field: {text_key(row[field]) for row in rows} for field in attributes}
        for split, rows in splits.items()
    }
    return {
        f"{left}/{right}": {field: len(keys[left][field] & keys[right][field]) for field in attributes}
        for left, right in combinations(keys, 2)
    }


def without_overlap(rows, held_out):
    ids = {row["id"] for row in held_out}
    questions = {text_key(row["question"]) for row in held_out}
    contexts = {text_key(row["context"]) for row in held_out}
    return [
        row for row in rows
        if row["id"] not in ids
        and text_key(row["question"]) not in questions
        and text_key(row["context"]) not in contexts
    ]


def qed_splits(raw_train, raw_dev, seed, n_train=None, n_val=300):
    pool, train_stats = qed_rows(raw_train)
    test, dev_stats = qed_rows(raw_dev)
    if not test:
        raise ValueError("QED dev has no recoverable short answers. Verify the downloaded data schema.")
    eligible = without_overlap(pool, test)
    random.Random(seed).shuffle(eligible)
    validation = eligible[:n_val]
    candidates = without_overlap(eligible[n_val:], validation)
    minimum_train_size = 1 if n_train is None else n_train
    if len(validation) != n_val or len(candidates) < minimum_train_size:
        raise ValueError("QED has too few independent train/validation examples after filtering.")
    splits = {"train": candidates[:n_train], "validation": validation, "test": test}
    return splits, {
        "original_train": train_stats,
        "original_dev_as_test": dev_stats,
        "train_pool_dropped_for_test_overlap": len(pool) - len(eligible),
        "train_pool_dropped_for_validation_overlap": len(eligible) - n_val - len(candidates),
        "train_pool_after_filtering": len(candidates),
    }


def pqa_splits(pqal, test_ground_truth, seed):
    ids = set(test_ground_truth)
    if len(pqal) != 1000 or len(ids) != 500 or not ids <= set(pqal):
        raise ValueError("Expected 1,000 labeled PMID and all 500 official PubMedQA test PMID.")
    rows = []
    for identifier, item in sorted(pqal.items()):
        question = item["QUESTION"].strip()
        context = "\n".join(part.strip() for part in item["CONTEXTS"] if part.strip())
        answer = item["LONG_ANSWER"].strip()
        if not question or not context or not answer:
            raise ValueError(f"Missing PQA-L question, abstract or conclusion for PMID {identifier}.")
        rows.append({"id": identifier, "question": question, "context": context, "references": [answer]})
    test = [row for row in rows if row["id"] in ids]
    dev = [row for row in rows if row["id"] not in ids]
    random.Random(seed).shuffle(dev)
    return {
        "train": dev[100:],
        "validation": dev[:100],
        "test": test,
    }, {"pqa_labeled_rows": len(rows), "official_test_rows": len(ids)}


def read_paper_pqa_rows(path, *, reserve=False):
    from pyarrow.parquet import ParquetFile

    parquet = ParquetFile(path)
    columns = ["question", "context", "pubid", "long_answer"] if reserve else ["question", "context", "answers"]
    if not reserve and parquet.metadata.num_rows != PUBMEDQA_PAPER_TRAIN_SIZE:
        raise ValueError("Expected 50,000 rows in the published ULD PubMedQA train split.")
    rows = []
    for batch in parquet.iter_batches(columns=columns):
        for raw in batch.to_pylist():
            if reserve:
                identifier = str(raw["pubid"])
                context = "\n".join((raw["context"] or {}).get("contexts") or [])
                reference = raw["long_answer"]
            else:
                # The ULD release has no PMIDs. Its row order is fixed by the pinned revision.
                identifier = f"uld-paper-{len(rows):05d}"
                context, reference = raw["context"], raw["answers"]
            rows.append({
                "id": identifier,
                "question": (raw["question"] or "").strip(),
                "context": (context or "").strip(),
                "references": [(reference or "").strip()],
            })
    return rows


def paper_pqa_splits(labeled, paper_rows, reserve_rows, stats, *, train_size, seed):
    test = labeled["test"]
    development = labeled["validation"] + labeled["train"]
    validation = without_overlap(development, test)[:100]
    if len(validation) != 100:
        raise ValueError("PubMedQA needs 100 independent PQA-L validation rows.")

    held_out = validation + test
    seen_ids, seen_text = set(), set()

    def eligible(rows):
        kept = []
        for row in without_overlap(rows, held_out):
            if not (row["question"] and row["context"] and row["references"][0]):
                continue
            key = (text_key(row["question"]), text_key(row["context"]))
            if row["id"] in seen_ids or key in seen_text:
                continue
            seen_ids.add(row["id"])
            seen_text.add(key)
            kept.append(row)
        return kept

    paper = eligible(paper_rows)
    if train_size < PUBMEDQA_PAPER_TRAIN_SIZE:
        random.Random(seed).shuffle(paper)
    reserve = eligible(reserve_rows)
    reserve.sort(key=lambda row: (len(row["context"]) + len(row["question"]), row["id"]))
    needed = max(0, train_size - len(paper))
    if len(reserve) < needed:
        raise ValueError(f"PubMedQA needs {train_size:,} independent training rows after filtering.")
    train = paper[:train_size] + reserve[:needed]
    remaining = paper[train_size:] + reserve[needed:]
    splits = {"train": train, "validation": validation, "test": test}
    if remaining:
        splits["train_reserve"] = remaining
    return splits, dict(
        stats,
        paper_train_rows=len(paper_rows),
        paper_train_rows_used=min(len(paper), train_size),
        paper_train_rows_filtered=len(paper_rows) - len(paper),
        reserve_source_rows=len(reserve_rows),
        reserve_rows_used_in_train=needed,
        eligible_reserve_rows=len(remaining),
    )


def prepare_splits(run):
    folder = run.root / "splits"
    if (folder / "manifest.json").exists():
        return read_json(folder / "manifest.json")
    sources = SOURCES[run.dataset]
    if run.uses_pubmedqa_paper:
        sources = sources | PQA_50K_SOURCES
    source_paths = {
        filename: download(run.output_root / "downloads" / run.dataset / filename, url)
        for filename, url in sources.items()
    }
    source_details = {
        name: {"url": sources[name], "sha256": sha256(path)}
        for name, path in source_paths.items()
    }
    for name, details in source_details.items():
        LOGGER.info("Data source %s, SHA-256 %s", name, details["sha256"])
    if run.dataset == "qed":
        splits, stats = qed_splits(
            read_jsonl(source_paths["qed-train.jsonlines"]),
            read_jsonl(source_paths["qed-dev.jsonlines"]),
            run.seed,
        )
    else:
        splits, stats = pqa_splits(
            read_json(source_paths["ori_pqal.json"]),
            read_json(source_paths["test_ground_truth.json"]),
            run.seed,
        )
    if run.uses_pubmedqa_paper:
        splits, stats = paper_pqa_splits(
            splits,
            read_paper_pqa_rows(source_paths["uld_paper_train.parquet"]),
            read_paper_pqa_rows(source_paths["pqa_unlabeled_train.parquet"], reserve=True),
            stats, train_size=run.pubmedqa_train_size, seed=run.seed,
        )
    overlap = overlap_report(splits)
    for pair, counts in overlap.items():
        strict = run.dataset == "qed" or (
            run.uses_pubmedqa_paper and pair != "train/train_reserve"
        )
        if counts["id"] or (strict and (counts["question"] or counts["context"])):
            raise ValueError(f"Split overlap in {pair}: {counts}")
    if run.smoke:
        splits["train"] = splits["train"][:40]
        splits["validation"] = splits["validation"][:24]
        splits.pop("train_reserve", None)
    return write_splits(folder, splits, {
        "dataset": run.dataset,
        "seed": run.seed,
        "mode": run.mode,
        "sources": source_details,
        "filtering": stats,
        "full_split_overlap": overlap,
    })
