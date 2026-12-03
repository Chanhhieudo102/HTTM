import gc
import re
from dataclasses import dataclass

import torch
import torch.nn.functional as F

from .common import GREEDY_DECODING, LORA, LORA_DROPOUT, STUDENT_ID, TEACHER_ID, read_json, write_json


INSTRUCTIONS = {
    "qed": "Copy the shortest answer span or spans from the context. If there are several, join them with a space. Return only the answer.",
    "pubmedqa": "Write a short conclusion that answers the question using the abstract. Return only the conclusion.",
}


def resolve_backbones(run, token=False):
    from huggingface_hub import HfApi

    path = run.root / "models.json"
    if path.exists():
        return read_json(path)
    api = HfApi()
    models = {
        role: {"repo": repo, "revision": api.model_info(repo, token=token if role == "teacher" else False).sha}
        for role, repo in (("teacher", TEACHER_ID), ("student", STUDENT_ID))
    }
    if not all(item["revision"] for item in models.values()):
        raise RuntimeError("Could not resolve the Hugging Face model revisions.")
    write_json(path, models)
    return models


def load_tokenizer(backbone, token=False):
    from transformers import AutoTokenizer

    return AutoTokenizer.from_pretrained(
        backbone["repo"], revision=backbone["revision"], token=token, use_fast=True,
    )


def require_cuda():
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA is required for the Qwen2.5 4-bit runs. Select a GPU runtime and rerun.")
    return torch.device("cuda", torch.cuda.current_device())


def load_model(backbone, role, token=False, *, trainable=False, adapter=None):
    from transformers import AutoModelForCausalLM, BitsAndBytesConfig

    device = require_cuda()
    teacher = role == "teacher"
    quantization = None
    if teacher:
        quantization = BitsAndBytesConfig(
            load_in_4bit=True, bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True,
        )
    kwargs = {"quantization_config": quantization} if teacher else {}
    model = AutoModelForCausalLM.from_pretrained(
        backbone["repo"], revision=backbone["revision"], token=token,
        dtype=torch.float16, device_map={"": device.index},
        attn_implementation="sdpa", use_safetensors=True, **kwargs,
    )

    if trainable or adapter is not None:
        from peft import LoraConfig, PeftModel, TaskType, get_peft_model, prepare_model_for_kbit_training

        checkpointing = {"use_reentrant": False}
        if trainable and teacher:
            model = prepare_model_for_kbit_training(model, gradient_checkpointing_kwargs=checkpointing)
        elif trainable:
            model.gradient_checkpointing_enable(gradient_checkpointing_kwargs=checkpointing)
        if adapter is not None:
            model = PeftModel.from_pretrained(model, adapter, is_trainable=trainable)
        else:
            model = get_peft_model(model, LoraConfig(
                task_type=TaskType.CAUSAL_LM, lora_dropout=LORA_DROPOUT, bias="none", **LORA[role],
            ))
    # Quantized Params4bit are integral tensors. PEFT has already frozen them.
    if not trainable:
        model.requires_grad_(False).eval()
    return model


def release_memory():
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def prompt_text(dataset, question, context):
    return f"Context:\n{context}\n\nQuestion: {question}\n{INSTRUCTIONS[dataset]}"


def prompt_ids(dataset, question, context, tokenizers):
    message = prompt_text(dataset, question, context)
    teacher_ids = tokenizers["teacher"].apply_chat_template(
        [{"role": "user", "content": message}], tokenize=True,
        add_generation_prompt=True, return_dict=False,
    )
    student_ids = tokenizers["student"].encode(message + "\n\nAnswer:", add_special_tokens=False)
    return {"teacher": teacher_ids, "student": student_ids}


