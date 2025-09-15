from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
import json
from ..deps import get_db, get_current_user
from .. import models, schemas
from ..tasks import run_analysis

router = APIRouter(prefix="/analyses", tags=["analyses"])

def _balance(db: Session, user_id: int) -> int:
    return int(
        db.query(func.coalesce(func.sum(models.TokensLedger.delta), 0))
        .filter(models.TokensLedger.user_id == user_id)
        .scalar()
    )

@router.post("/start/{document_id}", response_model=schemas.AnalysisOut)
def start_analysis(document_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.get(models.Document, document_id)
    if not doc or doc.user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")

    # consume 1 token up-front
    if _balance(db, user.id) < 1:
        raise HTTPException(status_code=status.HTTP_402_PAYMENT_REQUIRED, detail="Not enough tokens")
    db.add(models.TokensLedger(user_id=user.id, delta=-1, reason="analysis"))
    db.commit()

    a = models.Analysis(
        document_id=doc.id,
        status="queued",
        config_json=json.dumps({"checks": ["languagetool", "readability"]})
    )
    db.add(a); db.commit(); db.refresh(a)

    # enqueue
    run_analysis.delay(a.id)
    return a

@router.get("/{analysis_id}", response_model=schemas.AnalysisDetailOut)
def get_analysis(analysis_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    a = db.get(models.Analysis, analysis_id)
    if not a or a.document.user_id != user.id:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return schemas.AnalysisDetailOut(
        id=a.id,
        document_id=a.document_id,
        status=a.status,
        created_at=a.created_at,
        started_at=a.started_at,
        completed_at=a.completed_at,
        scores_json=(json.loads(a.scores_json) if a.scores_json else None),
        error=a.error,
    )

@router.get("/by-doc/{document_id}", response_model=list[schemas.AnalysisOut])
def list_analyses_for_doc(document_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(models.Analysis)\
             .join(models.Document, models.Document.id == models.Analysis.document_id)\
             .filter(models.Document.user_id == user.id, models.Analysis.document_id == document_id)\
             .order_by(models.Analysis.created_at.desc()).all()
    return rows