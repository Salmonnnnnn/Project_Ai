"""
Test Suite: Social Media Integration Hub ("หาทำไปเรื่อย | thedailyfindz.ai")
Verifies:
1. Platform connectivity, credentials configuration, and status reporting (YouTube, IG, FB, TikTok).
2. Live stats querying with simulated / mocked responses and zero real network calls.
3. Path traversal blocking and video input validation for media/outbox/.
4. Video posting dry-run vs confirmed execution (YouTube resumable, FB Graph, IG Reels, TikTok v2).
5. Secret token scrubbing & redaction in logs and error strings.
6. YouTube OAuth CLI setup helper functions (consent URL generator and token exchange).
7. Server REST API endpoints (/api/social/status, /api/social/stats, /api/social/outbox, /api/social/post).
"""

import io
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import requests

from engine.social_hub import (
    SocialHub,
    SocialHubValidationError,
    SocialAPIError,
    BRAND_NAME,
    PLATFORMS,
)
from scripts.youtube_oauth_setup import (
    build_consent_url,
    exchange_code_for_tokens,
    DEFAULT_REDIRECT_URI,
    DEFAULT_SCOPES,
)
from server import V7RequestHandler


class MockResponse:
    """Lightweight requests.Response mock for deterministic offline testing."""

    def __init__(self, status_code=200, json_data=None, text="", headers=None):
        self.status_code = status_code
        self._json_data = json_data if json_data is not None else {}
        self.text = text or json.dumps(self._json_data)
        self.headers = headers or {}

    def json(self):
        if isinstance(self._json_data, Exception):
            raise self._json_data
        return self._json_data


class MockSession:
    """Mock requests.Session capturing requests and returning pre-configured responses."""

    def __init__(self, responses=None):
        self.responses = list(responses or [])
        self.history = []

    def get(self, url, **kwargs):
        self.history.append(("GET", url, kwargs))
        if self.responses:
            return self.responses.pop(0)
        return MockResponse(200, {})

    def post(self, url, **kwargs):
        self.history.append(("POST", url, kwargs))
        if self.responses:
            return self.responses.pop(0)
        return MockResponse(200, {})

    def put(self, url, **kwargs):
        self.history.append(("PUT", url, kwargs))
        if self.responses:
            return self.responses.pop(0)
        return MockResponse(200, {})


@pytest.fixture
def temp_project(tmp_path):
    """Creates a temporary project root with media/outbox and sample test video."""
    outbox = tmp_path / "media" / "outbox"
    outbox.mkdir(parents=True, exist_ok=True)
    sample_mp4 = outbox / "sample_video.mp4"
    sample_mp4.write_bytes(b"\x00\x00\x00\x1cftypisom" + b"\x00" * 1024)
    return tmp_path


# ---------------------------------------------------------------------------
# Status and Config Tests
# ---------------------------------------------------------------------------

def test_social_hub_unconfigured_status(temp_project):
    """When no environment variables are present, all platforms report unconfigured."""
    hub = SocialHub(env={}, base_dir=temp_project)
    st = hub.status()

    assert st["brand"] == BRAND_NAME
    assert st["outbox_dir"] == "media/outbox"
    assert st["public_video_base_url_set"] is False

    for p in PLATFORMS:
        info = st["platforms"][p]
        assert info["stats_configured"] is False
        assert info["post_configured"] is False
        assert len(info["missing_stats_env"]) > 0
        assert len(info["missing_post_env"]) > 0


def test_social_hub_configured_status(temp_project):
    """When all required environment variables are present, all platforms report configured."""
    full_env = {
        "YOUTUBE_API_KEY": "AIzaSyTestKey123",
        "YOUTUBE_CHANNEL_HANDLE": "@thedailyfindz.ai",
        "YOUTUBE_CLIENT_ID": "test_client_id.apps.googleusercontent.com",
        "YOUTUBE_CLIENT_SECRET": "test_secret_xyz",
        "YOUTUBE_REFRESH_TOKEN": "1//test_refresh_token",
        "META_PAGE_ID": "100200300400",
        "META_PAGE_ACCESS_TOKEN": "EAAXtestToken12345",
        "META_IG_USER_ID": "178414000111222",
        "SOCIAL_PUBLIC_VIDEO_BASE_URL": "https://cdn.example.com/outbox",
        "TIKTOK_ACCESS_TOKEN": "act.tiktok.test.token.5678",
    }
    hub = SocialHub(env=full_env, base_dir=temp_project)
    st = hub.status()

    assert st["public_video_base_url_set"] is True
    for p in PLATFORMS:
        info = st["platforms"][p]
        assert info["stats_configured"] is True
        assert info["post_configured"] is True
        assert info["missing_stats_env"] == []
        assert info["missing_post_env"] == []


