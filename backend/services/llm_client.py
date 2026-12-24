import json
import re
import time
from pathlib import Path
import httpx
from backend.config import settings

LOG_DIR = Path("logs")
COST_LOG = LOG_DIR / "cost.jsonl"
QUARANTINE_LOG = LOG_DIR / "quarantine.jsonl"


def _append_jsonl(path: Path, record: dict) -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


def repair_json(raw: str) -> dict:
    cleaned = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1:
        cleaned = cleaned[start : end + 1]
    return json.loads(cleaned)


def call_llm_json(system_prompt: str, user_text: str) -> dict:
    if not settings.llm_enabled:
        raise RuntimeError("LLM kill switch is active (LLM_ENABLED=false)")

    start = time.perf_counter()
    last_error = None
    for attempt in range(2):
        try:
            with httpx.Client(timeout=settings.llm_timeout_s) as client:
                resp = client.post(
                    f"{settings.llm_base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                    json={
                        "model": settings.llm_model,
                        "temperature": 0,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_text},
                        ],
                    },
                )
                resp.raise_for_status()
                body = resp.json()
                raw_text = body["choices"][0]["message"]["content"]
                usage = body.get("usage", {})
                parsed = repair_json(raw_text)
                latency_ms = round((time.perf_counter() - start) * 1000, 1)
                _append_jsonl(
                    COST_LOG,
                    {
                        "model": settings.llm_model,
                        "latency_ms": latency_ms,
                        "prompt_tokens": usage.get("prompt_tokens", 0),
                        "completion_tokens": usage.get("completion_tokens", 0),
                        "total_tokens": usage.get("total_tokens", 0),
                    },
                )
                return parsed
        except Exception as exc:
            last_error = str(exc)
            _append_jsonl(
                QUARANTINE_LOG,
                {"attempt": attempt + 1, "input": user_text, "error": last_error},
            )
    raise RuntimeError(f"LLM failed after retries: {last_error}")
