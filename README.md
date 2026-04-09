## happy-dog (구독 관리 + 추천 API)

### 실행

PowerShell:

```powershell
.\.venv\Scripts\uvicorn app.main:app --reload
```

### 환경변수

- `OPENAI_API_KEY`: `/subscriptions/recommendations` 호출에 필요

### 주요 API

- `GET /subscriptions`: 구독 목록 조회
- `GET /subscriptions/{sub_id}`: 단건 조회
- `POST /subscriptions`: 구독 등록
- `DELETE /subscriptions/{sub_id}`: 구독 해지(삭제)
- `POST /subscriptions/recommendations`: 웹서치 + `gpt-5.4-mini`로 신규 구독 추천

### 예시

구독 등록:

```powershell
curl -X POST "http://127.0.0.1:8000/subscriptions" `
  -H "Content-Type: application/json" `
  -d '{\"name\":\"Netflix\",\"price\":13500}'
```

추천:

```powershell
curl -X POST "http://127.0.0.1:8000/subscriptions/recommendations" `
  -H "Content-Type: application/json" `
  -d '{\"goal\":\"업무 생산성\",\"budget\":30000,\"max_results\":5}'
```

