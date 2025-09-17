from __future__ import annotations
from typing import List, Dict, Any, Tuple
import re
from difflib import SequenceMatcher
from .config import settings

def _split_sentences(text: str) -> List[str]:
    # simple sentence splitter (good enough for queries)
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    # filter very short
    return [s.strip() for s in parts if len(s.strip()) >= 60]

def _pick_queries(text: str, max_q: int) -> List[str]:
    sents = _split_sentences(text)
    # prefer longer, more specific sentences (numbers/proper nouns/punct)
    def score(s: str) -> int:
        return len(s) + 20*len(re.findall(r'[A-Z][a-z]+', s)) + 30*len(re.findall(r'\d', s))
    sents.sort(key=score, reverse=True)
    return sents[:max_q]

def _fuzzy_ratio(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def search_web_for_text(text: str) -> Dict[str, Any]:
    provider = settings.web_search_provider.lower()
    if provider == "none" or not text.strip():
        return {"enabled": False, "reason": "provider none or empty text"}

    queries = _pick_queries(text, settings.web_search_max_queries)
    if not queries:
        return {"enabled": True, "queries": [], "sources": []}

    results: List[Dict[str, Any]] = []
    if provider == "tavily":
        try:
            from tavily import TavilyClient
            if not settings.tavily_api_key:
                return {"enabled": False, "reason": "missing TAVILY_API_KEY"}
            client = TavilyClient(api_key=settings.tavily_api_key)
            for q in queries:
                # quotes bias towards exact spans when possible
                query = f"\"{q[:280]}\""
                data = client.search(
                    query=query,
                    search_depth="basic",
                    max_results=settings.web_search_results_per_query,
                    include_answer=False,
                    include_raw_content=True,
                    timeout=settings.web_search_timeout,
                )
                for r in data.get("results", []):
                    content = (r.get("raw_content") or r.get("content") or "")[:5000]
                    score = max(_fuzzy_ratio(q, content), _fuzzy_ratio(q, r.get("title") or ""))
                    results.append({
                        "url": r.get("url"),
                        "title": r.get("title"),
                        "score": float(score),
                        "matched_query": q,
                        "snippet": (content[:300] + ("…" if len(content) > 300 else "")) if content else (r.get("content") or "")[:300                                                                                                 ]
                    })
        except Exception as e:
            return {"enabled": False, "error": str(e)}
    else:
        return {"enabled": False, "reason": f"unsupported provider: {provider}"}

    agg: Dict[str, Dict[str, Any]] = {}
    for r in results:
        key = r["url"]
        entry = agg.get(key, {"url": r["url"], "title": r.get("title"), "best_score": 0.0, "matched_queries": [], "snippet": r.get("snippet")})
        if r["score"] > entry["best_score"]:
            entry["best_score"] = r["score"]
            entry["snippet"] = r.get("snippet")
        entry["matched_queries"].append(r["matched_query"])
        agg[key] = entry

    # keep top 10 sources
    sources = sorted(agg.values(), key=lambda x: x["best_score"], reverse=True)[:10]
    return {
        "enabled": True,
        "queries": queries,
        "sources": sources,
    }