from __future__ import annotations

from fastapi import APIRouter, HTTPException

try:
    from app.database import load_data
    from app.models import Subscription, SubscriptionList, TotalPrice
except ModuleNotFoundError:
    from database import load_data
    from models import Subscription, SubscriptionList, TotalPrice

router = APIRouter()


@router.get("/")
def home():
    return {"message": "구독 목록 관리 서버 실행 중"}


@router.get("/subscriptions", response_model=SubscriptionList)
def get_subscriptions():
    data = load_data()
    subscriptions = data.get("subscriptions", [])
    return {"count": len(subscriptions), "subscriptions": subscriptions}


@router.get("/subscriptions/{sub_id}", response_model=Subscription)
def get_subscription(sub_id: int):
    data = load_data()
    subscriptions = data.get("subscriptions", [])
    for subscription in subscriptions:
        if int(subscription.get("id", -1)) == sub_id:
            return Subscription(**subscription)
    raise HTTPException(status_code=404, detail="해당 구독을 찾을 수 없습니다.")


@router.get("/subscriptions/total", response_model=TotalPrice)
def get_total_price():
    data = load_data()
    subscriptions = data.get("subscriptions", [])
    total = sum(int(subscription.get("price", 0)) for subscription in subscriptions)
    return {"total_monthly_price": total}