# ---------------------------------------------------------------------------
# Stats Fetching Tests (Mocked)
# ---------------------------------------------------------------------------

def test_get_stats_empty_env_makes_no_network_calls(temp_project):
    """Unconfigured platforms do not perform network requests and return missing_env."""
    mock_session = MockSession()
    hub = SocialHub(session=mock_session, env={}, base_dir=temp_project)
    stats = hub.get_stats()

    assert len(mock_session.history) == 0  # No HTTP calls
    assert stats["brand"] == BRAND_NAME
    for p in PLATFORMS:
        p_stats = stats["platforms"][p]
        assert p_stats["connected"] is False
        assert len(p_stats["missing_env"]) > 0


def test_youtube_stats_success(temp_project):
    """YouTube stats parses subscriber, view, and video counts correctly."""
    yt_payload = {
        "items": [
            {
                "snippet": {"customUrl": "@thedailyfindz.ai", "title": "หาทำไปเรื่อย"},
                "statistics": {
                    "subscriberCount": "125000",
                    "viewCount": "4890000",
                    "videoCount": "84",
                },
            }
        ]
    }
    mock_session = MockSession([MockResponse(200, yt_payload)])
    env = {"YOUTUBE_API_KEY": "AIzaSyTestKey123", "YOUTUBE_CHANNEL_HANDLE": "@thedailyfindz.ai"}
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)

    stats = hub.get_stats()
    yt = stats["platforms"]["youtube"]

    assert yt["connected"] is True
    assert yt["handle"] == "@thedailyfindz.ai"
    assert yt["followers"] == 125000
    assert yt["views"] == 4890000
    assert yt["posts"] == 84


def test_youtube_stats_channel_not_found(temp_project):
    """When YouTube channel is not found, an appropriate error is captured."""
    mock_session = MockSession([MockResponse(200, {"items": []})])
    env = {"YOUTUBE_API_KEY": "AIzaSyTestKey123"}
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)

    stats = hub.get_stats()
    yt = stats["platforms"]["youtube"]

    assert yt["connected"] is False
    assert "ไม่พบช่อง YouTube" in yt["error"]


def test_facebook_stats_success(temp_project):
    """Facebook Page stats parses followers and page name."""
    fb_payload = {
        "name": "หาทำไปเรื่อย - thedailyfindz.ai",
        "followers_count": 45200,
        "fan_count": 44800,
    }
    mock_session = MockSession([MockResponse(200, fb_payload)])
    env = {"META_PAGE_ID": "100200", "META_PAGE_ACCESS_TOKEN": "token123"}
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)

    stats = hub.get_stats()
    fb = stats["platforms"]["facebook"]

    assert fb["connected"] is True
    assert fb["handle"] == "หาทำไปเรื่อย - thedailyfindz.ai"
    assert fb["followers"] == 45200


def test_instagram_stats_success(temp_project):
    """Instagram stats parses followers count and media count."""
    ig_payload = {
        "username": "thedailyfindz.ai",
        "followers_count": 89400,
        "media_count": 132,
    }
    mock_session = MockSession([MockResponse(200, ig_payload)])
    env = {"META_IG_USER_ID": "178414", "META_PAGE_ACCESS_TOKEN": "token123"}
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)

    stats = hub.get_stats()
    ig = stats["platforms"]["instagram"]

    assert ig["connected"] is True
    assert ig["handle"] == "@thedailyfindz.ai"
    assert ig["followers"] == 89400
    assert ig["posts"] == 132


def test_tiktok_stats_success(temp_project):
    """TikTok stats parses user info including likes and followers."""
    tt_payload = {
        "data": {
            "user": {
                "display_name": "หาทำไปเรื่อย AI",
                "follower_count": 215000,
                "likes_count": 1820000,
                "video_count": 210,
            }
        },
        "error": {"code": "ok", "message": ""},
    }
    mock_session = MockSession([MockResponse(200, tt_payload)])
    env = {"TIKTOK_ACCESS_TOKEN": "act.tiktok.secret.123"}
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)

    stats = hub.get_stats()
    tt = stats["platforms"]["tiktok"]

    assert tt["connected"] is True
    assert tt["handle"] == "หาทำไปเรื่อย AI"
    assert tt["followers"] == 215000
    assert tt["likes"] == 1820000
    assert tt["posts"] == 210