def fit_prompt(row, run, tokenizers):
    sequence_cap, answer_cap = run.limits
    budget = sequence_cap - answer_cap - 1
    passage = row["context"]
    ids = prompt_ids(run.dataset, row["question"], passage, tokenizers)
    truncated = max(map(len, ids.values())) > budget
    if truncated:
        ends = [0] + [word.end() for word in re.finditer(r"\S+", passage)]
        best_end = 0
        ids = prompt_ids(run.dataset, row["question"], "", tokenizers)
        if max(map(len, ids.values())) > budget:
            raise ValueError(f"Question exceeds the prompt budget for ID {row['id']}.")
        low, high = 1, len(ends) - 1
        while low <= high:
            middle = (low + high) // 2
            candidate = prompt_ids(run.dataset, row["question"], passage[:ends[middle]], tokenizers)
            if max(map(len, candidate.values())) <= budget:
                best_end, ids = ends[middle], candidate
                low = middle + 1
            else:
                high = middle - 1
        passage = passage[:best_end]
    result = dict(row, context=passage, prompt_ids=ids, context_truncated=truncated)
    if run.dataset == "qed":
        result["gold_visible"] = any(all(part in passage for part in group) for group in row["reference_parts"])
    return result


def completion_ids(tokenizer, answer, role):
    text = " " + answer if role == "student" else answer
    return tokenizer.encode(text, add_special_tokens=False)


def end_token(tokenizer):
    if tokenizer.eos_token_id is None:
        raise ValueError("The tokenizer must define an EOS token.")
    return tokenizer.eos_token_id


def check_boundaries(dataset, row, tokenizers):
    """Check that separate completion encoding agrees with the full template."""
    message = prompt_text(dataset, row["question"], row["context"])
    answer = row["references"][0]
    matches = {}
    for role, tokenizer in tokenizers.items():
        expected = row["prompt_ids"][role] + completion_ids(tokenizer, answer, role)
        if role == "teacher":
            expected += [end_token(tokenizer)]
            actual = tokenizer.apply_chat_template(
                [{"role": "user", "content": message}, {"role": "assistant", "content": answer}],
                tokenize=True, add_generation_prompt=False, return_dict=False,
            )
            # Qwen's template adds a newline after the assistant's EOS.
            actual = actual[:len(expected)]
        else:
            actual = tokenizer.encode(message + "\n\nAnswer: " + answer, add_special_tokens=False)
        matches[role] = expected == actual
    # Keep the inference prompt IDs fixed if the full text resegments the boundary.
    return {"example_id": row["id"], "full_encoding_matches": matches}


@dataclass(frozen=True)
class Sequence:
    ids: tuple[int, ...]
    prompt_length: int
    content_length: int


def fixed_sequence(prompt, content, eos):
    if not prompt or not content or eos is None:
        raise ValueError("A nonempty prompt, answer and EOS/EOT are required.")
    return Sequence(tuple(prompt) + tuple(content) + (eos,), len(prompt), len(content))


def selected_logits(model, encoded, count, device):
    start = encoded.prompt_length - 1
    end = start + count
    ids = torch.tensor([encoded.ids[:end]], dtype=torch.long, device=device)
    positions = torch.arange(start, end, device=device)
    return model(
        input_ids=ids, attention_mask=torch.ones_like(ids), use_cache=False,
        logits_to_keep=positions, return_dict=True,
    ).logits[0]


def batched_selected_logits(model, encodings, counts, device):
    if len(encodings) == 1:
        return [selected_logits(model, encodings[0], counts[0], device)]
    prefixes = [
        encoded.ids[:encoded.prompt_length - 1 + count]
        for encoded, count in zip(encodings, counts)
    ]
    width = max(map(len, prefixes))
    input_ids = torch.tensor(
        [(0,) * (width - len(prefix)) + prefix for prefix in prefixes],
        dtype=torch.long, device=device,
    )
    mask = torch.tensor(
        [[0] * (width - len(prefix)) + [1] * len(prefix) for prefix in prefixes],
        dtype=torch.long, device=device,
    )
    # Left padding aligns the answer ends. Position IDs still start at zero for each prompt.
    positions = (mask.cumsum(dim=-1) - 1).clamp_min(0)
    logits = model(
        input_ids=input_ids, attention_mask=mask, position_ids=positions,
        use_cache=False, logits_to_keep=max(counts), return_dict=True,
    ).logits
    return [row[-count:] for row, count in zip(logits, counts)]


