from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import json
import os

app = FastAPI(title="구독 목록 관리 서버")

# 파일 저장소
DATA_FILE = "subscriptions.json"

def load_data():
    """파일에서 데이터 로드"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"subscriptions": [], "next_id": 1}

def save_data(data):
    """파일에 데이터 저장"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# 초기 데이터 로드
data = load_data()
subscriptions = data["subscriptions"]
next_id = data["next_id"]


# 요청 body용 모델
class SubscriptionCreate(BaseModel):
    name: str
    price: int


# 1. 서버 확인
@app.get("/")
def home():
    return {"message": "구독 목록 관리 서버 실행 중"}


# 2. 구독 등록
@app.post("/subscriptions")
def create_subscription(subscription: SubscriptionCreate):
    global next_id

    new_subscription = {
        "id": next_id,
        "name": subscription.name,
        "price": subscription.price
    }

    subscriptions.append(new_subscription)
    next_id += 1
    
    # 파일에 저장
    save_data({"subscriptions": subscriptions, "next_id": next_id})

    return {
        "message": "구독이 등록되었습니다.",
        "subscription": new_subscription
    }


# 3. 구독 전체 조회
@app.get("/subscriptions")
def get_subscriptions():
    return {
        "count": len(subscriptions),
        "subscriptions": subscriptions
    }


# 4. 구독 삭제
@app.delete("/subscriptions/{sub_id}")
def delete_subscription(sub_id: int):
    for subscription in subscriptions:
        if subscription["id"] == sub_id:
            subscriptions.remove(subscription)
            
            # 파일에 저장
            save_data({"subscriptions": subscriptions, "next_id": next_id})
            
            return {
                "message": "구독이 삭제되었습니다.",
                "deleted": subscription
            }

    raise HTTPException(status_code=404, detail="해당 구독을 찾을 수 없습니다.")


# 5. 총 월 지출 조회
@app.get("/subscriptions/total")
def get_total_price():
    total = sum(subscription["price"] for subscription in subscriptions)

    return {
        "total_monthly_price": total
    }