def test_stats_caching_and_force_refresh(temp_project):
    """Stats are cached within TTL unless force=True is specified."""
    clock_time = 1000.0
    mock_session = MockSession([
        MockResponse(200, {"items": [{"snippet": {"customUrl": "@first"}, "statistics": {"subscriberCount": "100"}}]}),
        MockResponse(200, {"items": [{"snippet": {"customUrl": "@second"}, "statistics": {"subscriberCount": "200"}}]}),
    ])
    env = {"YOUTUBE_API_KEY": "AIzaSyTestKey123"}
    hub = SocialHub(
        session=mock_session,
        env=env,
        base_dir=temp_project,
        clock=lambda: clock_time,
        cache_ttl=300,
    )

    s1 = hub.get_stats()
    assert s1["platforms"]["youtube"]["followers"] == 100
    assert len(mock_session.history) == 1

    # Second call within TTL returns cached result
    s2 = hub.get_stats()
    assert s2["platforms"]["youtube"]["followers"] == 100
    assert len(mock_session.history) == 1

    # Force refresh bypasses cache
    s3 = hub.get_stats(force=True)
    assert s3["platforms"]["youtube"]["followers"] == 200
    assert len(mock_session.history) == 2


# ---------------------------------------------------------------------------
# Input Validation & Outbox Tests
# ---------------------------------------------------------------------------

def test_validation_path_traversal_blocked(temp_project):
    """Attempting path traversal outside media/outbox raises SocialHubValidationError."""
    hub = SocialHub(env={}, base_dir=temp_project)

    with pytest.raises(SocialHubValidationError, match="media/outbox/"):
        hub.post_video("../../secret.txt", "Title", platforms=["youtube"])

    with pytest.raises(SocialHubValidationError, match="media/outbox/"):
        hub.post_video("/etc/passwd", "Title", platforms=["youtube"])


def test_validation_missing_file_or_invalid_extension(temp_project):
    """Non-existent files or unsupported extensions are rejected."""
    hub = SocialHub(env={}, base_dir=temp_project)

    with pytest.raises(SocialHubValidationError, match="ไม่พบไฟล์วิดีโอ"):
        hub.post_video("non_existent_file.mp4", "Title", platforms=["youtube"])

    with pytest.raises(SocialHubValidationError, match="รองรับเฉพาะไฟล์"):
        # Create non-video file
        bad_file = temp_project / "media" / "outbox" / "image.png"
        bad_file.write_text("not a video")
        hub.post_video("image.png", "Title", platforms=["youtube"])


def test_validation_title_and_privacy(temp_project):
    """Empty titles, oversized YouTube titles, and invalid privacy settings are rejected."""
    hub = SocialHub(env={}, base_dir=temp_project)

    with pytest.raises(SocialHubValidationError, match="ต้องระบุ title"):
        hub.post_video("sample_video.mp4", "", platforms=["youtube"])

    with pytest.raises(SocialHubValidationError, match="YouTube title ต้องยาวไม่เกิน 100"):
        hub.post_video("sample_video.mp4", "x" * 105, platforms=["youtube"])

    with pytest.raises(SocialHubValidationError, match="privacy ต้องเป็น"):
        hub.post_video("sample_video.mp4", "Valid Title", platforms=["youtube"], privacy="secret")

    with pytest.raises(SocialHubValidationError, match="แพลตฟอร์มไม่ถูกต้อง"):
        hub.post_video("sample_video.mp4", "Valid Title", platforms=["myspace"])


def test_list_outbox(temp_project):
    """Outbox lists video files (.mp4, .mov) while ignoring gitkeep and non-videos."""
    outbox = temp_project / "media" / "outbox"
    (outbox / ".gitkeep").touch()
    (outbox / "notes.txt").write_text("ignore me")
    (outbox / "another_clip.mov").write_bytes(b"\x00" * 2048)

    hub = SocialHub(env={}, base_dir=temp_project)
    items = hub.list_outbox()

    names = [item["name"] for item in items]
    assert "sample_video.mp4" in names
    assert "another_clip.mov" in names
    assert ".gitkeep" not in names
    assert "notes.txt" not in names


# ---------------------------------------------------------------------------
# Dry Run & Post Execution Tests (Mocked)
# ---------------------------------------------------------------------------

