"""
Generates a Facebook caption for a given theme using an LLM via OpenRouter.
"""

import os
import requests

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

SYSTEM_PROMPT = """\
You are a social media copywriter for a small pet-products brand. You write \
short, warm, scroll-stopping Facebook posts. You follow the brand voice \
exactly and never make medical claims (no "cures", "treats", "heals" -- use \
"helps keep clean", "supports", "part of a routine" instead). Keep posts \
between 40 and 120 words, written for a Facebook feed (conversational, \
1-3 short paragraphs or line breaks, tasteful emoji use, no markdown). End \
with a clear call-to-action and a short set of relevant hashtags. Output \
ONLY the finished post text -- no preamble, no explanation, no quotes \
around it.\
"""


def build_user_prompt(theme, product, recent_captions):
    lines = [
        f"Product: {product['name']} ({product['category']})",
        f"Product description: {product['description']}",
        "Key benefits:",
    ]
    lines += [f"- {b}" for b in product["key_benefits"]]
    lines.append(f"Brand voice: {product['brand_voice']}")
    lines.append(f"Call to action to include: {product['call_to_action']}")
    lines.append(f"Hashtags to choose from (pick 3-5 relevant ones): {', '.join(product['hashtags'])}")
    lines.append("")
    lines.append(f"Today's post angle: {theme['label']}")
    lines.append(f"Angle guidance: {theme['brief']}")

    if recent_captions:
        lines.append("")
        lines.append(
            "Avoid repeating the wording, jokes, or structure of these "
            "recent posts:"
        )
        for i, cap in enumerate(recent_captions, 1):
            lines.append(f"{i}. {cap}")

    lines.append("")
    lines.append("Write today's Facebook post now.")
    return "\n".join(lines)


def build_video_prompt(theme, product):
    """Build a short visual prompt for the Skywork video generator."""
    return (
        f"A short vertical marketing video for {product['name']}, a "
        f"{product['category']}. {theme['brief']} Key benefit to visually "
        f"convey: {product['key_benefits'][0]}. Warm, natural lighting, a "
        f"realistic dog or cat, upbeat and wholesome mood, no on-screen "
        f"text or logos."
    )


class ContentGenerationError(RuntimeError):
    pass


def generate_caption(theme, product, recent_captions=None, model="openai/gpt-4o-mini"):
    api_key = os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key:
        raise ContentGenerationError(
            "OPENROUTER_API_KEY is not set. See README.md for how to get one."
        )

    resp = requests.post(
        OPENROUTER_URL,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "max_tokens": 500,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": build_user_prompt(theme, product, recent_captions or []),
                },
            ],
        },
        timeout=60,
    )

    if resp.status_code >= 400:
        raise ContentGenerationError(f"OpenRouter API error {resp.status_code}: {resp.text}")

    data = resp.json()
    try:
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError) as e:
        raise ContentGenerationError(f"Unexpected OpenRouter response: {data}") from e
