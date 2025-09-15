from uuid import uuid4
from hashlib import sha256
from datetime import datetime, timedelta
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
from ..deps import get_current_user, get_db
from ..config import settings
from .. import models, schemas
from .. import storage
from ..text_extract import guess_mime, extract_text

router = APIRouter(tags=["documents"])

@router.post("/upload", response_model=schemas.DocumentDetailOut)
async def upload_document(
        file: UploadFile = File(...),
        user = Depends(get_current_user),
        db: Session = Depends(get_db),
):
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Empty file")

    mime = guess_mime(file.filename, file.content_type, raw)
    key = f"u/{user.id}/{uuid4().hex}_{file.filename}"
    storage.ensure_bucket()
    storage.put_bytes(key, raw, content_type=mime)

    text, word_count = extract_text(file.filename, mime, raw)
    checksum = sha256(text.encode("utf-8", errors="replace")).hexdigest() if text else None

    doc = models.Document(
        user_id=user.id,
        original_filename=file.filename,
        mime=mime,
        size_bytes=len(raw),
        storage_key=key,
        text_checksum=checksum,
        status="uploaded",
        delete_after=datetime.utcnow() + timedelta(days=settings.retention_days),
    )
    db.add(doc); db.commit(); db.refresh(doc)

    return schemas.DocumentDetailOut(
        id=doc.id,
        original_filename=doc.original_filename,
        mime=doc.mime,
        size_bytes=doc.size_bytes,
        status=doc.status,
        created_at=doc.created_at,
        delete_after=doc.delete_after,
        download_url=storage.presign_url(doc.storage_key, expires=600),
        text_excerpt=(text[:500] + ("…" if len(text) > 500 else "")) if text else None,
        word_count=word_count,
    )