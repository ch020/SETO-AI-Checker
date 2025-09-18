from fastapi import Depends, HTTPException, Request, status, Header
from sqlalchemy.orm import Session
from .db import SessionLocal
from . import models
from .config import settings

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(
        request: Request,
        db: Session = Depends(get_db),
        x_seto_bot: str | None = Header(None, alias="X-Seto-Bot"),
        x_discord_id: str | None = Header(None, alias="X-Discord-Id"),
) -> models.User:
    if x_seto_bot and x_seto_bot == settings.bot_shared_secret and x_discord_id:
        user = db.query(models.User).filter(models.User.discord_id == x_discord_id).first()
        if not user:
            user = models.User(discord_id=x_discord_id, discord_username=None)
            db.add(user); db.commit(); db.refresh(user)
        return user

    uid = request.session.get("user_id")
    if not uid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    user = db.get(models.User, uid)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    # Dynamically elevate if username or ID is in ADMIN_DISCORD_IDS
    admin_list = {s.strip() for s in settings.admin_discord_ids.split(",") if s.strip()}
    if (user.discord_id and user.discord_id in admin_list) or \
            (user.discord_username and user.discord_username in admin_list):
        if not user.is_admin:
            user.is_admin = True
            db.add(user); db.commit()
    return user

def require_admin(user: models.User = Depends(get_current_user)) -> models.User:
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Admin only")
    return user