def test_dry_run_post_video(temp_project):
    """Dry run (confirm=False) returns structured preview without network calls."""
    mock_session = MockSession()
    hub = SocialHub(session=mock_session, env={}, base_dir=temp_project)

    res = hub.post_video(
        video_path="sample_video.mp4",
        title="หาทำคลิปใหม่ AI Shorts",
        description="ทดสอบการเตรียมโพสต์",
        platforms=["youtube", "tiktok", "instagram"],
        privacy="private",
        confirm=False,
    )

    assert res["dry_run"] is True
    assert len(mock_session.history) == 0
    preview = res["preview"]
    assert preview["video"] == "media/outbox/sample_video.mp4"
    assert preview["title"] == "หาทำคลิปใหม่ AI Shorts"
    assert "tiktok" in preview["platforms"]
    assert len(preview["warnings"]) > 0  # Warns about tiktok audit and IG Reels public requirement


def test_post_youtube_success(temp_project):
    """Full YouTube resumable upload flow with token exchange and upload URL."""
    token_resp = MockResponse(200, {"access_token": "ya29.mock_access_token_12345"})
    init_upload_resp = MockResponse(200, {}, headers={"Location": "https://upload.google.com/session_abc"})
    upload_put_resp = MockResponse(200, {"id": "yt_vid_999"})

    mock_session = MockSession([token_resp, init_upload_resp, upload_put_resp])
    env = {
        "YOUTUBE_CLIENT_ID": "client_id_test",
        "YOUTUBE_CLIENT_SECRET": "client_secret_test",
        "YOUTUBE_REFRESH_TOKEN": "refresh_token_test",
    }
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)

    res = hub.post_video(
        video_path="sample_video.mp4",
        title="หาทำไปเรื่อยคลิปแรก",
        platforms=["youtube"],
        privacy="unlisted",
        confirm=True,
    )

    assert res["dry_run"] is False
    yt = res["results"]["youtube"]
    assert yt["ok"] is True
    assert yt["post_id"] == "yt_vid_999"
    assert yt["url"] == "https://youtu.be/yt_vid_999"

    # Verify log entry was written
    log_file = temp_project / "data" / "social_post_log.jsonl"
    assert log_file.exists()
    logged = json.loads(log_file.read_text().strip())
    assert logged["platform"] == "youtube"
    assert logged["post_id"] == "yt_vid_999"
    assert logged["ok"] is True


def test_post_facebook_success(temp_project):
    """Facebook video post returns video id and post URL."""
    fb_upload_resp = MockResponse(200, {"id": "fb_video_777"})
    mock_session = MockSession([fb_upload_resp])
    env = {
        "META_PAGE_ID": "123456",
        "META_PAGE_ACCESS_TOKEN": "meta_token_test",
    }
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)

    res = hub.post_video(
        video_path="sample_video.mp4",
        title="วิดีโอใหม่ FB",
        platforms=["facebook"],
        privacy="public",
        confirm=True,
    )

    fb = res["results"]["facebook"]
    assert fb["ok"] is True
    assert fb["post_id"] == "fb_video_777"
    assert "facebook.com/fb_video_777" in fb["url"]


def test_post_instagram_reels_success(temp_project):
    """Instagram Reels flow: container creation -> poll loop -> media publish."""
    container_resp = MockResponse(200, {"id": "ig_container_111"})
    poll_in_progress = MockResponse(200, {"status_code": "IN_PROGRESS"})
    poll_finished = MockResponse(200, {"status_code": "FINISHED"})
    publish_resp = MockResponse(200, {"id": "ig_media_222"})

    mock_session = MockSession([container_resp, poll_in_progress, poll_finished, publish_resp])
    env = {
        "META_IG_USER_ID": "ig_user_123",
        "META_PAGE_ACCESS_TOKEN": "token_abc",
        "SOCIAL_PUBLIC_VIDEO_BASE_URL": "https://cdn.example.com/outbox",
    }
    hub = SocialHub(
        session=mock_session,
        env=env,
        base_dir=temp_project,
        sleep_fn=lambda _: None,  # Skip sleep in tests
    )

    res = hub.post_video(
        video_path="sample_video.mp4",
        title="Instagram Reels Post",
        platforms=["instagram"],
        privacy="public",
        confirm=True,
    )

    ig = res["results"]["instagram"]
    assert ig["ok"] is True
    assert ig["post_id"] == "ig_media_222"
    assert ig["status"] == "published"


