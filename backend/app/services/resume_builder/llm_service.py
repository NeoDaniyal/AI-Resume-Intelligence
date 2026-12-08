import json
import re
import httpx
from app.config import LLM_BASE_URL, LLM_MODEL


def _extract_json_text(raw_content: str) -> str:
    cleaned = re.sub(r"<think>.*?</think>", "", raw_content, flags=re.DOTALL).strip()
    fenced_match = re.search(
        r"```(?:json)?\s*([\s\S]*?)\s*```", cleaned, flags=re.IGNORECASE
    )
    if fenced_match:
        return fenced_match.group(1).strip()

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return cleaned[start : end + 1].strip()

    return cleaned


async def generate_with_llm(
    system_prompt: str,
    user_prompt: str,
    temperature: float = 0.3,
    num_predict: int = 350,
) -> dict:
    base_url = LLM_BASE_URL.rstrip("/").removesuffix("/v1")
    url = f"{base_url}/api/chat"

    payload = {
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "stream": True,
        "keep_alive": "30m",
        "options": {
            "temperature": temperature,
            "num_predict": min(num_predict, 400),
            "num_ctx": 2048,
        },
    }
    if "qwen3" in LLM_MODEL.lower():
        payload["think"] = False

    timeout = httpx.Timeout(connect=5.0, read=35.0, write=10.0, pool=5.0)
    chunks: list[str] = []

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            async with client.stream("POST", url, json=payload) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    data = json.loads(line)
                    token = data.get("message", {}).get("content", "")
                    if token:
                        chunks.append(token)
                    if data.get("done"):
                        break
    except httpx.ConnectError as exc:
        raise RuntimeError(
            f"Could not connect to Ollama at {base_url}. Ensure Ollama is running."
        ) from exc
    except httpx.TimeoutException as exc:
        raise RuntimeError(
            f"Ollama timed out after 35s while running '{LLM_MODEL}'."
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"Ollama returned HTTP {exc.response.status_code}"
        ) from exc

    raw_content = "".join(chunks)
    if not raw_content.strip():
        raise RuntimeError("Ollama returned an empty response.")

    json_text = _extract_json_text(raw_content)
    try:
        parsed = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"LLM returned invalid JSON: {raw_content[:300]}") from exc

    if not isinstance(parsed, dict):
        raise RuntimeError(f"Expected JSON object from LLM, got {type(parsed).__name__}.")

    return parsed