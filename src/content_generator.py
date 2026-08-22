"""
Generates a Facebook caption for a given theme using the Claude API.
"""

import os
import anthropic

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


def build_image_prompt(theme, product):
    """Build a short visual prompt for the Skywork image generator."""
    return (
        f"A marketing photo for {product['name']}, a {product['category']}. "
        f"{theme['brief']} Key benefit to visually convey: "
        f"{product['key_benefits'][0]}. Warm, natural lighting, a realistic "
        f"dog or cat, clean and upbeat mood, no on-screen text or logos."
    )


def build_video_prompt(theme, product):
    """Build a short visual prompt for the Skywork reel/video generator."""
    return (
        f"A short vertical marketing video for {product['name']}, a "
        f"{product['category']}. {theme['brief']} Key benefit to visually "
        f"convey: {product['key_benefits'][0]}. Warm, natural lighting, a "
        f"realistic dog or cat, upbeat and wholesome mood, no on-screen "
        f"text or logos."
    )


def generate_caption(theme, product, recent_captions=None, model="claude-sonnet-5"):
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env

    message = client.messages.create(
        model=model,
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": build_user_prompt(theme, product, recent_captions or []),
            }
        ],
    )

    return message.content[0].text.strip()
