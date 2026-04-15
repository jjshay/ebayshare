"""Claude vision → SEO eBay title (<=79 chars) + HTML description."""
import base64
import json
import os
import re
from anthropic import Anthropic

MODEL = "claude-sonnet-4-5"
MAX_TITLE = 79

SYSTEM = """You are an expert eBay art-listing copywriter for Gauntlet Gallery.
Output ONLY a JSON object with keys: artist, title, description_html, category, keywords.

Rules:
- `title`: <=79 chars, SEO-optimized, front-load artist + piece name + key attributes (signed, numbered, year, edition size). No emojis. Title Case.
- `description_html`: clean semantic HTML. Use <h2>, <p>, <ul><li>, <strong>. No <script>, no inline styles, no <html>/<body>. Include: intro paragraph, bulleted specs (Artist, Title, Year, Medium, Edition, Signed, Dimensions, Condition), authenticity note, shipping note, hashtag-style keyword block at bottom. No color tags, no CSS.
- `artist`: canonical artist name (e.g., "Shepard Fairey").
- `category`: one of FRAMED, PRINT, DOLLAR, ORIGINAL, LETTERPRESS.
- `keywords`: array of 8-15 SEO keywords.
If details are missing from input, infer from context or leave blank — do NOT fabricate edition numbers or signatures.
"""


def _client() -> Anthropic:
    return Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


def _extract_json(text: str) -> dict:
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        raise ValueError(f"No JSON in model output: {text[:200]}")
    return json.loads(m.group(0))


def generate(image_bytes: bytes | None, image_mime: str | None, user_text: str) -> dict:
    content = []
    if image_bytes:
        content.append({
            "type": "image",
            "source": {
                "type": "base64",
                "media_type": image_mime or "image/jpeg",
                "data": base64.b64encode(image_bytes).decode(),
            },
        })
    prompt = user_text.strip() if user_text else "Analyze this artwork image for an eBay listing."
    content.append({"type": "text", "text": prompt})

    resp = _client().messages.create(
        model=MODEL,
        max_tokens=2048,
        system=SYSTEM,
        messages=[{"role": "user", "content": content}],
    )
    raw = next((getattr(b, "text", "") for b in resp.content if getattr(b, "type", None) == "text"), "")
    data = _extract_json(raw)

    # Enforce 79-char title
    if len(data.get("title", "")) > MAX_TITLE:
        data["title"] = data["title"][:MAX_TITLE].rstrip()

    data.setdefault("artist", "Unknown")
    data.setdefault("category", "PRINT")
    data.setdefault("keywords", [])
    data.setdefault("description_html", "<p>Listing description.</p>")
    return data
