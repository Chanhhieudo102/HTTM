"""Verify the archived Kaggle experiment using Python's standard library."""

import ast
import base64
import hashlib
import io
import json
import math
from pathlib import Path
import random
from statistics import mean
import zipfile


def read_snapshot(root, metadata):
    path = root / metadata["path"]
    payload = path.read_bytes()
    # Git may convert the line endings of archived text on Windows.
    for content in (payload, payload.replace(b"\r\n", b"\n")):
        if len(content) == metadata["bytes"] and hashlib.sha256(content).hexdigest() == metadata["sha256"]:
            return content
    raise ValueError(f"Saved file differs from its recorded SHA-256 or size: {path}")


def verify_notebook_source(root, notebook):
    sources = (
        "".join(cell["source"])
        for cell in notebook["cells"]
        if cell["cell_type"] == "code"
    )
    source = next((source for source in sources if "source_bundle" in source), "")
    assignment = next(
        (
            node for node in ast.parse(source).body
            if isinstance(node, ast.Assign) and any(
                isinstance(target, ast.Name) and target.id == "source_bundle" for target in node.targets
            )
        ),
        None,
    )
    if assignment is None:
        raise ValueError("The notebook does not contain a Python source bundle.")

    archive = base64.b64decode(ast.literal_eval(assignment.value), validate=True)
    with zipfile.ZipFile(io.BytesIO(archive)) as bundle:
        names = sorted(name for name in bundle.namelist() if name.startswith("ckp_uld/") and name.endswith(".py"))
        repo_names = sorted(path.relative_to(root).as_posix() for path in (root / "ckp_uld").rglob("*.py"))
        if not names or names != repo_names:
            raise ValueError("The notebook and repository contain different training source files.")
        for name in names:
            source = (root / name).read_bytes().replace(b"\r\n", b"\n")
            if source != bundle.read(name):
                raise ValueError(f"Training source differs from the notebook bundle: {name}")
    print(f"Training source: {len(names)} files match the notebook bundle.")


def verify_number(actual, recorded, label):
    if not math.isclose(actual, recorded, rel_tol=0.0, abs_tol=1e-9):
        raise ValueError(f"{label}: calculated {actual}, recorded {recorded}")


def paired_interval(deltas, seed, repeats):
    rng = random.Random(seed)
    count = len(deltas)
    draws = sorted(sum(rng.choices(deltas, k=count)) / count for _ in range(repeats))
    return draws[int(0.025 * repeats)], draws[int(0.975 * repeats) - 1]


def verify_scores(root, dataset, report, bootstrap):
    snapshots = {Path(item["path"]): read_snapshot(root, item) for item in report["sources"]}
    run = Path(report["run_path"])
    evaluation = run / "evaluation"
    summary = json.loads(snapshots[evaluation / "summary.json"])
    seed, repeats = bootstrap["seed"], bootstrap["repeats"]
    if (summary["dataset"], summary["split"], summary["seed"]) != (dataset, "test", seed):
        raise ValueError(f"{dataset}: evaluation metadata differs from the recorded test run.")

    test_rows = [json.loads(line) for line in snapshots[run / "prompts/test.jsonl"].splitlines()]
    test_answers = [(row["id"], row["references"]) for row in test_rows]
    count = report["n"]
    if len(test_answers) != count or len({row["id"] for row in test_rows}) != count:
        raise ValueError(f"{dataset}: test IDs are duplicated or the sample count changed.")

    metrics = (summary["primary_metric"], summary["secondary_metric"])
    scored = {}
    for variant in ("teacher_base", "teacher_qlora", "raw_text", "uld"):
        rows = [json.loads(line) for line in snapshots[evaluation / variant / "scored.jsonl"].splitlines()]
        recorded = summary["metrics"][variant]
        if recorded["n"] != count or [(row["id"], row["references"]) for row in rows] != test_answers:
            raise ValueError(f"{dataset}/{variant}: scores do not match the ordered test IDs and references.")
        for metric in metrics:
            actual = mean(row[metric] for row in rows)
            label = f"{dataset}/{variant}/{metric}"
            verify_number(actual, recorded[metric], label)
            verify_number(actual, report["means"][variant][metric], label)
        scored[variant] = rows

    for metric in metrics:
        raw, uld = ([row[metric] for row in scored[variant]] for variant in ("raw_text", "uld"))
        deltas = [uld_score - raw_score for raw_score, uld_score in zip(raw, uld)]
        delta = mean(deltas)
        interval = paired_interval(deltas, seed, repeats)
        label = f"{dataset}/{metric}"
        verify_number(delta, summary["delta_uld"][metric], f"{label} delta")
        verify_number(delta, report["delta_uld_minus_ce"][metric], f"{label} delta")
        expected_interval = report["paired_bootstrap_95ci"][metric]
        for actual, recorded in zip(interval, expected_interval, strict=True):
            verify_number(actual, recorded, f"{label} bootstrap")
        if metric == summary["primary_metric"]:
            for actual, recorded in zip(interval, summary["paired_bootstrap_95ci_primary"], strict=True):
                verify_number(actual, recorded, f"{label} bootstrap")
        if metric == report["reporting_metric_latest_notebook_cell_6"]:
            print(
                f"{label}: n={count}, CE={mean(raw):.3f}, CE+ULD={mean(uld):.3f}, "
                f"delta={delta:+.3f}, 95% CI=[{interval[0]:.3f}, {interval[1]:.3f}]"
            )


def main():
    root = Path(__file__).resolve().parent
    evidence = json.loads((root / "evidence/evaluation_update_validation.json").read_text(encoding="utf-8"))
    verify_notebook_source(root, json.loads(read_snapshot(root, evidence["notebook"])))
    for dataset in ("qed", "pubmedqa"):
        verify_scores(root, dataset, evidence["datasets"][dataset], evidence["bootstrap"])
    print("Saved test scores and paired bootstrap intervals verified.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, SyntaxError, zipfile.BadZipFile) as error:
        raise SystemExit(f"Verification failed: {error}") from None
