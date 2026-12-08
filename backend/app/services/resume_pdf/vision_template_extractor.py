import base64
from collections import Counter
from io import BytesIO
import json
import os
import re
import httpx
from app.services.resume_pdf.schemas import CustomLayoutConfig

try:
    from PIL import Image
except ImportError:
    Image = None

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
VISION_MODEL = os.getenv("OLLAMA_VISION_MODEL", "qwen2.5vl:3b")

VISION_PROMPT = """
Analyze this resume image's visual layout and styling. Ignore the person's text content and extract ONLY the design structure as valid JSON:
{
  "layout_type": "single_column" or "two_column_left" or "two_column_right",
  "accent_color": "#HEXCODE of primary heading/accent color (e.g. #1D4ED8)",
  "sidebar_bg": "#HEXCODE of sidebar background if two-column else #F1F5F9",
  "header_style": "centered" or "left_accent" or "banner",
  "section_style": "underline" or "tinted_bar" or "uppercase_minimal",
  "skill_style": "pills" or "comma_list" or "bullets",
  "font_family": "Helvetica" or "Times-Roman",
  "sidebar_sections": ["skills", "education", "certifications"],
  "main_sections": ["summary", "experience", "projects", "achievements"]
}
Return ONLY valid JSON with no markdown or extra text.
"""


def _sanitize_hex(color: str | None, fallback: str) -> str:
    if isinstance(color, str) and re.fullmatch(r"^#[0-9A-Fa-f]{6}$", color.strip()):
        return color.strip()
    return fallback


def _extract_layout_with_pillow(image_bytes: bytes) -> CustomLayoutConfig:
    """Fast local fallback that detects dominant accent color and column layout from pixels."""
    if Image is None:
        return CustomLayoutConfig()

    img = Image.open(BytesIO(image_bytes)).convert("RGB")
    img.thumbnail((300, 420))
    w, h = img.size
    pixels = list(img.getdata())

    saturated = [
        (r, g, b)
        for (r, g, b) in pixels
        if max(r, g, b) - min(r, g, b) > 45 and 25 < (r + g + b) / 3 < 235
    ]
    if saturated:
        quantized = [((r // 16) * 16, (g // 16) * 16, (b // 16) * 16) for r, g, b in saturated]
        top_rgb = Counter(quantized).most_common(1)[0][0]
        accent_hex = "#{:02X}{:02X}{:02X}".format(*top_rgb)
    else:
        accent_hex = "#1D4ED8"

    left_strip = [
        img.getpixel((x, y))
        for x in range(int(w * 0.05), int(w * 0.25))
        for y in range(int(h * 0.2), int(h * 0.8))
    ]
    right_strip = [
        img.getpixel((x, y))
        for x in range(int(w * 0.75), int(w * 0.95))
        for y in range(int(h * 0.2), int(h * 0.8))
    ]

    left_avg = sum(sum(p) / 3 for p in left_strip) / max(len(left_strip), 1)
    right_avg = sum(sum(p) / 3 for p in right_strip) / max(len(right_strip), 1)

    if left_avg < 238 and left_avg + 10 < right_avg:
        layout_type = "two_column_left"
        sidebar_rgb = Counter(
            [((r // 8) * 8, (g // 8) * 8, (b // 8) * 8) for r, g, b in left_strip]
        ).most_common(1)[0][0]
        sidebar_bg = "#{:02X}{:02X}{:02X}".format(*sidebar_rgb)
    elif right_avg < 238 and right_avg + 10 < left_avg:
        layout_type = "two_column_right"
        sidebar_rgb = Counter(
            [((r // 8) * 8, (g // 8) * 8, (b // 8) * 8) for r, g, b in right_strip]
        ).most_common(1)[0][0]
        sidebar_bg = "#{:02X}{:02X}{:02X}".format(*sidebar_rgb)
    else:
        layout_type = "single_column"
        sidebar_bg = "#F1F5F9"

    top_strip = [
        img.getpixel((x, y))
        for x in range(int(w * 0.1), int(w * 0.9))
        for y in range(0, int(h * 0.14))
    ]
    top_avg = sum(sum(p) / 3 for p in top_strip) / max(len(top_strip), 1)
    header_style = "banner" if top_avg < 180 else "left_accent"

    return CustomLayoutConfig(
        layout_type=layout_type,
        accent_color=accent_hex,
        sidebar_bg=sidebar_bg,
        header_style=header_style,
        section_style="underline",
        skill_style="comma_list",
        font_family="Helvetica",
    )


async def extract_layout_from_image(image_bytes: bytes) -> CustomLayoutConfig:
    encoded_image = base64.b64encode(image_bytes).decode("utf-8")
    payload = {
        "model": VISION_MODEL,
        "prompt": VISION_PROMPT,
        "images": [encoded_image],
        "format": "json",
        "stream": False,
    }
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload)
            response.raise_for_status()
            raw_json = response.json().get("response", "{}")

        parsed = json.loads(raw_json)
        parsed["accent_color"] = _sanitize_hex(parsed.get("accent_color"), "#1D4ED8")
        parsed["sidebar_bg"] = _sanitize_hex(parsed.get("sidebar_bg"), "#F1F5F9")
        return CustomLayoutConfig(**parsed)
    except Exception:
        return _extract_layout_with_pillow(image_bytes)