from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any

_LOCK = threading.Lock()

# 기본 저장 위치: app/subscriptions.json
DATA_FILE = Path(__file__).resolve().parent / "subscriptions.json"


def _default_state() -> dict[str, Any]:
    return {"subscriptions": [], "next_id": 1}


def load_data() -> dict[str, Any]:
    """구독 데이터 로드.

    - 파일이 없으면 기본 상태를 반환
    - 파일이 손상되었으면(파싱 실패) 기본 상태를 반환
    """
    with _LOCK:
        if not DATA_FILE.exists():
            return _default_state()
        try:
            return json.loads(DATA_FILE.read_text(encoding="utf-8"))
        except Exception:
            return _default_state()


def save_data(data: dict[str, Any]) -> None:
    """구독 데이터 저장(원자적 쓰기)."""
    with _LOCK:
        DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = DATA_FILE.with_suffix(".json.tmp")
        tmp_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        tmp_path.replace(DATA_FILE)
