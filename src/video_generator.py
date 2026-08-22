"""
Generates short, reel-style (vertical) marketing video clips via Skywork's
video generation API.

Skywork's publicly documented backend (used by their official
"skywork-design" agent skill: https://github.com/SkyworkAI/Skywork-Skills)
exposes image generation at `POST {gateway}/api/sse/image/create` over
Server-Sent Events, authenticated with `Authorization: Bearer
<SKYWORK_API_KEY>` (see `src/image_generator.py`). Skywork has not published
an equivalent skill/doc for video generation, so this module calls the same
gateway's video endpoint by analogy (`/api/sse/video/create`) using the same
request/response shape as the documented image endpoint. If Skywork returns
404 for this path, check https://skywork.ai/?openApiKeySetting=1 for their
current video endpoint and update SKYWORK_VIDEO_ENDPOINT below.
"""

import json
import os
import urllib.error
import urllib.request

SKYWORK_GATEWAY_URL = "https://api-tools.skywork.ai/theme-gateway"
SKYWORK_VIDEO_ENDPOINT = f"{SKYWORK_GATEWAY_URL}/api/sse/video/create"

VALID_ASPECT_RATIOS = ["1:1", "3:4", "4:3", "9:16", "16:9"]

# Reels/Stories-style vertical short-form video.
REEL_ASPECT_RATIO = "9:16"
REEL_DURATION_SECONDS = 15


class SkyworkVideoError(RuntimeError):
    pass


def get_skywork_api_key():
    api_key = os.environ.get("SKYWORK_API_KEY", "")
    if not api_key:
        raise SkyworkVideoError(
            "SKYWORK_API_KEY is not set. See README.md for how to get one."
        )
    return api_key


def _parse_sse_stream(resp):
    """Yield (event_type, data_dict) from an SSE byte stream."""
    cur_event = None
    cur_data = None
    for line in resp:
        line = line.decode("utf-8", errors="replace").rstrip("\r\n")
        if line == "":
            if cur_event is not None and cur_data is not None:
                yield cur_event, _safe_json(cur_data)
            cur_event = None
            cur_data = None
            continue
        if line.startswith("event:"):
            cur_event = line[6:].strip()
        elif line.startswith("data:"):
            cur_data = line[5:].strip()

    if cur_event is not None and cur_data is not None:
        yield cur_event, _safe_json(cur_data)


def _safe_json(text):
    try:
        data = json.loads(text) if text else {}
    except json.JSONDecodeError:
        data = {}
    return data if isinstance(data, dict) else {}


def _call_sse(url, body, on_progress=None):
    api_key = get_skywork_api_key()
    payload = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
            "Authorization": f"Bearer {api_key}",
        },
    )

    success_data = None
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            for event_type, event_data in _parse_sse_stream(resp):
                if event_type == "progress" and on_progress:
                    on_progress(event_data.get("percentage", 0), event_data.get("message", ""))
                elif event_type == "success":
                    success_data = event_data
                elif event_type == "error":
                    raise SkyworkVideoError(event_data.get("message", str(event_data)))
    except urllib.error.HTTPError as e:
        body_text = e.read().decode("utf-8", errors="replace")
        raise SkyworkVideoError(f"HTTP error {e.code}: {body_text}") from e
    except urllib.error.URLError as e:
        raise SkyworkVideoError(f"Request failed: {e}") from e

    return success_data


def _download(file_url, output_path):
    out_abs = os.path.abspath(output_path)
    os.makedirs(os.path.dirname(out_abs) or ".", exist_ok=True)
    req = urllib.request.Request(file_url, method="GET")
    with urllib.request.urlopen(req, timeout=300) as r:
        with open(out_abs, "wb") as f:
            f.write(r.read())
    return out_abs


def generate_video(
    prompt,
    output_path,
    aspect_ratio=REEL_ASPECT_RATIO,
    duration_seconds=REEL_DURATION_SECONDS,
    on_progress=None,
):
    """
    Generate a short, vertical reel-style video clip from a text prompt via
    Skywork and save it to output_path. Returns the absolute path of the
    saved video.
    """
    if aspect_ratio not in VALID_ASPECT_RATIOS:
        raise SkyworkVideoError(
            f"Invalid aspect_ratio {aspect_ratio!r}; choose from {VALID_ASPECT_RATIOS}"
        )

    body = {
        "title": prompt[:60],
        "content": prompt,
        "style": {"aspect_ratio": aspect_ratio},
        "options": {"duration": duration_seconds},
        "source_platform": "",
    }

    result = _call_sse(SKYWORK_VIDEO_ENDPOINT, body, on_progress=on_progress)
    if not result:
        raise SkyworkVideoError("No success response from Skywork video API.")

    file_url = result.get("file_url")
    if not file_url:
        raise SkyworkVideoError(f"No file_url in response: {result}")

    return _download(file_url, output_path)
