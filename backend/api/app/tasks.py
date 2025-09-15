from datetime import datetime
import json
from typing import List
import httpx
from sqlalchemy.orm import Session
from .celery_app import celery_app
from .config import settings
from .db import SessionLocal
from . import models
from . import storage
from .text_extract import extract_text

def _lt_check(text: str) -> int:
    """Call LanguageTool HTTP API (/v2/check). Returns total matches (issues)."""
    total = 0
    url = settings.languagetool_url.rstrip("/") + "/v2/check"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    chunks: List[str] = []
    step = 12000
    for i in range(0, len(text), step):
        chunks.append(text[i:i+step])
    with httpx.Client(timeout=30) as client:
        for c in chunks:
            if not c.strip():
                continue
            data = {"language": "en-GB", "text": c}
            r = client.post(url, data=data, headers=headers)
            r.raise_for_status()
            js = r.json()
            total += len(js.get("matches", []))
    return total

@celery_app.task(bind=True, name="run_analysis")
def run_analysis(self, analysis_id: int):
    db: Session = SessionLocal()
    try:
        analysis = db.get(models.Analysis, analysis_id)
        if not analysis:
            return
        analysis.status = "running"
        analysis.started_at = datetime.utcnow()
        db.add(analysis); db.commit(); db.refresh(analysis)

        doc = db.get(models.Document, analysis.document_id)
        raw = storage.get_bytes(doc.storage_key)
        text, word_count = extract_text(doc.original_filename, doc.mime, raw)

        # LanguageTool (may take a few seconds for server warm-up)
        try:
            lt_issues = _lt_check(text[:120000])
        except Exception as e:
            lt_issues = -1
            lt_error = str(e)
        else:
            lt_error = None

        from textstat import (
            flesch_reading_ease, smog_index, coleman_liau_index,
            automated_readability_index, dale_chall_readability_score,
            difficult_words, linsear_write_formula, gunning_fog, text_standard
        )

        metrics = {
            "word_count": word_count,
            "lt_issues": lt_issues,
            "readability": {
                "flesch_reading_ease": flesch_reading_ease(text),
                "smog_index": smog_index(text),
                "coleman_liau_index": coleman_liau_index(text),
                "automated_readability_index": automated_readability_index(text),
                "dale_chall_readability_score": dale_chall_readability_score(text),
                "difficult_words": difficult_words(text),
                "linsear_write_formula": linsear_write_formula(text),
                "gunning_fog": gunning_fog(text),
                "text_standard": text_standard(text),
            }
        }
        if lt_error:
            metrics["lt_error"] = lt_error

        analysis.scores_json = json.dumps(metrics)
        analysis.status = "done"
        analysis.completed_at = datetime.utcnow()
        db.add(analysis); db.commit();
    except Exception as e:
        # mark failed and refund a token
        if 'analysis' in locals() and analysis:
            analysis.status = "failed"
            analysis.error = str(e)
            analysis.completed_at = datetime.utcnow()
            db.add(analysis)
            try:
                db.add(models.TokensLedger(user_id=analysis.document.user_id, delta=+1, reason="refund_failed_analysis"))
            except Exception:
                pass
            db.commit()
        raise
    finally:
        db.close()


