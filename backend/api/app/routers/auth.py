from fastapi import APIRouter, Depends, HTTPException, Request, Response
from starlette.responses import RedirectResponse
from authlib.integrations.starlette_client import OAuth
import httpx
from sqlalchemy.orm import Session
from ..config import settings
from ..db import Base, engine
from .. import models, schemas
from ..deps import get_db, get_current_user

# Ensure tables exist (simple for Phase 1)
Base.metadata.create_all(bind=engine)

router = APIRouter(prefix="/auth", tags=["auth"])

oauth = OAuth()
oauth.register(
    name="discord",
    client_id=settings.discord_client_id,
    client_secret=settings.discord_client_secret,
    access_token_url="https://discord.com/api/oauth2/token",
    authorize_url="https://discord.com/api/oauth2/authorize",
    client_kwargs={"scope": "identify"},
)

@router.get("/discord/login")
async def discord_login(request: Request):
    return await oauth.discord.authorize_redirect(request, settings.discord_redirect_uri)

@router.get("/discord/callback")
async def discord_callback(request: Request, db: Session = Depends(get_db)):
    # Exchange code
    token = await oauth.discord.authorize_access_token(request)
    if not token:
        raise HTTPException(status_code=400, detail="OAuth token missing")

    # Fetch user
    async with httpx.AsyncClient() as client:
        r = await client.get(
            "https://discord.com/api/users/@me",
            headers={"Authorization": f"Bearer {token['access_token']}"},
        )
        r.raise_for_status()
        info = r.json()

    discord_id = info.get("id")
    username = info.get("username")
    if not discord_id:
        raise HTTPException(status_code=400, detail="Discord ID missing")

    # Upsert user
    user = db.query(models.User).filter(models.User.discord_id == discord_id).first()
    if not user:
        user = models.User(discord_id=discord_id, discord_username=username)
    else:
        user.discord_username = username
    db.add(user); db.commit(); db.refresh(user)

    # Session cookie
    request.session["user_id"] = user.id
    request.session["discord_username"] = user.discord_username
    request.session["discord_id"] = user.discord_id

    # Redirect to a minimal landing (frontend later)
    return RedirectResponse(url=f"{settings.frontend_base_url}")

@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return {"ok": True}

@router.get("/me", response_model=schemas.UserOut)
def me(user: models.User = Depends(get_current_user)):
    return user