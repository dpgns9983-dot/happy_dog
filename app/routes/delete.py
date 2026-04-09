from __future__ import annotations

from fastapi import APIRouter, HTTPException

try:
    from app.database import load_data, save_data
    from app.models import DeleteSubscriptionResponse, Subscription
except ModuleNotFoundError:
    from database import load_data, save_data
    from models import DeleteSubscriptionResponse, Subscription

router = APIRouter()


@router.delete("/subscriptions/{sub_id}", response_model=DeleteSubscriptionResponse)
def delete_subscription(sub_id: int):
    data = load_data()
    subscriptions = data.get("subscriptions", [])
    next_id = int(data.get("next_id", 1))

    for subscription in list(subscriptions):
        if int(subscription.get("id", -1)) == sub_id:
            subscriptions.remove(subscription)
            save_data({"subscriptions": subscriptions, "next_id": next_id})
            return {"message": "구독이 해지(삭제)되었습니다.", "deleted": Subscription(**subscription)}

    raise HTTPException(status_code=404, detail="해당 구독을 찾을 수 없습니다.")
