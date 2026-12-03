import hashlib
import json
import math
import os
import re
import tempfile
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path


TEACHER_ID = "Qwen/Qwen2.5-3B-Instruct"
STUDENT_ID = "openai-community/gpt2-medium"
STUDENT_LABELS = {"raw_text": "CE only", "uld": "CE + ULD"}
METHODS = tuple(STUDENT_LABELS)
SPLITS = ("train", "validation", "test")
PROTOCOL_VERSION = 3
QED_FULL_TRAIN_POLICY = "all_eligible"
PUBMEDQA_PAPER_TRAIN_SIZE = 50_000
GREEDY_DECODING = {"do_sample": False, "repetition_penalty": 1.0}
LORA = {
    "teacher": {"r": 8, "lora_alpha": 16, "target_modules": ["q_proj", "v_proj"], "fan_in_fan_out": False},
    "student": {"r": 16, "lora_alpha": 32, "target_modules": ["c_attn", "c_proj"], "fan_in_fan_out": True},
}
LORA_DROPOUT = 0.05
TEACHER_LEARNING_RATE = 1e-4
STUDENT_LEARNING_RATE = 5e-5
SMOKE_MAX_STEPS = 10


@dataclass(frozen=True)
class Run:
    output_root: Path
    dataset: str = "qed"
    mode: str = "smoke"
    name: str | None = None
    seed: int = 42
    uld_weight: float = 1.5
    student_epochs: int = 1
    batch_size: int = 0
    grad_accum_steps: int | None = None
    teacher_epochs: int = 1
    teacher_lr: float = TEACHER_LEARNING_RATE
    student_lr: float = STUDENT_LEARNING_RATE
    num_gpus: int = 2
    global_batch_size: int = 8
    generation_batch_size: int = 0
    vram_fraction: float = 0.85
    checkpoint_every: int = 80
    pubmedqa_train_source: str = "paper_50k"
    pubmedqa_train_size: int = PUBMEDQA_PAPER_TRAIN_SIZE

    def __post_init__(self):
        if self.dataset not in ("qed", "pubmedqa") or self.mode not in ("smoke", "full"):
            raise ValueError("Use dataset qed/pubmedqa and mode smoke/full.")
        if self.pubmedqa_train_source not in ("paper_50k", "pqa_labeled"):
            raise ValueError("Use paper_50k or pqa_labeled as the PubMedQA training source.")
        if self.uses_pubmedqa_paper and (
            type(self.pubmedqa_train_size) is not int
            or not 1 <= self.pubmedqa_train_size <= PUBMEDQA_PAPER_TRAIN_SIZE
        ):
            raise ValueError(f"PubMedQA train size must be an integer from 1 to {PUBMEDQA_PAPER_TRAIN_SIZE:,}.")
        if self.name is None:
            name = f"ckp_qwen_{self.num_gpus}gpu"
            object.__setattr__(self, "name", name)
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", self.name):
            raise ValueError("Use letters, numbers, underscores or hyphens for the run name.")
        counts = {
            "num_gpus": self.num_gpus, "global_batch_size": self.global_batch_size,
            "checkpoint_every": self.checkpoint_every,
            "teacher_epochs": self.teacher_epochs, "student_epochs": self.student_epochs,
        }
        for name, count in counts.items():
            if type(count) is not int or count < 1:
                raise ValueError(f"{name} must be a positive integer.")
        for name in ("batch_size", "generation_batch_size"):
            count = getattr(self, name)
            if type(count) is not int or count < 0:
                raise ValueError(f"{name} must be zero (auto) or a positive integer.")
        if self.grad_accum_steps is None:
            quantum = self.num_gpus * (self.batch_size or 1)
            if self.global_batch_size % quantum:
                raise ValueError("GLOBAL_BATCH_SIZE must divide evenly by GPU count × fixed BATCH_SIZE.")
        elif type(self.grad_accum_steps) is not int or self.grad_accum_steps < 1 or not self.batch_size:
            raise ValueError("Explicit GRAD_ACCUM_STEPS requires a positive BATCH_SIZE and a positive integer.")
        if not 0 < self.vram_fraction <= 1:
            raise ValueError("VRAM_FRACTION must be in (0, 1].")
        if any(not math.isfinite(lr) or lr <= 0 for lr in (self.teacher_lr, self.student_lr)):
            raise ValueError("Teacher and student learning rates must be positive and finite.")
        if not math.isfinite(self.uld_weight) or self.uld_weight < 0:
            raise ValueError("ULD weight must be finite and non-negative.")
        object.__setattr__(self, "output_root", Path(self.output_root))

    @property
    def uses_pubmedqa_paper(self):
        return self.dataset == "pubmedqa" and self.pubmedqa_train_source == "paper_50k"

    @property
    def pubmedqa_size_label(self):
        size = self.pubmedqa_train_size
        return f"{size // 1000}k" if size % 1000 == 0 else str(size)

    @property
    def root(self):
        folder = self.output_root / self.name / self.dataset
        if self.uses_pubmedqa_paper:
            folder /= f"paper_{self.pubmedqa_size_label}"
        return folder / self.mode

    @property
    def limits(self):
        return (384, 24) if self.dataset == "qed" else (512, 96)

    @property
    def smoke(self):
        return self.mode == "smoke"

    def accumulation(self, batch_size):
        return self.grad_accum_steps or self.global_batch_size // (self.num_gpus * batch_size)

    @property
    def effective_batch_size(self):
        if self.grad_accum_steps is not None:
            return self.num_gpus * self.batch_size * self.grad_accum_steps
        return self.global_batch_size

    def bind(self):
        config = asdict(self)
        del config["output_root"]
        if not self.uses_pubmedqa_paper:
            del config["pubmedqa_train_source"]
            del config["pubmedqa_train_size"]
        config.update(
            protocol=PROTOCOL_VERSION,
            teacher=TEACHER_ID,
            student=STUDENT_ID,
            sequence_cap=self.limits[0],
            answer_cap=self.limits[1],
            effective_batch_size=self.effective_batch_size,
            lora={role: dict(settings, lora_dropout=LORA_DROPOUT, bias="none") for role, settings in LORA.items()},
            teacher_quantization={"bits": 4, "format": "nf4", "double_quant": True, "compute_dtype": "fp16"},
            uld_temperature=1.0,
            decoding=dict(GREEDY_DECODING, max_new_tokens=self.limits[1]),
        )
        if self.dataset == "qed" and not self.smoke:
            config["qed_train_policy"] = QED_FULL_TRAIN_POLICY
        if self.smoke:
            config["max_steps"] = SMOKE_MAX_STEPS
        return bind_json(self.root / "run.json", config)


