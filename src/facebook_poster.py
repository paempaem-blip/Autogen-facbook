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

    def post_video(self, message, video_path):
        """Publish a post with a local video attached."""
        url = self._base_url(f"{self.page_id}/videos")
        with open(video_path, "rb") as f:
            resp = requests.post(
                url,
                data={"description": message, "access_token": self.access_token},
                files={"source": f},
                timeout=300,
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
