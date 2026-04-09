from __future__ import annotations

from fastapi import APIRouter, HTTPException

try:
    from app.database import load_data, save_data
    from app.models import CreateSubscriptionResponse, Subscription, SubscriptionCreate
except ModuleNotFoundError:
    from database import load_data, save_data
    from models import CreateSubscriptionResponse, Subscription, SubscriptionCreate

router = APIRouter()


@router.post("/subscriptions", response_model=CreateSubscriptionResponse)
def create_subscription(subscription: SubscriptionCreate):
    data = load_data()
    subscriptions = data.get("subscriptions", [])
    next_id = int(data.get("next_id", 1))

    incoming_name = subscription.name.strip()
    for s in subscriptions:
        if str(s.get("name", "")).strip().lower() == incoming_name.lower():
            raise HTTPException(status_code=409, detail="이미 같은 이름의 구독이 존재합니다.")

    new_subscription = Subscription(id=next_id, name=incoming_name, price=subscription.price)
    subscriptions.append(new_subscription.model_dump())
    save_data({"subscriptions": subscriptions, "next_id": next_id + 1})
    return {"message": "구독이 등록되었습니다.", "subscription": new_subscription}