@contextmanager
def atomic_output(path, mode="w"):
    path.parent.mkdir(parents=True, exist_ok=True)
    kwargs = {} if "b" in mode else {"encoding": "utf-8", "newline": "\n"}
    temp = tempfile.NamedTemporaryFile(mode, dir=path.parent, delete=False, **kwargs)
    try:
        with temp as handle:
            yield handle
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def read_json(path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def write_json(path, value):
    with atomic_output(path) as handle:
        json.dump(value, handle, ensure_ascii=False, allow_nan=False, indent=2)
        handle.write("\n")


def bind_json(path, value):
    if path.exists():
        if read_json(path) != value:
            raise ValueError(f"Existing run settings differ in {path}. Choose a new run name.")
    else:
        write_json(path, value)
    return value


def json_line(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False) + "\n"


def read_jsonl(path):
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def write_jsonl(path, rows):
    with atomic_output(path) as handle:
        for row in rows:
            handle.write(json_line(row))


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write_splits(folder, splits, details):
    manifest = dict(details, splits={})
    for split, rows in splits.items():
        path = folder / f"{split}.jsonl"
        write_jsonl(path, rows)
        manifest["splits"][split] = {
            "count": len(rows),
            "ids": [row["id"] for row in rows],
            "sha256": sha256(path),
        }
    write_json(folder / "manifest.json", manifest)
    return manifest


def load_split(folder, split):
    manifest = read_json(folder / "manifest.json")["splits"][split]
    path = folder / f"{split}.jsonl"
    if sha256(path) != manifest["sha256"]:
        raise ValueError(f"Data changed after the split was locked: {path}")
    rows = read_jsonl(path)
    if [row["id"] for row in rows] != manifest["ids"]:
        raise ValueError(f"Incorrect example IDs in {path}")
    return rows
