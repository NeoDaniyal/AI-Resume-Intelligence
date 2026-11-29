import json
import re
import httpx
from app.config import LLM_BASE_URL, LLM_MODEL


def _extract_json_text(raw_content: str) -> str:
    cleaned = re.sub(r"<think>.*?</think>", "", raw_content, flags=re.DOTALL).strip()
    fenced_match = re.search(r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned, flags=re.IGNORECASE)
    if fenced_match:
        return fenced_match.group(1).strip()
    return cleaned


async def generate_with_llm(system_prompt: str, user_prompt: str) -> dict:
    # Strip /v1 if present so we hit Ollama's native /api/chat endpoint
    base_url = LLM_BASE_URL.rstrip("/").removesuffix("/v1")
    url = f"{base_url}/api/chat"

    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": False,
        "think": False,      # Disables slow <think> reasoning tokens in qwen3
        "format": "json",    # Forces Ollama to output valid JSON directly
        "options": {
            "temperature": 0.4,
        },
    }

    timeout = httpx.Timeout(300.0, connect=10.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(url, json=payload)
        response.raise_for_status()
        data = response.json()

    raw_content = data["message"]["content"]
    json_text = _extract_json_text(raw_content)

    try:
        return json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"LLM returned invalid JSON: {raw_content}") from exc