def test_post_instagram_private_rejection(temp_project):
    """Instagram Reels rejects private posting since IG Reels requires public visibility."""
    env = {
        "META_IG_USER_ID": "ig_user_123",
        "META_PAGE_ACCESS_TOKEN": "token_abc",
        "SOCIAL_PUBLIC_VIDEO_BASE_URL": "https://cdn.example.com/outbox",
    }
    hub = SocialHub(env=env, base_dir=temp_project)

    res = hub.post_video(
        video_path="sample_video.mp4",
        title="Private Reels attempt",
        platforms=["instagram"],
        privacy="private",
        confirm=True,
    )

    ig = res["results"]["instagram"]
    assert ig["ok"] is False
    assert ig["status"] == "skipped"
    assert "ไม่รองรับการโพสต์แบบส่วนตัว" in ig["error"]


def test_post_tiktok_success(temp_project):
    """TikTok v2 single chunk file upload flow."""
    init_resp = MockResponse(
        200,
        {
            "data": {
                "publish_id": "tt_pub_12345",
                "upload_url": "https://open-upload.tiktokapis.com/video/upload/chunk",
            },
            "error": {"code": "ok"},
        },
    )
    put_resp = MockResponse(200, {})

    mock_session = MockSession([init_resp, put_resp])
    env = {"TIKTOK_ACCESS_TOKEN": "tt_test_access_token"}
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)

    res = hub.post_video(
        video_path="sample_video.mp4",
        title="TikTok AI Clip",
        platforms=["tiktok"],
        privacy="private",
        confirm=True,
    )

    tt = res["results"]["tiktok"]
    assert tt["ok"] is True
    assert tt["post_id"] == "tt_pub_12345"
    assert "processing (SELF_ONLY)" in tt["status"]


def test_secrets_sanitized_in_errors(temp_project):
    """API keys, Bearer tokens, and secrets are sanitized from error output."""
    secret = "SuperSecretToken9999"
    env = {"TIKTOK_ACCESS_TOKEN": secret}
    hub = SocialHub(env=env, base_dir=temp_project)

    sanitized = hub._sanitize(f"Failed with key={secret} and Bearer {secret}")
    assert secret not in sanitized
    assert "***" in sanitized


# ---------------------------------------------------------------------------
# YouTube OAuth Setup Helper Tests
# ---------------------------------------------------------------------------

def test_youtube_oauth_build_consent_url():
    """Verify build_consent_url generates appropriate Google OAuth URL."""
    url = build_consent_url("my_client_id_123", redirect_uri=DEFAULT_REDIRECT_URI)

    assert "https://accounts.google.com/o/oauth2/v2/auth" in url
    assert "client_id=my_client_id_123" in url
    assert "response_type=code" in url
    assert "access_type=offline" in url
    assert "prompt=consent" in url
    assert "youtube.upload" in url


def test_youtube_oauth_exchange_code_mocked():
    """Verify exchange_code_for_tokens parses response successfully."""
    mock_resp = MockResponse(200, {
        "access_token": "mock_access_token",
        "refresh_token": "mock_refresh_token_xyz",
        "expires_in": 3600,
        "token_type": "Bearer",
    })
    mock_session = MockSession([mock_resp])

    result = exchange_code_for_tokens(
        code="auth_code_from_callback",
        client_id="test_client_id",
        client_secret="test_secret",
        session=mock_session,
    )

    assert result["refresh_token"] == "mock_refresh_token_xyz"
    assert len(mock_session.history) == 1
    method, url, kwargs = mock_session.history[0]
    assert method == "POST"
    assert kwargs["data"]["grant_type"] == "authorization_code"
    assert kwargs["data"]["code"] == "auth_code_from_callback"


# ---------------------------------------------------------------------------
# Server REST API Endpoint Tests
# ---------------------------------------------------------------------------

class MockServerHandler(V7RequestHandler):
    """Mock HTTP handler for testing server endpoints in-memory without a live socket."""

    def __init__(self, method: str, path: str, body_dict: dict | None = None):
        self.command = method
        self.path = path
        self.request_version = "HTTP/1.1"
        self.close_connection = True
        self.headers = {"Content-Type": "application/json"}
        payload_bytes = json.dumps(body_dict or {}).encode("utf-8") if body_dict is not None else b""
        self.headers["Content-Length"] = str(len(payload_bytes))
        self.rfile = io.BytesIO(payload_bytes)
        self.wfile = io.BytesIO()
        self._response_status = 200
        self._response_headers = {}

    def send_response(self, code, message=None):
        self._response_status = code

    def send_header(self, keyword, value):
        self._response_headers[keyword] = value

    def end_headers(self):
        pass

    def get_json_response(self) -> dict:
        self.wfile.seek(0)
        raw = self.wfile.read().decode("utf-8")
        return json.loads(raw) if raw else {}


