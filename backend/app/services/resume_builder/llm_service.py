import json
import re
import httpx
from app.config import LLM_BASE_URL, LLM_MODEL


def _extract_json_text(raw_content: str) -> str:
    # 1. Strip any residual <think> reasoning tags
    cleaned = re.sub(r"<think>.*?</think>", "", raw_content, flags=re.DOTALL).strip()

    # 2. Extract fenced ```json ... ``` block if present
    fenced_match = re.search(
        r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned, flags=re.IGNORECASE
    )
    if fenced_match:
        return fenced_match.group(1).strip()

    # 3. Fallback: slice from first '{' to last '}' if prose leaked around JSON
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return cleaned[start : end + 1].strip()

    return cleaned


async def generate_with_llm(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.4,
    num_predict: int = 2048,
) -> dict:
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
            "temperature": temperature,
            "num_predict": num_predict,
        },
    }

    timeout = httpx.Timeout(300.0, connect=10.0)
    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
    except httpx.ConnectError as exc:
        raise RuntimeError(
            f"Could not connect to Ollama at {base_url}. Ensure Ollama is running."
        ) from exc
    except httpx.TimeoutException as exc:
        raise RuntimeError(
            f"Ollama request timed out while running model '{LLM_MODEL}'."
        ) from exc
    except httpx.HTTPStatusError as exc:
        detail = exc.response.text[:300]
        raise RuntimeError(
            f"Ollama returned HTTP {exc.response.status_code}: {detail}"
        ) from exc

    raw_content = data.get("message", {}).get("content", "")
    if not raw_content.strip():
        raise RuntimeError("Ollama returned an empty response.")

    json_text = _extract_json_text(raw_content)

    try:
        parsed = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"LLM returned invalid JSON: {raw_content[:400]}") from exc

    if not isinstance(parsed, dict):
        raise RuntimeError(
            f"Expected JSON object from LLM, got {type(parsed).__name__}."
        )

    return parsed