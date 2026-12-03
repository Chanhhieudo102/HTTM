import argparse
import os
import time
from datetime import timedelta
from pathlib import Path

import torch
import torch.distributed as dist
from torch.distributed.elastic.multiprocessing.errors import record

from .common import Run, read_json, write_json
from .experiment import prepare_data, run_demo, run_student, run_teacher, stage_lock
from .parallel import primary, rank, world_size


def execute(run, check_resume=False):
    if world_size() != run.num_gpus:
        raise RuntimeError(f"Expected {run.num_gpus} workers, got {world_size()}.")
    pause = 2 if run.smoke and check_resume else None
    with stage_lock(run, "pipeline"):
        started = time.perf_counter()
        splits = primary(prepare_data, run)
        if rank() == 0:
            print(f"Dataset {run.dataset} · splits { {name: row['count'] for name, row in splits['splits'].items()} }",
                  flush=True)
            if run.uses_pubmedqa_paper and not run.smoke:
                data = splits["filtering"]
                print(f"PubMedQA full train source: {data['paper_train_rows_used']:,} published ULD rows "
                      f"+ {data['reserve_rows_used_in_train']:,} PQA-U rows after split filtering", flush=True)
            print("Training Qwen2.5 teacher and generating answers", flush=True)
        teacher = run_teacher(run, pause_at=pause)
        if not teacher["complete"]:
            teacher = run_teacher(run)
        if rank() == 0:
            print(f"Teacher {teacher['selection']['variant']} · {teacher['synthetic_count']} usable answers", flush=True)
        # Tune the common student batch on the paired workload, including the frozen teacher.
        for method in ("uld", "raw_text"):
            if rank() == 0:
                print(f"Training student: {method}", flush=True)
            result = run_student(run, method, pause_at=pause)
            if not result["complete"]:
                run_student(run, method)
        if rank() == 0:
            print("Scoring both students and both teacher variants", flush=True)
        run_demo(run)
        primary(write_json, run.root / "performance" / "latest_invocation.json",
                {"gpus": world_size(), "wall_seconds": time.perf_counter() - started})


@record
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    payload = read_json(args.config)
    run = Run(**payload["run"])
    local_rank = int(os.environ.get("LOCAL_RANK", "0"))
    if not torch.cuda.is_available() or torch.cuda.device_count() < run.num_gpus:
        raise RuntimeError(f"Enable a Kaggle accelerator with {run.num_gpus} CUDA GPU(s).")
    torch.cuda.set_device(local_rank)
    if run.num_gpus > 1:
        dist.init_process_group("nccl", timeout=timedelta(minutes=30))
    try:
        if rank() == 0:
            print(f"Using {world_size()} GPU(s): {[torch.cuda.get_device_name(i) for i in range(world_size())]}",
                  flush=True)
        execute(run, check_resume=payload.get("check_resume", False))
    finally:
        if dist.is_initialized():
            dist.destroy_process_group()


if __name__ == "__main__":
    main()
