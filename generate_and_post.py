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
from datetime import datetime

from dotenv import load_dotenv

load_dotenv()

import config
from src import history as history_store
from src.content_generator import ContentGenerationError, build_video_prompt, generate_caption
from src.facebook_poster import FacebookPoster, FacebookPostError
from src.themes import THEMES, theme_by_id
from src.video_generator import SkyworkVideoError, generate_video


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
    parser.add_argument(
        "--video",
        action="store_true",
        help="Generate a short video with Skywork and attach it to the post "
        "instead of a photo. Requires SKYWORK_API_KEY.",
    )
    parser.add_argument(
        "--video-prompt",
        help="Override the auto-generated Skywork video prompt (implies --video).",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.video_prompt:
        args.video = True

    if args.image and args.video:
        print("--image and --video/--video-prompt are mutually exclusive.", file=sys.stderr)
        sys.exit(1)

    history = history_store.load_history()

    if args.theme:
        theme = theme_by_id(args.theme)
        theme_index = next(i for i, t in enumerate(THEMES) if t["id"] == args.theme)
    else:
        theme_index = history_store.next_theme_index(history, len(THEMES))
        theme = THEMES[theme_index]

    recent = history_store.recent_captions(history, config.RECENT_CAPTIONS_CONTEXT)

    print(f"Theme: {theme['id']} -- {theme['label']}")
    print("Generating caption via OpenRouter...")

    try:
        caption = generate_caption(
            theme=theme,
            product=config.PRODUCT,
            recent_captions=recent,
            model=config.OPENROUTER_MODEL,
        )
    except ContentGenerationError as e:
        print(f"Failed to generate caption: {e}", file=sys.stderr)
        sys.exit(1)

    print("\n----- Generated post -----")
    print(caption)
    print("---------------------------\n")

    video_path = None
    if args.video:
        video_prompt = args.video_prompt or build_video_prompt(theme, config.PRODUCT)
        print(f"Generating video with Skywork...\nPrompt: {video_prompt}")
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        try:
            video_path = generate_video(
                prompt=video_prompt,
                output_path=f"data/videos/{theme['id']}-{timestamp}.mp4",
                on_progress=lambda pct, msg: print(f"[{pct:.0f}%] {msg}"),
            )
            print(f"Video saved: {video_path}\n")
        except SkyworkVideoError as e:
            print(f"Failed to generate video: {e}", file=sys.stderr)
            sys.exit(1)

    fb_response = None

    if args.dry_run:
        print("Dry run: not posting to Facebook.")
    else:
        try:
            poster = FacebookPoster(graph_api_version=config.FB_GRAPH_API_VERSION)
            if video_path:
                fb_response = poster.post_video(caption, video_path)
            elif args.image:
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
