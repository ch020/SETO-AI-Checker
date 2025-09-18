from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import func
from sqlalchemy.orm import Session
import stripe
from ..config import settings
from ..deps import get_current_user, get_db, require_admin
from .. import models, schemas

router = APIRouter(prefix="/stripe", tags=["stripe"])
stripe.api_key = settings.stripe_secret_key

# Simple price map (token packs). Unit amounts are in pence.
TOKEN_PACKS = {
    "starter": {"tokens": 5, "unit_amount": 399, "name": "SETO Tokens (5)"},
    "pro": {"tokens": 15, "unit_amount": 999, "name": "SETO Tokens (15)"},
    "big": {"tokens": 40, "unit_amount": 2399, "name": "SETO Tokens (40)"},
}

@router.post("/create-checkout-session")
def create_checkout_session(
    request: Request,
    pack: str,
    user = Depends(get_current_user),
):
    if pack not in TOKEN_PACKS:
        raise HTTPException(status_code=400, detail="Invalid pack")
    p = TOKEN_PACKS[pack]

    session = stripe.checkout.Session.create(
        mode="payment",
        line_items=[{
            "price_data": {
                "currency": "gbp",
                "product_data": {"name": p["name"]},
                "unit_amount": p["unit_amount"],
            },
            "quantity": 1,
        }],
        success_url=f"{settings.frontend_base_url}/payment/success?sid={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.frontend_base_url}/payment/cancelled",
        metadata={"user_id": str(user.id), "tokens": str(p["tokens"])},
    )
    return {"checkout_url": session.url}

@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig = request.headers.get("stripe-signature")
    try:
        event = stripe.Webhook.construct_event(
            payload=payload, sig_header=sig, secret=settings.stripe_webhook_secret
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Webhook error: {e}")

    if event["type"] == "checkout.session.completed":
        data = event["data"]["object"]
        user_id = int((data.get("metadata") or {}).get("user_id", 0))
        tokens = int((data.get("metadata") or {}).get("tokens", 0))
        if user_id and tokens:
            tl = models.TokensLedger(
                user_id=user_id, delta=tokens, reason="purchase", stripe_event_id=event["id"]
            )
            db.add(tl); db.commit()
    return {"received": True}

@router.get("/balance", response_model=schemas.BalanceOut)
def balance(user=Depends(get_current_user), db: Session = Depends(get_db)):
    # SUM(delta) for this user
    total = db.query(func.coalesce(func.sum(models.TokensLedger.delta), 0))\
              .filter(models.TokensLedger.user_id == user.id).scalar()
    return {"user_id": user.id, "balance": int(total)}

# Admin: adjust tokens manually
@router.post("/admin/users/{user_id}/tokens")
def admin_adjust_tokens(
    user_id: int, delta: int, reason: str = "adjust",
    _admin = Depends(require_admin),
    db: Session = Depends(get_db),
):
    if delta == 0:
        raise HTTPException(status_code=400, detail="Delta cannot be zero")
    if not db.get(models.User, user_id):
        raise HTTPException(status_code=404, detail="User not found")
    db.add(models.TokensLedger(user_id=user_id, delta=delta, reason=reason))
    db.commit()
    return {"ok": True}