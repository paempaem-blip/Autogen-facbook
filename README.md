# Pet Cleaning Pad — Facebook Content Generator

Generates a fresh, on-brand Facebook marketing post every day for a pet
cleaning pad product, and publishes it straight to your Facebook Page.

Each day it rotates through content angles so posts don't repeat:

- A dog or cat happily being cleaned with the pad
- Owner testimonials about keeping irritated/infected skin spots clean
- Before/after cleaning transformations
- Convenience / on-the-go use
- Gentle pet skin-care tips
- Multi-pet households
- Reassurance for sensitive-skin pets

Claude writes the caption; the app posts it to your Facebook Page via the
Graph API. It can optionally auto-generate the post image too, via
[Skywork](https://skywork.ai) — see "Generating images with Skywork" below —
or generate and publish a short, vertical Reel instead, see "Creating
reel-style videos" below.

## 1. Install

```bash
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`:

- `ANTHROPIC_API_KEY` — from https://console.anthropic.com/settings/keys
- `FB_PAGE_ID` — your Facebook Page's ID
- `FB_PAGE_ACCESS_TOKEN` — a long-lived Page access token (see below)

## 2. Get a Facebook Page Access Token

1. Create a Facebook App at https://developers.facebook.com/apps (type: "Business").
2. Add the **Facebook Login for Business** or use **Graph API Explorer**
   (https://developers.facebook.com/tools/explorer/) to generate a **User**
   access token for your account, requesting these permissions:
   - `pages_manage_posts`
   - `pages_read_engagement`
   - `pages_show_list`
3. Exchange the short-lived user token for a long-lived one (60 days) using
   the [Access Token Debugger](https://developers.facebook.com/tools/debug/accesstoken/)
   or the `oauth/access_token` endpoint.
4. Use the long-lived user token to fetch your **Page** access token:
   `GET /me/accounts` returns each Page you manage with its own
   `access_token`. Page access tokens obtained this way from a long-lived
   user token do not expire.
5. Put that Page token in `.env` as `FB_PAGE_ACCESS_TOKEN`, and the Page's
   `id` from the same response as `FB_PAGE_ID`.

Your Facebook user account must be an admin of the Page, and (depending on
your app's review status) the app may need to be in Development mode with
your account added as a tester, or pass App Review for `pages_manage_posts`
to post to a Page you don't personally administer.

## 3. Customize your product details

Edit `config.py` — product name, description, benefits, brand voice,
hashtags, and call-to-action. This is what Claude uses to write every post,
so the more specific and accurate it is, the better the output.

## 4. Try it

Generate a caption without posting:

```bash
python generate_and_post.py --dry-run
```

Generate and actually post to your Page:

```bash
python generate_and_post.py
```

Force a specific angle instead of the daily rotation:

```bash
python generate_and_post.py --theme owner_testimonial_skin --dry-run
```

Attach a local photo to the post:

```bash
python generate_and_post.py --image path/to/photo.jpg
```

Auto-generate the photo with Skywork instead:

```bash
python generate_and_post.py --generate-image --dry-run
```

Generate and publish a reel-style video instead:

```bash
python generate_and_post.py --reel --dry-run
```

Each run is recorded in `data/history.json`, which tracks which theme ran
last (so the rotation advances) and recent captions (so Claude avoids
repeating itself).

## 5. Run it daily

### Option A — GitHub Actions (no server needed)

A workflow is already set up at `.github/workflows/daily-post.yml`, scheduled
for 14:00 UTC daily. To enable it:

1. In your GitHub repo, go to **Settings → Secrets and variables → Actions**.
2. Add repo secrets: `ANTHROPIC_API_KEY`, `FB_PAGE_ID`, `FB_PAGE_ACCESS_TOKEN`
   (and `SKYWORK_API_KEY` if the workflow uses `--generate-image` or `--reel`).
3. Push this repo to GitHub. The workflow runs automatically on schedule, and
   commits the updated `data/history.json` back so the rotation keeps
   advancing across runs. You can also trigger it manually from the
   **Actions** tab (`workflow_dispatch`).

Adjust the `cron` line in the workflow file to change the time.

### Option B — Your own cron job

On any machine with Python and this repo checked out:

```cron
0 14 * * * cd /path/to/Autogen-facbook && /usr/bin/python3 generate_and_post.py >> logs/daily-post.log 2>&1
```

Make sure `.env` is present in that directory (cron doesn't load your shell
profile, but `python-dotenv` reads `.env` directly).

## Generating images with Skywork

`generate_and_post.py --generate-image` generates a marketing photo with
[Skywork](https://skywork.ai) and attaches it to the post instead of a local
file passed via `--image`.

### Get a Skywork API key

1. Go to https://skywork.ai and sign in.
2. Open account settings -> API Key
   (or go straight to https://skywork.ai/?openApiKeySetting=1).
3. Create or copy your API key.
4. Put it in `.env` as `SKYWORK_API_KEY`.

### Use it

```bash
# Auto-build the image prompt from today's rotated theme + product config
python generate_and_post.py --generate-image --dry-run

# Post it for real
python generate_and_post.py --generate-image

# Override the prompt yourself
python generate_and_post.py --image-prompt "A golden retriever puppy getting gently wiped down after a muddy walk" --dry-run
```

Generated images are saved under `data/images/` (gitignored) before being
uploaded. `--image`, `--generate-image`/`--image-prompt`, and `--reel` are
all mutually exclusive -- a post attaches at most one photo or video.

### How the connection works

`src/image_generator.py` connects to Skywork's `theme-gateway` backend --
the same one used by Skywork's official `skywork-design` agent skill (see
[SkyworkAI/Skywork-Skills](https://github.com/SkyworkAI/Skywork-Skills/tree/main/skywork-design)):

- Base URL: `https://api-tools.skywork.ai/theme-gateway`
- Endpoint: `POST /api/sse/image/create`
- Headers: `Authorization: Bearer <SKYWORK_API_KEY>`, `Content-Type: application/json`,
  `Accept: text/event-stream`
- Body: `{"title": ..., "content": <prompt>, "style": {"aspect_ratio": ...}, "options": {"resolution": ...}, "source_platform": ""}`
- Response: a Server-Sent Events stream with `progress`, `success`, and
  `error` events; the `success` event's `file_url` is downloaded to save
  the image.

## Creating reel-style videos

`generate_and_post.py --reel` generates a short, vertical (9:16) video clip
with Skywork and publishes it as a **Facebook Reel** (not a regular video
post) on your Page.

### Use it

```bash
# Auto-build the video prompt from today's rotated theme + product config
python generate_and_post.py --reel --dry-run

# Post it for real
python generate_and_post.py --reel

# Override the prompt yourself
python generate_and_post.py --reel-prompt "A golden retriever puppy getting gently wiped down after a muddy walk" --dry-run
```

Generated clips are saved under `data/videos/` (gitignored) before being
uploaded, as short (~15s), vertical, 9:16 clips -- the shape Reels/Stories
are designed for.

### How the connection works

**Generating the clip (Skywork):** `src/video_generator.py` calls the same
`api-tools.skywork.ai/theme-gateway` backend as the image generator above,
at the analogous path `/api/sse/video/create`, with the same auth
(`Authorization: Bearer <SKYWORK_API_KEY>`) and SSE response shape. Skywork
has **not** published an official skill/doc for this video endpoint (only
for image generation), so this is inferred by analogy from the documented
image endpoint. If Skywork's real video path differs you'll see an HTTP
error (e.g. 404) naming the URL that was called -- check
https://skywork.ai/?openApiKeySetting=1 for their current video endpoint and
update `SKYWORK_VIDEO_ENDPOINT` in `src/video_generator.py`.

**Publishing as a Reel (Facebook):** posting a video to a Page's regular
`/photos` or `/videos` endpoint does not make it a Reel. `FacebookPoster.post_reel()`
uses Meta's dedicated [Reels Publishing API](https://developers.facebook.com/docs/video-api/guides/reels-publishing/),
a three-phase flow:

1. `POST /{page-id}/video_reels?upload_phase=start` -> returns a `video_id`
   (and usually an `upload_url`).
2. `POST https://rupload.facebook.com/video-upload/{version}/{video_id}`
   with the raw video bytes as the body and headers
   `Authorization: OAuth <page-access-token>`, `offset: 0`,
   `file_size: <bytes>`, `Content-Type: application/octet-stream`.
3. `POST /{page-id}/video_reels?upload_phase=finish&video_id=<id>&video_state=PUBLISHED&description=<caption>`
   to assemble, encode, and publish the Reel.

Your Page access token needs the same `pages_manage_posts` permission used
for regular posts.

## Project layout

```
config.py                  Product/brand details (edit this)
generate_and_post.py       Main entrypoint
src/themes.py              Rotating content angles
src/content_generator.py   Claude prompt + caption/image/video-prompt generation
src/facebook_poster.py     Facebook Graph API posting (posts + Reels)
src/image_generator.py     Skywork image generation
src/video_generator.py     Skywork reel/video generation
src/history.py             Tracks rotation state + recent captions
data/history.json          Run history (auto-updated)
data/images/                Generated images (gitignored)
data/videos/                Generated reel videos (gitignored)
.github/workflows/         Optional daily GitHub Actions schedule
```
