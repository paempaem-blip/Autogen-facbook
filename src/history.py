"""
Persists which theme was used last and recent captions, so:
  - theme rotation doesn't repeat the same angle two days in a row
  - Claude can see recent captions and avoid repeating itself
"""

import json
import os
from datetime import datetime, timezone

DEFAULT_HISTORY_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "history.json"
)


def load_history(path=DEFAULT_HISTORY_PATH):
    if not os.path.exists(path):
        return {"last_theme_index": -1, "posts": []}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_history(history, path=DEFAULT_HISTORY_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def next_theme_index(history, num_themes):
    return (history.get("last_theme_index", -1) + 1) % num_themes


def recent_captions(history, limit):
    return [p["caption"] for p in history.get("posts", [])[-limit:]]


def record_post(history, theme_id, theme_index, caption, fb_response=None, dry_run=False):
    history["last_theme_index"] = theme_index
    history.setdefault("posts", []).append(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "theme": theme_id,
            "caption": caption,
            "posted": not dry_run,
            "facebook_response": fb_response,
        }
    )
    return history
