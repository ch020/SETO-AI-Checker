from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..deps import get_db, get_current_user
from .. import models, schemas
from .. import storage

router = APIRouter(prefix="/documents", tags=["documents"])

@router.get("", response_model=list[schemas.DocumentOut])
def list_documents(user=Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(models.Document).filter(models.Document.user_id == user.id) \
    .order_by(models.Document.created_at.desc()).all()
    return rows

@router.get("/{doc_id}", response_model=schemas.DocumentDetailOut)
def get_document(doc_id: int, user=Depends(get_current_user), db: Session = Depends(get_db)):
    doc = db.get(models.Document, doc_id)
    if not doc or doc.user_id != user.id:
        raise HTTPException(status_code=404, detail="Document not found")
    return schemas.DocumentDetailOut(
        id=doc.id,
        original_filename=doc.original_filename,
        mime=doc.mime,
        size_bytes=doc.size_bytes,
        status=doc.status,
        created_at=doc.created_at,
        delete_after=doc.delete_after,
        download_url=storage.presign_url(doc.storage_key, expires=600),
        text_excerpt=None,
        word_count=None,
    )