def uld_loss(student, teacher):
    """Mean sorted full-vocab L1 over ordinally aligned content positions."""
    count = min(student.shape[0], teacher.shape[0])
    if count == 0:
        raise ValueError("ULD needs at least one aligned answer token.")
    student = student[:count].float().softmax(-1).sort(dim=-1, descending=True).values
    teacher = teacher[:count].detach().float().softmax(-1).sort(dim=-1, descending=True).values
    width = max(student.shape[-1], teacher.shape[-1])
    left = F.pad(student, (0, width - student.shape[-1]))
    right = F.pad(teacher, (0, width - teacher.shape[-1]))
    return (left - right).abs().sum(dim=-1).mean()


def batch_objective(model, encodings, device, *, teacher=None, teacher_encodings=None, weight=1.5):
    student_counts = [encoded.content_length + 1 for encoded in encodings]
    student_logits = batched_selected_logits(model, encodings, student_counts, device)
    ce = torch.stack([
        F.cross_entropy(logits.float(), torch.tensor(
            encoded.ids[encoded.prompt_length:], dtype=torch.long, device=device,
        ))
        for logits, encoded in zip(student_logits, encodings)
    ]).mean()
    if teacher is None:
        return ce, ce, None, 0
    counts = [
        min(student.content_length, target.content_length)
        for student, target in zip(encodings, teacher_encodings)
    ]
    with torch.no_grad():
        teacher_logits = batched_selected_logits(teacher, teacher_encodings, counts, device)
    uld = torch.stack([
        uld_loss(student[:count], target)
        for student, target, count in zip(student_logits, teacher_logits, counts)
    ]).mean()
    return ce + weight * uld, ce, uld, sum(counts)


def objective(model, encoded, device, *, teacher=None, teacher_encoded=None, weight=1.5):
    return batch_objective(
        model, [encoded], device, teacher=teacher, teacher_encodings=[teacher_encoded], weight=weight,
    )


@torch.inference_mode()
def generate_batch(model, tokenizer, role, rows, answer_cap, device):
    prompts = [row["prompt_ids"][role] for row in rows]
    width = max(map(len, prompts))
    eos = end_token(tokenizer)
    pad = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else eos
    ids = torch.tensor(
        [[pad] * (width - len(prompt)) + prompt for prompt in prompts], dtype=torch.long, device=device,
    )
    mask = torch.tensor(
        [[0] * (width - len(prompt)) + [1] * len(prompt) for prompt in prompts], dtype=torch.long, device=device,
    )
    endings = model.generation_config.eos_token_id
    endings = list(endings) if isinstance(endings, (tuple, list)) else [endings]
    endings = list(dict.fromkeys(token for token in endings + [eos] if token is not None))
    output = model.generate(
        input_ids=ids, attention_mask=mask, synced_gpus=False,
        max_new_tokens=answer_cap, use_cache=True,
        eos_token_id=endings, pad_token_id=pad,
        temperature=None, top_p=None, top_k=None, **GREEDY_DECODING,
    )
    predictions = []
    for continuation in output[:, width:].tolist():
        stop = next((i for i, token in enumerate(continuation) if token in endings), None)
        length = len(continuation) if stop is None else stop + 1
        predictions.append({
            "prediction": tokenizer.decode(continuation[:length], skip_special_tokens=True,
                                           clean_up_tokenization_spaces=False).strip(),
            "generated_tokens": length,
            "hit_length_limit": stop is None and length == answer_cap,
        })
    return predictions
