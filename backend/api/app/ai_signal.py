from __future__ import annotations
from typing import Dict, Any, List, Tuple
import math
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
from .config import settings

# Lazy singletons (loaded once per process)
_tokenizer = None
_model = None

def _load_model():
    global _tokenizer, _model
    if _tokenizer is None or _model is None:
        name = settings.ai_model_name
        _tokenizer = AutoTokenizer.from_pretrained(name)
        _model = AutoModelForCausalLM.from_pretrained(name)
        _model.eval()
    return _tokenizer, _model

def _perplexity(text: str) -> float:
    tok, model = _load_model()
    enc = tok(text, return_tensors="pt", truncation=True)
    with torch.no_grad():
        out = model(**enc, labels=enc["input_ids"])
        loss = float(out.loss.item())
    return math.exp(loss)

def analyze_ai_style(text: str) -> Dict[str, Any]:
    if not (settings.ai_detect_enabled and text.strip()):
        return {"enabled": False}

    cap = settings.ai_max_chars
    s = text[:cap]

    W = int(settings.ai_window_chars)
    S = int(settings.ai_window_stride)

    spans: List[Dict[str, Any]] = []
    total_chars = max(len(s), 1)
    suspicious_chars = 0

    # Walk windows across the text
    for start in range(0, len(s), S):
        end = min(start + W, len(s))
        chunk = s[start:end]
        if len(chunk) < int(0.4 * W): # skip tiny tail
            break
        try:
            ppl = _perplexity(chunk)
        except Exception as e:
            # Model hiccup, bail gracefully
            return {"enabled": False, "error": str(e)}

        if ppl <= settings.ai_ppl_threshold:
            suspicious_chars += (end - start)
            spans.append({
                "start": start,
                "end": end,
                "excerpt": chunk[:300] + ("…" if len(chunk) > 300 else ""),
                "perplexity": float(ppl),
            })

    overall = min(100.0, max(0.0, 100.0 * suspicious_chars / total_chars))
    conf = "low"
    # crude confidence bands based on #spans
    if len(spans) >= 6: conf = "medium"
    if len(spans) >= 12: conf = "high"

    return {
        "enabled": True,
        "overall_percent": round(overall, 1),
        "confidence": conf,
        "thresholds": {"ppl_threshold": settings.ai_ppl_threshold, "window_chars": W, "stride": S},
        "spans": spans[:20],
        "notes": "Heuristic signal using perplexity on a small LM; not a definitive AI detector."
    }