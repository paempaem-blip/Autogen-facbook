#!/usr/bin/env python3
"""
Generate today's Facebook marketing post for the pet cleaning pad and
publish it to the configured Facebook Page.

Usage:
    python generate_and_post.py                 # generate + post today's rotated theme
    python generate_and_post.py --dry-run        # generate only, print, don't post
    python generate_and_post.py --theme owner_testimonial_skin
    python generate_and_post.py --image path/to/photo.jpg
"""

import argparse
import sys

from dotenv import load_dotenv

load_dotenv()

import config
from src import history as history_store
from src.content_generator import generate_caption
from src.facebook_poster import FacebookPoster, FacebookPostError
from src.themes import THEMES, theme_by_id


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Generate the caption and print it, but do not post to Facebook.",
    )
    parser.add_argument(
        "--theme",
        help="Force a specific theme id instead of using the daily rotation. "
        f"Options: {', '.join(t['id'] for t in THEMES)}",
    )
    parser.add_argument(
        "--image",
        help="Optional path to a local image to attach to the post.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    history = history_store.load_history()

    if args.theme:
        theme = theme_by_id(args.theme)
        theme_index = next(i for i, t in enumerate(THEMES) if t["id"] == args.theme)
    else:
        theme_index = history_store.next_theme_index(history, len(THEMES))
        theme = THEMES[theme_index]

    recent = history_store.recent_captions(history, config.RECENT_CAPTIONS_CONTEXT)

    print(f"Theme: {theme['id']} -- {theme['label']}")
    print("Generating caption with Claude...")

    caption = generate_caption(
        theme=theme,
        product=config.PRODUCT,
        recent_captions=recent,
        model=config.ANTHROPIC_MODEL,
    )

    print("\n----- Generated post -----")
    print(caption)
    print("---------------------------\n")

    fb_response = None

    if args.dry_run:
        print("Dry run: not posting to Facebook.")
    else:
        try:
            poster = FacebookPoster(graph_api_version=config.FB_GRAPH_API_VERSION)
            if args.image:
                fb_response = poster.post_photo(caption, args.image)
            else:
                fb_response = poster.post_text(caption)
            print(f"Posted to Facebook: {fb_response}")
        except FacebookPostError as e:
            print(f"Failed to post to Facebook: {e}", file=sys.stderr)
            history_store.record_post(
                history, theme["id"], theme_index, caption, fb_response=None, dry_run=True
            )
            history_store.save_history(history)
            sys.exit(1)

    history_store.record_post(
        history, theme["id"], theme_index, caption, fb_response=fb_response, dry_run=args.dry_run
    )
    history_store.save_history(history)


if __name__ == "__main__":
    main()
