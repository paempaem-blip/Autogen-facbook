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

An LLM (via [OpenRouter](https://openrouter.ai)) writes the caption; the app
posts it to your Facebook Page via the Graph API. (Image generation isn't
wired up yet — see "Adding images" below.)

## 1. Install

```bash
pip install -r requirements.txt
cp .env.example .env
```

Fill in `.env`:

- `OPENROUTER_API_KEY` — from https://openrouter.ai/keys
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
hashtags, and call-to-action. This is what the LLM uses to write every post,
so the more specific and accurate it is, the better the output. You can also
change `OPENROUTER_MODEL` there to any model id from
https://openrouter.ai/models.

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

Each run is recorded in `data/history.json`, which tracks which theme ran
last (so the rotation advances) and recent captions (so the LLM avoids
repeating itself).

## 5. Run it daily

### Option A — GitHub Actions (no server needed)

A workflow is already set up at `.github/workflows/daily-post.yml`, scheduled
for 14:00 UTC daily. To enable it:

1. In your GitHub repo, go to **Settings → Secrets and variables → Actions**.
2. Add repo secrets: `OPENROUTER_API_KEY`, `FB_PAGE_ID`, `FB_PAGE_ACCESS_TOKEN`
   (and `SKYWORK_API_KEY` if the workflow uses `--video`).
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

## Adding images later

`FacebookPoster.post_photo()` and `generate_and_post.py --image` already
support attaching a local image file to a post. To auto-generate the image
itself, add an image-generation API call (e.g. OpenAI's `gpt-image-1` or
Stability AI) in a new `src/image_generator.py`, save the result to a temp
file, and pass its path through as `--image` (or wire it directly into
`generate_and_post.py`).

## Generating video posts with Skywork

`generate_and_post.py --video` generates a short marketing video clip with
[Skywork](https://skywork.ai) and posts it to your Page instead of a photo.

### Get a Skywork API key

1. Go to https://skywork.ai and sign in.
2. Open account settings -> API Key
   (or go straight to https://skywork.ai/?openApiKeySetting=1).
3. Create or copy your API key.
4. Put it in `.env` as `SKYWORK_API_KEY`.

### Use it

```bash
# Auto-build the video prompt from today's rotated theme + product config
python generate_and_post.py --video --dry-run

# Post it for real
python generate_and_post.py --video

# Override the prompt yourself
python generate_and_post.py --video-prompt "A golden retriever puppy getting gently wiped down after a muddy walk" --dry-run
```

Generated clips are saved under `data/videos/` (gitignored) before being
uploaded. `--image` and `--video`/`--video-prompt` are mutually exclusive --
a post attaches at most one photo or video.

**Note on the API endpoint:** Skywork publishes an official agent skill for
image generation (`POST /api/sse/image/create` on their
`api-tools.skywork.ai/theme-gateway` backend -- see
[SkyworkAI/Skywork-Skills](https://github.com/SkyworkAI/Skywork-Skills)), but
no equivalent skill/documentation for video generation. `src/video_generator.py`
calls the same gateway's video endpoint by analogy (`/api/sse/video/create`)
using the documented image endpoint's auth and request/response shape. If
Skywork's actual video endpoint differs, you'll see an HTTP error (e.g. 404)
naming the URL that was called -- update `SKYWORK_VIDEO_ENDPOINT` in
`src/video_generator.py` to match Skywork's current path.

## Project layout

```
config.py                  Product/brand details (edit this)
generate_and_post.py       Main entrypoint
src/themes.py              Rotating content angles
src/content_generator.py   OpenRouter prompt + caption/video-prompt generation
src/facebook_poster.py     Facebook Graph API posting
src/video_generator.py     Skywork video generation
src/history.py             Tracks rotation state + recent captions
data/history.json          Run history (auto-updated)
data/videos/                Generated video clips (gitignored)
.github/workflows/         Optional daily GitHub Actions schedule
```
