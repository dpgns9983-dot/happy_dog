from __future__ import annotations

import json
import os
from typing import Any

from fastapi import APIRouter, HTTPException
from openai import OpenAI

try:
    from app.database import load_data
    from app.models import (
        RecommendationBody,
        RecommendationItem,
        RecommendationRequest,
        RecommendationResponse,
    )
except ModuleNotFoundError:
    from database import load_data
    from models import (
        RecommendationBody,
        RecommendationItem,
        RecommendationRequest,
        RecommendationResponse,
    )

router = APIRouter()


def _extract_sources(response: Any) -> list[str]:
    sources = getattr(response, "sources", None)
    if sources is None and isinstance(response, dict):
        sources = response.get("sources")
    if not sources:
        return []
    urls: list[str] = []
    for src in sources:
        if isinstance(src, dict):
            url = src.get("url")
        else:
            url = getattr(src, "url", None)
        if url:
            urls.append(str(url))
    return urls


@router.post("/subscriptions/recommendations", response_model=RecommendationResponse)
def recommend_subscriptions(req: RecommendationRequest):
    if not os.getenv("OPENAI_API_KEY"):
        raise HTTPException(status_code=500, detail="OPENAI_API_KEY가 설정되어 있지 않습니다.")

    state = load_data()
    current = state.get("subscriptions", [])
    total = sum(int(s.get("price", 0)) for s in current)

    prompt = (
        "너는 구독 서비스 추천 전문가야.\n"
        "아래 '현재 구독 목록'과 '사용자 목표/예산'을 보고, 웹 검색을 활용해서 "
        f"지금 가입할 만한 구독 서비스를 최대 {req.max_results}개 추천해줘.\n\n"
        "규칙:\n"
        "- 추천은 실제로 존재하는 서비스만.\n"
        "- 이미 구독 중인 서비스와 중복 추천은 피하기.\n"
        "- 가능한 한 공식 홈페이지 URL(official_url)을 포함.\n"
        "- 가격은 확실하지 않으면 -1.\n"
        "- 예산(budget)이 0보다 크면, (현재 구독 총액 + 추천 합계)가 예산을 크게 넘지 않게 구성.\n"
        "- 반드시 JSON만 출력. (키: recommendations, notes)\n\n"
        f"사용자 목표: {req.goal}\n"
        f"사용자 월 예산: {req.budget}\n"
        f"현재 구독 총액: {total}\n"
        f"현재 구독 목록(JSON): {json.dumps(current, ensure_ascii=False)}\n"
    )

    client = OpenAI()
    tools = [
        {
            "type": "web_search",
            "user_location": {
                "type": "approximate",
                "country": req.country,
                "city": req.city,
                "region": req.region,
            },
        }
    ]

    parse = getattr(client.responses, "parse", None)
    if callable(parse):
        response = client.responses.parse(
            model="gpt-5.4-mini",
            tools=tools,
            input=prompt,
            text_format=RecommendationBody,
        )
        parsed = getattr(response, "output_parsed", None)
        if parsed is None:
            raise HTTPException(status_code=502, detail="추천 결과 파싱에 실패했습니다.")
        return RecommendationResponse(
            recommendations=parsed.recommendations,
            notes=parsed.notes,
            sources=_extract_sources(response),
        )

    response = client.responses.create(model="gpt-5.4-mini", tools=tools, input=prompt)
    text = getattr(response, "output_text", None)
    if not text:
        raise HTTPException(status_code=502, detail="추천 생성에 실패했습니다.")

    try:
        obj = json.loads(text)
        items = [RecommendationItem(**r) for r in obj.get("recommendations", [])]
        notes = str(obj.get("notes", ""))
        return RecommendationResponse(
            recommendations=items,
            notes=notes,
            sources=_extract_sources(response),
        )
    except Exception:
        return RecommendationResponse(
            recommendations=[],
            notes="모델 출력이 JSON이 아니어서 파싱에 실패했습니다. response.output_text를 확인하세요.",
            sources=_extract_sources(response),
        )
