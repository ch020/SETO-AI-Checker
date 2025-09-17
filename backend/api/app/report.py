from __future__ import annotations
from datetime import datetime
import json
from jinja2 import Environment, FileSystemLoader, select_autoescape
from .config import settings
from .figures import gauge, bar, radar

_env = Environment(
    loader=FileSystemLoader('app/templates'),
    autoescape=select_autoescape(['html', 'xml'])
)

def _safe_readability(block: dict) -> dict:
    # keep a few key metrics as floats for plots
    keep = ["flesch_reading_ease", "smog_index", "coleman_liau_index", "automated_readability_index", "gunning_fog"]
    out = {}
    if not block: return out
    for k in keep:
        v = block.get(k)
        try:
            out[k] = float(v)
        except Exception:
            pass
    return out

def build_pdf(analysis: dict, user: dict, doc: dict) -> bytes:
    from weasyprint import HTML
    metrics = analysis.get("metrics") or analysis  # support direct metrics dict
    ai = metrics.get("ai_style") or {}
    web = metrics.get("web_overlap") or {"sources": [], "queries": []}
    pii = metrics.get("pii")

    # Figures
    imgs = {}
    if ai.get("enabled"):
        imgs["ai_gauge"] = gauge(float(ai.get("overall_percent", 0.0)), "AI-style")
    else:
        imgs["ai_gauge"] = gauge(0.0, "AI-style")

    r_block = _safe_readability(metrics.get("readability") or {})
    if r_block:
        imgs["readability_bar"] = bar({"Issues": float(max(metrics.get("lt_issues", 0), 0))}, "Grammar Issues")
        imgs["readability_radar"] = radar(r_block, "Readability")
    else:
        imgs["readability_bar"] = bar({"Issues": float(max(metrics.get("lt_issues", 0), 0))}, "Grammar Issues")
        imgs["readability_radar"] = radar({"none": 0}, "Readability")

    if pii and pii.get("counts"):
        imgs["pii_bar"] = bar(pii["counts"], "PII Entities")
    else:
        imgs["pii_bar"] = bar({"none": 0}, "PII Entities")

    template = _env.get_template("report.html")
    html = template.render(
        app_name=settings.app_name,
        user=user,
        doc=doc,
        generated_at=datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
        metrics=metrics,
        ai=ai,
        web=web,
        pii=pii,
        imgs=imgs
    )
    pdf = HTML(string=html).write_pdf()
    return pdf