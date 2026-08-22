"""
Generates marketing images via Skywork's image generation API.

This calls the same backend used by Skywork's official "skywork-design"
agent skill (https://github.com/SkyworkAI/Skywork-Skills/tree/main/skywork-design):
`POST {gateway}/api/sse/image/create` on `api-tools.skywork.ai/theme-gateway`,
authenticated with `Authorization: Bearer <SKYWORK_API_KEY>` and streamed back
over Server-Sent Events (`progress` / `success` / `error` events).
"""

import json
import os
import urllib.error
import urllib.request

SKYWORK_GATEWAY_URL = "https://api-tools.skywork.ai/theme-gateway"
SKYWORK_IMAGE_ENDPOINT = f"{SKYWORK_GATEWAY_URL}/api/sse/image/create"

VALID_ASPECT_RATIOS = ["1:1", "3:4", "4:3", "9:16", "16:9"]


class SkyworkImageError(RuntimeError):
    pass


def get_skywork_api_key():
    api_key = os.environ.get("SKYWORK_API_KEY", "")
    if not api_key:
        raise SkyworkImageError(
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
        with urllib.request.urlopen(req, timeout=300) as resp:
            for event_type, event_data in _parse_sse_stream(resp):
                if event_type == "progress" and on_progress:
                    on_progress(event_data.get("percentage", 0), event_data.get("message", ""))
                elif event_type == "success":
                    success_data = event_data
                elif event_type == "error":
                    raise SkyworkImageError(event_data.get("message", str(event_data)))
    except urllib.error.HTTPError as e:
        body_text = e.read().decode("utf-8", errors="replace")
        raise SkyworkImageError(f"HTTP error {e.code}: {body_text}") from e
    except urllib.error.URLError as e:
        raise SkyworkImageError(f"Request failed: {e}") from e

    return success_data


def _download(file_url, output_path):
    out_abs = os.path.abspath(output_path)
    os.makedirs(os.path.dirname(out_abs) or ".", exist_ok=True)
    req = urllib.request.Request(file_url, method="GET")
    with urllib.request.urlopen(req, timeout=120) as r:
        with open(out_abs, "wb") as f:
            f.write(r.read())
    return out_abs


def generate_image(prompt, output_path, aspect_ratio="4:3", resolution="1024x1024", on_progress=None):
    """
    Generate a marketing image from a text prompt via Skywork and save it to
    output_path. Returns the absolute path of the saved image.
    """
    if aspect_ratio not in VALID_ASPECT_RATIOS:
        raise SkyworkImageError(
            f"Invalid aspect_ratio {aspect_ratio!r}; choose from {VALID_ASPECT_RATIOS}"
        )

    body = {
        "title": prompt[:60],
        "content": prompt,
        "style": {"aspect_ratio": aspect_ratio},
        "options": {"resolution": resolution},
        "source_platform": "",
    }

    result = _call_sse(SKYWORK_IMAGE_ENDPOINT, body, on_progress=on_progress)
    if not result:
        raise SkyworkImageError("No success response from Skywork image API.")

    file_url = result.get("file_url")
    if not file_url:
        raise SkyworkImageError(f"No file_url in response: {result}")

    return _download(file_url, output_path)
