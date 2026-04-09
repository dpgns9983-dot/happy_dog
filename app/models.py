from __future__ import annotations

from pydantic import BaseModel, Field


class Subscription(BaseModel):
    id: int = Field(..., ge=1)
    name: str = Field(..., min_length=1, max_length=200)
    price: int = Field(..., ge=0, description="월 구독료(통화 단위는 클라이언트 책임)")


class SubscriptionCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    price: int = Field(..., ge=0)


class SubscriptionList(BaseModel):
    count: int
    subscriptions: list[Subscription]


class TotalPrice(BaseModel):
    total_monthly_price: int


class MessageResponse(BaseModel):
    message: str


class CreateSubscriptionResponse(MessageResponse):
    subscription: Subscription


class DeleteSubscriptionResponse(MessageResponse):
    deleted: Subscription


class RecommendationRequest(BaseModel):
    """AI 추천 요청."""

    goal: str = Field(..., min_length=1, max_length=500)
    budget: int = Field(0, ge=0)
    country: str = Field("KR", min_length=2, max_length=2)
    city: str = Field("Seoul", min_length=1, max_length=100)
    region: str = Field("Seoul", min_length=1, max_length=100)
    max_results: int = Field(5, ge=1, le=10)


class RecommendationItem(BaseModel):
    name: str
    estimated_monthly_price: int
    category: str
    why: str
    official_url: str


class RecommendationBody(BaseModel):
    recommendations: list[RecommendationItem]
    notes: str


class RecommendationResponse(RecommendationBody):
    sources: list[str]