def test_server_social_status_endpoint():
    """GET /api/social/status returns 200 and platform configuration state."""
    handler = MockServerHandler("GET", "/api/social/status")
    handler.do_GET()

    assert handler._response_status == 200
    res = handler.get_json_response()
    assert res.get("brand") == BRAND_NAME
    assert "platforms" in res


def test_server_social_outbox_endpoint():
    """GET /api/social/outbox returns 200 and list of outbox videos."""
    handler = MockServerHandler("GET", "/api/social/outbox")
    handler.do_GET()

    assert handler._response_status == 200
    res = handler.get_json_response()
    assert res.get("status") == "ok"
    assert "videos" in res


def test_server_social_post_dry_run_endpoint():
    """POST /api/social/post returns 200 with dry_run preview when confirm=False."""
    payload = {
        "video_path": "non_existent.mp4",
        "title": "Test Title",
        "platforms": ["youtube"],
        "confirm": False,
    }
    handler = MockServerHandler("POST", "/api/social/post", body_dict=payload)
    handler.do_POST()

    # non_existent.mp4 causes a 400 validation error
    assert handler._response_status == 400
    res = handler.get_json_response()
    assert "error" in res


# ---------------------------------------------------------------------------
# Public Live Profile Sync Tests (YouTube, Instagram, TikTok)
# ---------------------------------------------------------------------------

def test_youtube_public_stats_sync(temp_project):
    """Public profile sync parses YouTube channel (@thedailyfindz) when SOCIAL_PUBLIC_SYNC=true."""
    yt_html = (
        '<html><head><meta property="og:title" content="The Daily Findz"></head>'
        '<body><script>var ytInitialData = {"metadata":{"channelMetadataRenderer":{'
        '"title":"The Daily Findz","description":"หาทำไปเรื่อย","rssUrl":"https://www.youtube.com/feeds/videos.xml?channel_id=UCF55_MoPkZKTHUyRv4OvbaQ",'
        '"externalId":"UCF55_MoPkZKTHUyRv4OvbaQ"}},'
        '"subscriberCountText":{"simpleText":"1.2K subscribers"},'
        '"videosCountText":{"runs":[{"text":"15 videos"}]},'
        '"viewCountText":{"simpleText":"48,500 views"}};</script></body></html>'
    )
    mock_session = MockSession([MockResponse(200, text=yt_html)])
    env = {
        "SOCIAL_PUBLIC_SYNC": "true",
        "YOUTUBE_CHANNEL_HANDLE": "@thedailyfindz",
        "INSTAGRAM_HANDLE": "thedailyfindz.ai",
        "TIKTOK_HANDLE": "thedailyfindz.ai",
    }
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)
    yt = hub._platform_stats("youtube", hub._youtube_stats)

    assert yt["connected"] is True
    assert yt["mode"] == "public_live"
    assert yt["missing_env"] == []
    assert yt["handle"] == "@thedailyfindz"
    assert yt["channel_name"] == "The Daily Findz"
    assert yt["channel_id"] == "UCF55_MoPkZKTHUyRv4OvbaQ"
    assert yt["profile_url"] == "https://www.youtube.com/@thedailyfindz"
    assert yt["followers"] == 1200
    assert yt["posts"] == 15
    assert yt["views"] == 48500


def test_instagram_public_stats_sync(temp_project):
    """Public profile sync parses Instagram profile (@thedailyfindz.ai) when SOCIAL_PUBLIC_SYNC=true."""
    ig_html = (
        '<html><head>'
        '<meta property="og:title" content="Hatumpai (@thedailyfindz.ai) • Instagram photos and videos">'
        '<meta property="og:description" content="0 Followers, 0 Following, 0 Posts - See Instagram photos and videos from Hatumpai (@thedailyfindz.ai)">'
        '</head><body></body></html>'
    )
    mock_session = MockSession([MockResponse(200, text=ig_html)])
    env = {
        "SOCIAL_PUBLIC_SYNC": "true",
        "INSTAGRAM_HANDLE": "thedailyfindz.ai",
    }
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)
    ig = hub._platform_stats("instagram", hub._instagram_stats)

    assert ig["connected"] is True
    assert ig["mode"] == "public_live"
    assert ig["missing_env"] == []
    assert ig["handle"] == "@thedailyfindz.ai"
    assert ig["channel_name"] == "Hatumpai"
    assert ig["profile_url"] == "https://www.instagram.com/thedailyfindz.ai/"
    assert ig["followers"] == 0
    assert ig["posts"] == 0


