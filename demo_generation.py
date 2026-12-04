"""Single-prompt greedy generation with scores for the local demo only."""
import math
import torch
from ckp_uld.modeling import end_token, GREEDY_DECODING


@torch.inference_mode()
def generate_with_scores(model, tokenizer, row, cap, device):
    prompt = row['prompt_ids']['student']
    eos = end_token(tokenizer)
    pad = tokenizer.pad_token_id if tokenizer.pad_token_id is not None else eos
    endings = model.generation_config.eos_token_id
    endings = list(endings) if isinstance(endings, (tuple, list)) else [endings]
    endings = list(dict.fromkeys(t for t in endings + [eos] if t is not None))
    ids = torch.tensor([prompt], dtype=torch.long, device=device)
    output = model.generate(
        input_ids=ids, attention_mask=torch.ones_like(ids), synced_gpus=False,
        max_new_tokens=cap, use_cache=True, eos_token_id=endings, pad_token_id=pad,
        temperature=None, top_p=None, top_k=None, **GREEDY_DECODING,
        return_dict_in_generate=True, output_scores=True,
    )
    continuation = output.sequences[0, len(prompt):].tolist()
    stop = next((i for i, token in enumerate(continuation) if token in endings), None)
    length = len(continuation) if stop is None else stop + 1
    tokens = []
    first_top = []
    first_entropy = None
    for index, (token, logits) in enumerate(zip(continuation[:length], output.scores)):
        log_probs = logits[0].float().log_softmax(-1)
        probability = log_probs[token].exp().item()
        tokens.append({'id': token, 'text': tokenizer.decode([token], clean_up_tokenization_spaces=False),
                       'probability': probability, 'log_probability': log_probs[token].item(),
                       'is_end': token in endings})
        if index == 0:
            probs = log_probs.exp()
            first_entropy = -(probs * torch.nan_to_num(log_probs, neginf=0)).sum().item() / math.log(2)
            values, indices = probs.topk(5)
            first_top = [{'token': tokenizer.decode([int(t)], clean_up_tokenization_spaces=False),
                          'probability': float(p)} for t, p in zip(indices, values)]
    content = [token for token in tokens if not token['is_end']]
    return {
        'prediction': tokenizer.decode(continuation[:length], skip_special_tokens=True,
                                      clean_up_tokenization_spaces=False).strip(),
        'generated_tokens': length,
        'hit_length_limit': stop is None and length == cap,
        'token_analysis': tokens,
        'mean_token_probability': (math.exp(sum(t['log_probability'] for t in content) / len(content))
                                   if content else None),
        'first_token_top5': first_top,
        'first_token_entropy_bits': first_entropy,
    }
