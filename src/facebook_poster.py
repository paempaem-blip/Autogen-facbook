"""
Posts content to a Facebook Page via the Graph API.
"""

import os

import requests


class FacebookPostError(RuntimeError):
    pass


class FacebookPoster:
    def __init__(self, page_id=None, access_token=None, graph_api_version="v21.0"):
        self.page_id = page_id or os.environ.get("FB_PAGE_ID")
        self.access_token = access_token or os.environ.get("FB_PAGE_ACCESS_TOKEN")
        self.graph_api_version = graph_api_version

        if not self.page_id or not self.access_token:
            raise FacebookPostError(
                "FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN must be set (in .env or "
                "the environment) to post to Facebook."
            )

    def _base_url(self, path):
        return f"https://graph.facebook.com/{self.graph_api_version}/{path}"

    def post_text(self, message):
        """Publish a text-only post to the Page feed."""
        url = self._base_url(f"{self.page_id}/feed")
        resp = requests.post(
            url,
            data={"message": message, "access_token": self.access_token},
            timeout=30,
        )
        return self._handle_response(resp)

    def post_photo(self, message, image_path):
        """Publish a post with a local image attached."""
        url = self._base_url(f"{self.page_id}/photos")
        with open(image_path, "rb") as f:
            resp = requests.post(
                url,
                data={"caption": message, "access_token": self.access_token},
                files={"source": f},
                timeout=60,
            )
        return self._handle_response(resp)

    def post_reel(self, message, video_path):
        """
        Publish a local video file as a Facebook Reel using the 3-phase
        Reels Publishing API (start -> resumable upload -> finish/publish):
        https://developers.facebook.com/docs/video-api/guides/reels-publishing/
        """
        video_id, upload_url = self._reel_start()
        self._reel_upload(upload_url, video_id, video_path)
        return self._reel_finish(video_id, message)

    def _reel_start(self):
        url = self._base_url(f"{self.page_id}/video_reels")
        resp = requests.post(
            url,
            data={"upload_phase": "start", "access_token": self.access_token},
            timeout=30,
        )
        data = self._handle_response(resp)
        video_id = data.get("video_id")
        if not video_id:
            raise FacebookPostError(f"No video_id in Reels start response: {data}")
        upload_url = data.get("upload_url") or (
            f"https://rupload.facebook.com/video-upload/{self.graph_api_version}/{video_id}"
        )
        return video_id, upload_url

    def _reel_upload(self, upload_url, video_id, video_path):
        file_size = os.path.getsize(video_path)
        with open(video_path, "rb") as f:
            resp = requests.post(
                upload_url,
                data=f,
                headers={
                    "Authorization": f"OAuth {self.access_token}",
                    "offset": "0",
                    "file_size": str(file_size),
                    "Content-Type": "application/octet-stream",
                },
                timeout=300,
            )
        data = self._handle_response(resp)
        if not data.get("success", True):
            raise FacebookPostError(f"Reel upload for video_id {video_id} failed: {data}")
        return data

    def _reel_finish(self, video_id, message):
        url = self._base_url(f"{self.page_id}/video_reels")
        resp = requests.post(
            url,
            data={
                "upload_phase": "finish",
                "video_id": video_id,
                "description": message,
                "video_state": "PUBLISHED",
                "access_token": self.access_token,
            },
            timeout=60,
        )
        return self._handle_response(resp)

    @staticmethod
    def _handle_response(resp):
        try:
            data = resp.json()
        except ValueError:
            resp.raise_for_status()
            raise FacebookPostError(f"Unexpected non-JSON response: {resp.text}")

        if resp.status_code >= 400 or "error" in data:
            raise FacebookPostError(f"Facebook API error: {data}")

        return data