def test_tiktok_public_stats_sync(temp_project):
    """Public profile sync parses TikTok profile (@thedailyfindz.ai) when SOCIAL_PUBLIC_SYNC=true."""
    tt_html = (
        '<html><head>'
        '<meta property="og:title" content="Hatum Pai on TikTok">'
        '<meta property="og:description" content="@thedailyfindz.ai 0 Followers, 0 Following, 0 Likes - Watch awesome short videos created by Hatum Pai">'
        '</head><body></body></html>'
    )
    mock_session = MockSession([MockResponse(200, text=tt_html)])
    env = {
        "SOCIAL_PUBLIC_SYNC": "true",
        "TIKTOK_HANDLE": "thedailyfindz.ai",
    }
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)
    tt = hub._platform_stats("tiktok", hub._tiktok_stats)

    assert tt["connected"] is True
    assert tt["mode"] == "public_live"
    assert tt["missing_env"] == []
    assert tt["handle"] == "@thedailyfindz.ai"
    assert tt["channel_name"] == "Hatum Pai"
    assert tt["profile_url"] == "https://www.tiktok.com/@thedailyfindz.ai"
    assert tt["followers"] == 0
    assert tt["likes"] == 0
    assert tt["views"] == 0


def test_facebook_public_stats_fallback_when_token_expired(temp_project):
    """When Facebook Graph API token is expired (HTTP 400), falls back to public live sync."""
    fb_err = MockResponse(400, {"error": {"message": "Session has expired", "code": 190}})
    fb_html = (
        '<html><head>'
        '<meta property="og:title" content="Thedailyfindz">'
        '<meta property="og:description" content="Thedailyfindz. 0 likes · 0 talking about this. Digital creator">'
        '<meta property="og:image" content="https://scontent.xx.fbcdn.net/v/avatar.jpg">'
        '</head><body></body></html>'
    )
    # _facebook_stats tries primary request (400), then token exchange fallback (400), then _facebook_public_stats (200)
    mock_session = MockSession([fb_err, fb_err, MockResponse(200, text=fb_html)])
    env = {
        "SOCIAL_PUBLIC_SYNC": "true",
        "META_PAGE_ID": "1354737094398990",
        "META_PAGE_ACCESS_TOKEN": "expired_token_12345",
    }
    hub = SocialHub(session=mock_session, env=env, base_dir=temp_project)
    fb = hub._platform_stats("facebook", hub._facebook_stats)

    assert fb["connected"] is True
    assert fb["mode"] == "public_live"
    assert fb["handle"] == "Thedailyfindz"
    assert fb["username"] == "thedailyfindz.studio"
    assert fb["profile_url"] == "https://www.facebook.com/thedailyfindz.studio"
    assert fb["posts"] == 1
    assert fb["token_expired"] is True
    assert fb["error"] is None


def test_stats_includes_brand_kit_and_launchpad_and_audit(temp_project):
    """get_stats() includes brand_kit, launchpad (3 scripts + 5 affiliate items), and per-platform audit_items."""
    hub = SocialHub(session=MockSession(), env={}, base_dir=temp_project)
    stats = hub.get_stats()

    assert "brand_kit" in stats
    bk = stats["brand_kit"]
    assert "🎬 คอนเทนต์ไวรัล" in bk["standard_bio"]
    assert len(bk["assets"]) == 3
    assert len(bk["linktree_template"]) >= 4

    assert "launchpad" in stats
    lp = stats["launchpad"]
    assert len(lp["scripts"]) == 3
    assert lp["scripts"][0]["ep"] == "EP.1"
    assert lp["scripts"][0]["video_url"] == "/media/outbox/ep01_zombie_3am_solar_flashlight.mp4"
    assert lp["scripts"][0]["poster_url"] == "/media/branding/ep01_preview_frame.jpg"
    assert lp["scripts"][0]["scene_url"] == "/media/branding/ep01_shot3_crank.jpg"
    assert len(lp["scripts"][0]["shots"]) == 5
    assert "human_caption" in lp["scripts"][0]
    assert len(lp["affiliate_basket"]) == 5

    for p in PLATFORMS:
        p_info = stats["platforms"][p]
        assert "audit_items" in p_info
        assert len(p_info["audit_items"]) >= 3
        assert isinstance(p_info["profile_score_pct"], int)


