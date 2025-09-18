from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from .config import settings
from .routers import health as health_router
from .routers import auth as auth_router
from .routers import stripe_routes as stripe_router
from .routers import files as files_router
from .routers import documents as documents_router
from .routers import analyses as analyses_router
from .db import Base, engine
from . import storage

Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

# Sessions (cookie-signed)
app.add_middleware(SessionMiddleware, secret_key=settings.session_secret, max_age=60*60*24*7)

# CORS (dev liberal)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_base_url, "http://localhost:5173"],  # dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def _startup():
    storage.ensure_bucket()


@app.get("/", tags=["meta"])
def root():
    return {"name": settings.app_name, "env": settings.env}


app.include_router(health_router.router)
app.include_router(auth_router.router)
app.include_router(stripe_router.router)
app.include_router(files_router.router)
app.include_router(documents_router.router)
app.include_router(analyses_router.router)