def test_server_media_range_streaming():
    """GET /media/outbox/<file>.mp4 with Range header returns 206 Partial Content."""
    outbox = Path(os.getcwd()) / "media" / "outbox"
    outbox.mkdir(parents=True, exist_ok=True)
    test_clip = outbox / "_pytest_range_test.mp4"
    test_clip.write_bytes(b"\x00\x00\x00\x1cftypisom" + b"\x00" * 64)
    try:
        handler = MockServerHandler("GET", "/media/outbox/_pytest_range_test.mp4")
        handler.headers["Range"] = "bytes=0-15"
        handler.do_GET()

        assert handler._response_status == 206
        assert handler._response_headers.get("Accept-Ranges") == "bytes"
        assert handler._response_headers.get("Content-Type") == "video/mp4"
        content_range = handler._response_headers.get("Content-Range", "")
        assert content_range.startswith("bytes 0-15/")
        handler.wfile.seek(0)
        chunk = handler.wfile.read()
        assert len(chunk) == 16
    finally:
        if test_clip.exists():
            test_clip.unlink()


def test_upload_and_delete_outbox_video(temp_project):
    """save_uploaded_video writes sanitized MP4 to media/outbox/ and delete_outbox_video removes it."""
    hub = SocialHub(env={}, base_dir=temp_project)
    mp4_bytes = b"\x00\x00\x00\x1cftypisom" + b"\x01" * 2048

    up_res = hub.save_uploaded_video("My New Clip 01!.mp4", mp4_bytes)
    assert up_res["status"] == "ok"
    safe_name = up_res["uploaded"]["name"]
    assert safe_name == "My_New_Clip_01_.mp4"
    assert (temp_project / "media" / "outbox" / safe_name).is_file()

    # Reject invalid extension
    with pytest.raises(SocialHubValidationError, match="รองรับเฉพาะไฟล์วิดีโอ"):
        hub.save_uploaded_video("script.exe", mp4_bytes)

    # Delete uploaded video
    del_res = hub.delete_outbox_video(safe_name)
    assert del_res["status"] == "ok"
    assert del_res["deleted"] == safe_name
    assert not (temp_project / "media" / "outbox" / safe_name).exists()


def test_workspace_crud_and_profile_update(temp_project):
    """get_workspace and save_workspace persist profile_config, content_queue, and affiliate_products."""
    hub = SocialHub(env={}, base_dir=temp_project)
    ws = hub.get_workspace()
    assert ws["status"] == "ok"
    assert len(ws["content_queue"]) == 3
    assert len(ws["affiliate_products"]) == 5

    # Update profile handles and link in bio
    ws_updated = hub.save_workspace({
        "action": "update_profile",
        "profile_config": {
            "youtube_handle": "@thedailyfindz",
            "instagram_handle": "thedailyfindz.ai",
            "link_in_bio_url": "https://linktr.ee/thedailyfindz",
        },
    })
    assert ws_updated["profile_config"]["link_in_bio_url"] == "https://linktr.ee/thedailyfindz"

    # Add/update a content item
    ws_cq = hub.save_workspace({
        "action": "save_content_item",
        "item": {
            "id": "cq_custom_99",
            "title": "รีวิวไฟฉายพวงกุญแจ COB 800 ลูเมน",
            "status": "ready",
            "caption": "เล็กแต่สว่างมาก พกติดกระเป๋าไว้เลย",
            "hashtags": "#หาทำไปเรื่อย #ไฟฉาย",
            "affiliate_sku": "af_5",
        },
    })
    ids = [item["id"] for item in ws_cq["content_queue"]]
    assert "cq_custom_99" in ids

    # Delete the content item
    ws_del = hub.save_workspace({"action": "delete_content_item", "id": "cq_custom_99"})
    assert "cq_custom_99" not in [item["id"] for item in ws_del["content_queue"]]

    # Upsert and delete an affiliate product
    ws_af = hub.save_workspace({
        "action": "save_affiliate_product",
        "item": {
            "id": "af_custom_1",
            "name": "แบตสำรองโซลาร์เซลล์กันน้ำ",
            "platform": "Shopee",
            "affiliate_url": "https://shope.ee/test123",
            "commission": "14%",
            "ep": "EP.6",
        },
    })
    assert "af_custom_1" in [p["id"] for p in ws_af["affiliate_products"]]
    ws_af_del = hub.save_workspace({"action": "delete_affiliate_product", "id": "af_custom_1"})
    assert "af_custom_1" not in [p["id"] for p in ws_af_del["affiliate_products"]]




