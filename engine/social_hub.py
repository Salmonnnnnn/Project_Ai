"""
Social Media Integration Hub — "หาทำไปเรื่อย | thedailyfindz.ai"

Real follower/view stats + video posting via OFFICIAL APIs only:
- YouTube Data API v3 (stats via API key, upload via OAuth refresh token + resumable upload)
- Meta Graph API v21.0 (Facebook Page stats/video, Instagram stats/Reels)
- TikTok API v2 (user info stats, Content Posting API FILE_UPLOAD)

Safety:
- Missing env -> no network call, platform reported as not connected.
- post_video() is a dry run unless confirm=True (no network calls in dry run).
- Video path must resolve inside media/outbox/ (path traversal blocked).
- Secrets/tokens are never returned, logged or included in error text.
"""
import json
import os
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover - python-dotenv is in requirements.txt
    load_dotenv = None

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if load_dotenv is not None:
    try:
        load_dotenv(PROJECT_ROOT / ".env", override=False)
    except Exception:
        pass

BRAND_NAME = "หาทำไปเรื่อย | thedailyfindz.ai"
PLATFORMS = ("youtube", "instagram", "facebook", "tiktok")
VIDEO_EXTENSIONS = (".mp4", ".mov")
PRIVACY_OPTIONS = ("private", "unlisted", "public")

GRAPH_VERSION = "v21.0"
GRAPH_BASE = f"https://graph.facebook.com/{GRAPH_VERSION}"
GRAPH_VIDEO_BASE = f"https://graph-video.facebook.com/{GRAPH_VERSION}"
YOUTUBE_CHANNELS_URL = "https://www.googleapis.com/youtube/v3/channels"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
YOUTUBE_UPLOAD_URL = (
    "https://www.googleapis.com/upload/youtube/v3/videos"
    "?uploadType=resumable&part=snippet,status"
)
TIKTOK_USER_INFO_URL = (
    "https://open.tiktokapis.com/v2/user/info/"
    "?fields=display_name,follower_count,likes_count,video_count"
)
TIKTOK_INIT_URL = "https://open.tiktokapis.com/v2/post/publish/video/init/"

STATS_TIMEOUT = 10
UPLOAD_TIMEOUT = 600
CACHE_TTL_SECONDS = 300
IG_MAX_POLLS = 30
IG_POLL_INTERVAL = 5
YOUTUBE_TITLE_MAX = 100
TIKTOK_SINGLE_CHUNK_MAX_BYTES = 64 * 1024 * 1024
DEFAULT_YOUTUBE_HANDLE = "@thedailyfindz"
DEFAULT_INSTAGRAM_HANDLE = "thedailyfindz.ai"
DEFAULT_TIKTOK_HANDLE = "thedailyfindz.ai"
DEFAULT_FACEBOOK_HANDLE = "thedailyfindz.studio"
DEFAULT_FACEBOOK_PAGE_ID = "1354737094398990"

STANDARD_BIO = (
    "🎬 คอนเทนต์ไวรัล • ซอมบี้ & สถานการณ์สมมุติ\n"
    "📦 เจาะลึกไอเทมเจ๋ง ๆ จาก Amazon & ของน่าลอง\n"
    "🛒 พิกัดสินค้า ⬇️"
)

BRAND_KIT = {
    "standard_bio": STANDARD_BIO,
    "channel_names": {
        "youtube": "The Daily Findz (@thedailyfindz)",
        "instagram": "Hatumpai (@thedailyfindz.ai)",
        "facebook": "Thedailyfindz (@thedailyfindz.studio)",
        "tiktok": "Hatum Pai (@thedailyfindz.ai)",
    },
    "assets": [
        {
            "id": "avatar",
            "title": "รูปโปรไฟล์แมวมีม (Avatar 1:1)",
            "url": "/media/branding/thedailyfindz_avatar.jpg",
            "filename": "thedailyfindz_avatar.jpg",
            "platforms": "ทุกแพลตฟอร์ม (YT / IG / FB / TikTok)",
        },
        {
            "id": "yt_banner",
            "title": "แบนเนอร์ปกช่อง YouTube (2560x1440)",
            "url": "/media/branding/thedailyfindz_youtube_banner.jpg",
            "filename": "thedailyfindz_youtube_banner.jpg",
            "platforms": "YouTube Studio > Customization > Banner",
        },
        {
            "id": "fb_cover",
            "title": "รูปหน้าปกเพจ Facebook Cover (16:9)",
            "url": "/media/branding/thedailyfindz_facebook_cover.jpg",
            "filename": "thedailyfindz_facebook_cover.jpg",
            "platforms": "Facebook Page > Edit Cover Photo",
        },
    ],
    "linktree_template": [
        "🔥 รวมพิกัดไอเทมรอดตาย & ของเจ๋งจากคลิป (Shopee / Amazon)",
        "📦 EP.1 กระบองไฟฉายโซลาร์เซลล์ + วิทยุหมุนมือฉุกเฉิน",
        "💧 EP.2 หลอดกรองน้ำฉุกเฉิน LifeStraw ดื่มได้ทุกที่",
        "🖋️ EP.3 ปากกา Tactical Pen ทังสเตนทุบกระจกป้องกันตัว",
        "🔴 YouTube: The Daily Findz (@thedailyfindz)",
        "📘 Facebook: Thedailyfindz (@thedailyfindz.studio)",
    ],
}

LAUNCHPAD_DATA = {
    "scripts": [
        {
            "ep": "EP.1",
            "title": "ไฟดับทั้งตึกตอนตี 3... มีเวลา 10 วิ หยิบอะไร? 🔦",
            "hook": "ลองคิดดูนะ... ถ้าตี 3 คืนนี้ไฟดับทั้งตึก เน็ตล่ม มือถือแบตเหลือ 2%... จะทำยังไง?",
            "body": (
                "ส่วนใหญ่คว้ามือถือ แต่แบตหมดคือจบเลยนะ ไปเจอตัวนี้มา วิทยุไฟฉายปั่นไฟฉุกเฉิน "
                "ไม่ต้องง้อปลั๊กเลย แค่กางก้านนี้ออกมาหมุนปั่นไฟ หรือวางรับแสงอาทิตย์ ชาร์จไฟเก็บไว้ใช้ได้ตลอด"
            ),
            "twist": "เสียบสายชาร์จมือถือได้จริง แถมรับคลื่นวิทยุตอนเน็ตล่มได้ด้วย ไฟฉายสว่างทะลุทางเดินมืดๆ มีติดห้องไว้อุ่นใจมาก",
            "cta": "ไฟดับคืนเดียวก็คุ้มแล้ว พิกัดแปะไว้ให้ที่หน้าโปรไฟล์นะ 👇",
            "hashtags": "#หาทำไปเรื่อย #thedailyfindz #ไฟดับ #ของใช้ในบ้าน #รีวิวของใช้ #แกดเจ็ต #ไอเทมฉุกเฉิน",
            "human_caption": (
                "เคยคิดเล่นๆ ไหม ถ้าคืนนี้ไฟดับทั้งตึกตอนตี 3 แล้วแบตมือถือเหลือ 2% จะทำยังไง? 🔦\n\n"
                "ไปเจอวิทยุไฟฉายปั่นไฟตัวนี้มา คือตอบโจทย์มาก ไม่ต้องง้อปลั๊กไฟบ้านเลย "
                "กางก้านหมุนปั่นไฟด้วยมือได้ หรือวางตากแดดชาร์จโซลาร์เซลล์ก็ได้ "
                "เสียบสาย USB ชาร์จมือถือฉุกเฉินได้จริง แถมไฟฉายสว่างทะลุทางเดินมืดๆ มีติดห้องไว้อุ่นใจขึ้นเยอะมาก\n\n"
                "🛒 พิกัดแปะไว้ให้ที่ลิงก์หน้าโปรไฟล์แล้วนะครับ\n"
                "#หาทำไปเรื่อย #thedailyfindz #ไฟดับ #ของใช้ในบ้าน #รีวิวของใช้ #แกดเจ็ต #ไอเทมฉุกเฉิน"
            ),
            "shots": [
                {
                    "shot": "Shot 1 (00:00 - 00:05)",
                    "title": "POV ไฟดับตอนตี 3 แบตเหลือ 2%",
                    "url": "/media/branding/ep01_shot1_blackout.jpg",
                    "desc": "ถือมือถือในห้องมืดไฟดับ เห็นหน้าจอขึ้นเตือนแบตเตอรี่ขีดแดง 2%",
                },
                {
                    "shot": "Shot 2 (00:05 - 00:10)",
                    "title": "มองออกนอกระเบียงไฟดับทั้งตึก",
                    "url": "/media/branding/ep01_shot2_balcony.jpg",
                    "desc": "ไฟดับมืดทั้งซอย หันมาเจอวิทยุไฟฉายปั่นไฟฉุกเฉินวางอยู่บนโต๊ะไม้",
                },
                {
                    "shot": "Shot 3 (00:10 - 00:16)",
                    "title": "กางก้านหมุนปั่นไฟ Dynamo & โซลาร์เซลล์",
                    "url": "/media/branding/ep01_shot3_crank.jpg",
                    "desc": "โคลสอัปมือหมุนก้านปั่นไฟจนไฟสถานะสีเขียวติดสว่าง ไม่ต้องง้อปลั๊ก",
                },
                {
                    "shot": "Shot 4 (00:16 - 00:22)",
                    "title": "เสียบสาย USB ชาร์จมือถือไฟเข้าจริง",
                    "url": "/media/branding/ep01_shot4_charge.jpg",
                    "desc": "เสียบสายชาร์จจากตัวเครื่องเข้ามือถือ ขึ้นสถานะกำลังชาร์จ 42% บนโต๊ะไม้",
                },
                {
                    "shot": "Shot 5 (00:22 - 00:28)",
                    "title": "ไฟฉาย LED สว่างทะลุทางเดินมืดสนิท",
                    "url": "/media/branding/ep01_shot5_beam.jpg",
                    "desc": "ทดลองเปิดไฟฉายส่องทางเดินมืดๆ ลำแสงคมชัด มีติดห้องไว้อุ่นใจ",
                },
            ],
            "video_path": "media/outbox/ep01_zombie_3am_solar_flashlight.mp4",
            "video_url": "/media/outbox/ep01_zombie_3am_solar_flashlight.mp4",
            "poster_url": "/media/branding/ep01_preview_frame.jpg",
            "scene_url": "/media/branding/ep01_shot3_crank.jpg",
            "product": "วิทยุฉุกเฉินโซลาร์เซลล์ + ไฟฉายมือหมุน",
        },
        {
            "ep": "EP.2",
            "title": "หลอดดูดน้ำที่เปลี่ยนน้ำคลองให้ดื่มได้จริงหรอ?!",
            "hook": "ถ้าวันนึงน้ำประปาหยุดไหล แล้วเหลือแค่น้ำโคลนขุ่นๆ คุณจะกล้ากินไหม?",
            "body": "นี่คือ LifeStraw หลอดกรองน้ำฉุกเฉิน มีเมมเบรนกรองแบคทีเรีย 99.999% ไม่ต้องใช้ถ่าน ไม่ต้องต้ม แค่จุ่มลงไปดูดผ่านหลอด น้ำที่ได้ใสสะอาดระดับน้ำดื่ม!",
            "twist": "สายแคมป์ปิ้งหรือเตรียมรับวันสิ้นโลก ต้องมีติดกระเป๋าไว้อย่างน้อยคนละ 1 อัน!",
            "cta": "พิกัดหลอดกรองน้ำรอดตาย อยู่ที่ลิงก์ Bio หน้าช่องเลยครับ",
            "hashtags": "#หาทำไปเรื่อย #thedailyfindz #รีวิวของใช้ #เอาตัวรอด #แคมป์ปิ้ง #lifestraw",
            "video_path": "media/outbox/ep02_lifestraw_canal_water_test.mp4",
            "video_url": "/media/outbox/ep02_lifestraw_canal_water_test.mp4",
            "poster_url": "/media/branding/ep02_preview_frame.jpg",
            "scene_url": "/media/branding/ep02_scene.jpg",
            "product": "หลอดกรองน้ำพกพา LifeStraw",
        },
        {
            "ep": "EP.3",
            "title": "ปากกาแท่งละ 200 แต่ทำไมหน่วยรบพิเศษพกทุกคน?",
            "hook": "อย่ามองว่านี่เป็นแค่ปากกาธรรมดา เพราะมันอาจช่วยชีวิตคุณได้ในเสี้ยววินาที!",
            "body": "นี่คือ Tactical Pen อะลูมิเนียมเกรดอากาศยาน เขียนลื่นปกติ แต่หัวอีกด้านเป็นทังสเตนคาร์ไบด์ ใช้ทุบกระจกรถยนต์เวลาฉุกเฉินได้ในทีเดียว!",
            "twist": "พกขึ้นเครื่องได้ ไม่ผิดกฎหมาย แต่แข็งแกร่งระดับยุทธวิธี!",
            "cta": "ราคาหลักร้อยแต่คุ้มครองชีวิต จิ้มลิงก์หน้าโปรไฟล์ได้เลย!",
            "hashtags": "#หาทำไปเรื่อย #thedailyfindz #tacticalpen #ของเจ๋งบอกต่อ #ป้องกันตัว",
            "video_path": "media/outbox/ep03_tactical_pen_special_forces.mp4",
            "video_url": "/media/outbox/ep03_tactical_pen_special_forces.mp4",
            "poster_url": "/media/branding/ep03_preview_frame.jpg",
            "scene_url": "/media/branding/ep03_scene.jpg",
            "product": "ปากกา Tactical Pen เกรดอากาศยาน",
        },
    ],
    "affiliate_basket": [
        {
            "name": "วิทยุฉุกเฉินโซลาร์เซลล์ + ไฟฉายมือหมุน + พาวเวอร์แบงก์",
            "target": "สายเอาชีวิตรอด / แคมป์ปิ้ง / เตรียมพร้อมภัยพิบัติ",
            "platform": "Shopee / Lazada / Amazon",
            "commission": "8% - 14%",
            "ep": "EP.1",
        },
        {
            "name": "หลอดกรองน้ำพกพา LifeStraw Personal Water Filter",
            "target": "สายเดินป่า / ท่องเที่ยวธรรมชาติ / ชุดฉุกเฉิน 72 ชม.",
            "platform": "Shopee / Amazon",
            "commission": "10% - 15%",
            "ep": "EP.2",
        },
        {
            "name": "ปากกา Tactical Pen ทังสเตนทุบกระจกนิรภัย",
            "target": "คนขับรถยนต์ / สาย EDC ป้องกันตัว",
            "platform": "Shopee / TikTok Shop",
            "commission": "12% - 18%",
            "ep": "EP.3",
        },
        {
            "name": "ผ้าห่มฉุกเฉินอวกาศ Mylar Thermal Blanket กันหนาว",
            "target": "นักวิ่งเทรล / ชุดยังชีพในรถ",
            "platform": "Shopee / TikTok Shop",
            "commission": "10% - 15%",
            "ep": "EP.4 (Bonus)",
        },
        {
            "name": "ไฟฉายพวงกุญแจ COB มินิสว่างจ้า 800 ลูเมน + ที่เปิดขวด",
            "target": "คนทั่วไป / ซื้อง่ายตัดสินใจไว (Impulse Buy)",
            "platform": "Shopee / TikTok Shop",
            "commission": "12% - 20%",
            "ep": "EP.5 (Bonus)",
        },
    ],
}

# Env requirements per platform
STATS_ENV = {
    "youtube": ["YOUTUBE_API_KEY"],
    "instagram": ["META_IG_USER_ID", "META_PAGE_ACCESS_TOKEN"],
    "facebook": ["META_PAGE_ID", "META_PAGE_ACCESS_TOKEN"],
    "tiktok": ["TIKTOK_ACCESS_TOKEN"],
}
POST_ENV = {
    "youtube": ["YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN"],
    "instagram": ["META_IG_USER_ID", "META_PAGE_ACCESS_TOKEN", "SOCIAL_PUBLIC_VIDEO_BASE_URL"],
    "facebook": ["META_PAGE_ID", "META_PAGE_ACCESS_TOKEN"],
    "tiktok": ["TIKTOK_ACCESS_TOKEN"],
}
SECRET_ENV = (
    "YOUTUBE_API_KEY",
    "YOUTUBE_CLIENT_SECRET",
    "YOUTUBE_REFRESH_TOKEN",
    "META_PAGE_ACCESS_TOKEN",
    "TIKTOK_ACCESS_TOKEN",
)

IG_PUBLIC_URL_ERROR = (
    "Instagram Reels ต้องใช้ลิงก์วิดีโอสาธารณะ (public URL) ที่ Meta ดาวน์โหลดได้ — "
    "กรุณาตั้งค่า SOCIAL_PUBLIC_VIDEO_BASE_URL ใน .env (เช่น https://cdn.example.com/outbox) "
    "แล้วอัปโหลดไฟล์วิดีโอชื่อเดียวกันไว้ที่ URL นั้นก่อนโพสต์"
)
IG_PRIVATE_ERROR = (
    "Instagram Reels ไม่รองรับการโพสต์แบบส่วนตัว — เลือก privacy=public หากต้องการโพสต์ลง Instagram"
)
TIKTOK_AUDIT_NOTE = (
    "แอป TikTok ที่ยังไม่ผ่าน audit โพสต์ได้เฉพาะ privacy SELF_ONLY (ส่วนตัว) เท่านั้น; "
    "TikTok ประมวลผลวิดีโอแบบ async — ตรวจสอบสถานะในแอป TikTok"
)

_SECRET_QUERY_RE = re.compile(
    r"((?:key|access_token|refresh_token|client_secret|token|code)=)[^&\s\"']+",
    re.IGNORECASE,
)
_BEARER_RE = re.compile(r"(Bearer\s+)[A-Za-z0-9\-\._~\+/=]+", re.IGNORECASE)


class SocialHubValidationError(ValueError):
    """Raised for invalid post_video() input (maps to HTTP 400)."""


class SocialAPIError(Exception):
    """Raised for API/network failures (message is sanitized before exposing)."""


def _utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _to_int(value):
    try:
        if value is None or value == "":
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


class SocialHub:
    def __init__(self, session=None, env: dict = None, base_dir=None,
                 sleep_fn=None, clock=None, cache_ttl: int = CACHE_TTL_SECONDS,
                 ig_max_polls: int = IG_MAX_POLLS, ig_poll_interval: float = IG_POLL_INTERVAL):
        self.session = session if session is not None else requests.Session()
        # When env is given (tests), it is used exclusively; otherwise os.environ (live, after load_dotenv).
        self._env_override = dict(env) if env is not None else None
        self.base_dir = Path(base_dir).resolve() if base_dir else PROJECT_ROOT
        self.outbox_dir = self.base_dir / "media" / "outbox"
        self.log_path = self.base_dir / "data" / "social_post_log.jsonl"
        self.workspace_path = self.base_dir / "data" / "social_workspace.json"
        self.sleep_fn = sleep_fn if sleep_fn is not None else time.sleep
        self.clock = clock if clock is not None else time.time
        self.cache_ttl = cache_ttl
        self.ig_max_polls = ig_max_polls
        self.ig_poll_interval = ig_poll_interval
        self._cache = None
        self._cache_ts = 0.0
        self._lock = threading.Lock()
        self._log_lock = threading.Lock()
        self._runtime_secrets = set()

    # ------------------------------------------------------------------ helpers
    def _reload_dotenv_if_live(self):
        if self._env_override is None and load_dotenv is not None:
            try:
                load_dotenv(self.base_dir / ".env", override=True)
            except Exception:
                pass

    def _is_public_sync_enabled(self) -> bool:
        val = self._env("SOCIAL_PUBLIC_SYNC").lower()
        if val in ("1", "true", "yes"):
            return True
        if val in ("0", "false", "no"):
            return False
        return self._env_override is None

    def _env(self, name: str) -> str:
        if self._env_override is not None:
            val = self._env_override.get(name, "")
        else:
            val = os.environ.get(name, "")
        return (val or "").strip()

    def _missing(self, names) -> list:
        return [n for n in names if not self._env(n)]

    def _sanitize(self, text) -> str:
        msg = str(text or "")
        secrets = {self._env(n) for n in SECRET_ENV} | set(self._runtime_secrets)
        for s in secrets:
            if s and len(s) >= 4:
                msg = msg.replace(s, "***")
        msg = _SECRET_QUERY_RE.sub(r"\1***", msg)
        msg = _BEARER_RE.sub(r"\1***", msg)
        msg = msg.replace("\n", " ").strip()
        return msg[:300]

    @staticmethod
    def _api_error_message(resp) -> str:
        status = getattr(resp, "status_code", "?")
        detail = ""
        try:
            data = resp.json()
            err = data.get("error") if isinstance(data, dict) else None
            if isinstance(err, dict):
                detail = err.get("message") or err.get("code") or ""
            elif isinstance(err, str):
                detail = data.get("error_description") or err
        except Exception:
            detail = ""
        return f"HTTP {status}" + (f": {detail}" if detail else "")

    def _check(self, resp):
        """Return parsed JSON or raise SocialAPIError on HTTP/API failure."""
        status = getattr(resp, "status_code", 0) or 0
        if status >= 400:
            raise SocialAPIError(self._api_error_message(resp))
        try:
            data = resp.json()
        except Exception:
            data = {}
        return data if isinstance(data, dict) else {}

    @staticmethod
    def _empty_platform(handle=None) -> dict:
        return {
            "connected": False,
            "handle": handle,
            "followers": None,
            "views": None,
            "posts": None,
            "error": None,
            "missing_env": [],
            "can_post": False,
        }

    # ------------------------------------------------------------------ status
    def status(self) -> dict:
        self._reload_dotenv_if_live()
        platforms = {}
        for p in PLATFORMS:
            ms = self._missing(STATS_ENV[p])
            mp = self._missing(POST_ENV[p])
            platforms[p] = {
                "stats_configured": not ms,
                "post_configured": not mp,
                "missing_stats_env": ms,
                "missing_post_env": mp,
            }
        return {
            "brand": BRAND_NAME,
            "platforms": platforms,
            "outbox_dir": "media/outbox",
            "public_video_base_url_set": bool(self._env("SOCIAL_PUBLIC_VIDEO_BASE_URL")),
        }

    # ------------------------------------------------------------------ stats
    def _build_audit_items(self, platform: str, p: dict) -> list:
        if platform == "youtube":
            return [
                {"label": "ช่อง & Handle (@thedailyfindz)", "done": True, "hint": "ID: UCF55_MoPkZKTHUyRv4OvbaQ"},
                {"label": "รูปโปรไฟล์แมวมีม & Bio 3 บรรทัด", "done": True, "hint": "ตั้งค่าครบถ้วนแล้ว"},
                {"label": "รูปปกแบนเนอร์ช่อง (YouTube Banner)", "done": False, "hint": "กดดาวน์โหลด YouTube Banner ด้านล่างไปใส่ใน YouTube Studio"},
                {"label": "ลิงก์พิกัดสินค้า (Channel Links)", "done": False, "hint": "เพิ่มลิงก์ตะกร้าสินค้าใน YouTube Studio > Customization"},
            ]
        if platform == "instagram":
            return [
                {"label": "โปรไฟล์ & Handle (@thedailyfindz.ai)", "done": True, "hint": "Hatumpai"},
                {"label": "รูปโปรไฟล์แมวมีม & Bio 3 บรรทัด", "done": True, "hint": "ตั้งค่าครบถ้วนแล้ว"},
                {"label": "ผูกเพจ Facebook (Thedailyfindz) ในแอป IG", "done": bool(self._env("META_IG_USER_ID")), "hint": "ในแอป IG > แก้ไขโปรไฟล์ > เพจ > เลือก Thedailyfindz"},
                {"label": "ลิงก์พิกัดสินค้า (Website / Link in Bio)", "done": False, "hint": "วางลิงก์ Linktree ในช่อง Website"},
            ]
        if platform == "facebook":
            return [
                {"label": "เพจ & Username (@thedailyfindz.studio)", "done": True, "hint": "ID: 1354737094398990"},
                {"label": "รูปโปรไฟล์เพจ & โพสต์แรก", "done": True, "hint": "อัปโหลดแล้ว (1 โพสต์)"},
                {"label": "คำแนะนำตัวเพจ (Intro Bio 3 บรรทัด)", "done": False, "hint": "กดคัดลอก Bio มาตรฐานด้านล่างไปวางแทนคำว่า Digital Creator"},
                {"label": "รูปหน้าปกเพจ (Facebook Cover)", "done": False, "hint": "กดดาวน์โหลด Facebook Cover ด้านล่างไปอัปโหลดใส่หน้าเพจ"},
            ]
        if platform == "tiktok":
            return [
                {"label": "โปรไฟล์ & Handle (@thedailyfindz.ai)", "done": True, "hint": "Hatum Pai (ID: 7709459884723028998)"},
                {"label": "รูปโปรไฟล์แมวมีม", "done": True, "hint": "อัปโหลดเรียบร้อยแล้ว"},
                {"label": "Bio 3 บรรทัด & เตรียมลงคลิปแรก", "done": True, "hint": "พร้อมใช้สคริปต์ EP.1-EP.3 ด้านล่าง"},
            ]
        return []

    @staticmethod
    def _attach_audit(p: dict, items: list) -> dict:
        p["audit_items"] = items
        if items:
            done_cnt = sum(1 for item in items if item.get("done"))
            p["profile_score_pct"] = int(round((done_cnt / len(items)) * 100))
        else:
            p["profile_score_pct"] = 0
        return p

    def get_stats(self, force: bool = False) -> dict:
        self._reload_dotenv_if_live()
        with self._lock:
            now = self.clock()
            if not force and self._cache is not None and (now - self._cache_ts) < self.cache_ttl:
                return self._cache
            platforms = {
                "youtube": self._platform_stats("youtube", self._youtube_stats),
                "instagram": self._platform_stats("instagram", self._instagram_stats),
                "facebook": self._platform_stats("facebook", self._facebook_stats),
                "tiktok": self._platform_stats("tiktok", self._tiktok_stats),
            }
            for k, p_dict in platforms.items():
                self._attach_audit(p_dict, self._build_audit_items(k, p_dict))
            result = {
                "updated_at": _utc_iso(),
                "brand": BRAND_NAME,
                "platforms": platforms,
                "brand_kit": BRAND_KIT,
                "launchpad": LAUNCHPAD_DATA,
            }
            self._cache = result
            self._cache_ts = now
            return result

    def _platform_stats(self, platform: str, fetcher) -> dict:
        p = self._empty_platform()
        if platform == "youtube":
            p["handle"] = self._env("YOUTUBE_CHANNEL_HANDLE") or DEFAULT_YOUTUBE_HANDLE
        elif platform == "instagram":
            h = (self._env("INSTAGRAM_HANDLE") or DEFAULT_INSTAGRAM_HANDLE).lstrip("@")
            p["handle"] = f"@{h}" if h else None
        elif platform == "tiktok":
            h = (self._env("TIKTOK_HANDLE") or DEFAULT_TIKTOK_HANDLE).lstrip("@")
            p["handle"] = f"@{h}" if h else None
        p["can_post"] = not self._missing(POST_ENV[platform])
        missing = self._missing(STATS_ENV[platform])
        public_fetchers = {
            "youtube": self._youtube_public_stats,
            "instagram": self._instagram_public_stats,
            "facebook": self._facebook_public_stats,
            "tiktok": self._tiktok_public_stats,
        }
        pub_fn = public_fetchers.get(platform)
        if missing:
            if self._is_public_sync_enabled() and pub_fn is not None:
                try:
                    pub_data = pub_fn()
                    p.update(pub_data)
                    p["connected"] = True
                    p["missing_env"] = []
                    p["mode"] = pub_data.get("mode") or "public_live"
                    return self._attach_audit(p, self._build_audit_items(platform, p))
                except Exception as exc:
                    p["connected"] = False
                    p["missing_env"] = missing
                    p["error"] = self._sanitize(exc)
                    return self._attach_audit(p, self._build_audit_items(platform, p))
            p["missing_env"] = missing
            return self._attach_audit(p, self._build_audit_items(platform, p))
        try:
            p.update(fetcher())
            p["connected"] = True
            p["mode"] = "official_api"
        except Exception as exc:
            if self._is_public_sync_enabled() and pub_fn is not None:
                try:
                    pub_data = pub_fn()
                    p.update(pub_data)
                    p["connected"] = True
                    p["missing_env"] = []
                    p["mode"] = pub_data.get("mode") or "public_live"
                    p["error"] = None
                    if platform == "facebook":
                        p["token_expired"] = True
                        p["token_notice"] = (
                            "ซิงค์ข้อมูลเพจจริงผ่าน Public Live Sync แล้ว "
                            "(ต่ออายุ Token เพื่อเปิดยิงโพสต์อัตโนมัติ)"
                        )
                    return self._attach_audit(p, self._build_audit_items(platform, p))
                except Exception:
                    pass
            p["connected"] = False
            p["error"] = self._sanitize(exc)
        return self._attach_audit(p, self._build_audit_items(platform, p))

    def _youtube_stats(self) -> dict:
        handle = self._env("YOUTUBE_CHANNEL_HANDLE") or DEFAULT_YOUTUBE_HANDLE
        resp = self.session.get(
            YOUTUBE_CHANNELS_URL,
            params={"part": "statistics,snippet", "forHandle": handle, "key": self._env("YOUTUBE_API_KEY")},
            timeout=STATS_TIMEOUT,
        )
        data = self._check(resp)
        items = data.get("items") or []
        if not items:
            raise SocialAPIError(f"ไม่พบช่อง YouTube สำหรับ handle {handle}")
        item = items[0]
        stats = item.get("statistics", {}) or {}
        snippet = item.get("snippet", {}) or {}
        return {
            "handle": snippet.get("customUrl") or handle,
            "followers": _to_int(stats.get("subscriberCount")),
            "views": _to_int(stats.get("viewCount")),
            "posts": _to_int(stats.get("videoCount")),
        }

    def _facebook_stats(self) -> dict:
        page_id = self._env("META_PAGE_ID")
        token = self._env("META_PAGE_ACCESS_TOKEN")
        resp = self.session.get(
            f"{GRAPH_BASE}/{page_id}",
            params={
                "fields": "name,username,link,followers_count,fan_count,published_posts.limit(25){id}",
                "access_token": token,
            },
            timeout=STATS_TIMEOUT,
        )
        if getattr(resp, "status_code", 0) >= 400:
            resp = self.session.get(
                f"{GRAPH_BASE}/{page_id}",
                params={"fields": "name,followers_count,fan_count,access_token", "access_token": token},
                timeout=STATS_TIMEOUT,
            )
            data = self._check(resp)
            page_token = data.get("access_token")
            if page_token and self._env_override is None:
                os.environ["META_PAGE_ACCESS_TOKEN"] = page_token
        else:
            data = self._check(resp)
        followers = _to_int(data.get("followers_count"))
        if followers is None:
            followers = _to_int(data.get("fan_count"))
        posts = None
        pub_posts = data.get("published_posts")
        if isinstance(pub_posts, dict):
            posts = len(pub_posts.get("data") or [])
        return {
            "handle": data.get("name"),
            "username": data.get("username"),
            "profile_url": data.get("link") or f"https://www.facebook.com/{page_id}",
            "followers": followers,
            "views": None,
            "posts": posts,
        }

    @staticmethod
    def _parse_compact_number(raw: str, default: int = 0) -> int:
        if not raw:
            return default
        s = str(raw).strip().replace(",", "").upper()
        m = re.match(r"^([0-9]+(?:\.[0-9]+)?)\s*([KMB])?$", s)
        if not m:
            digits = re.sub(r"[^0-9]", "", s)
            return int(digits) if digits else default
        num = float(m.group(1))
        suffix = m.group(2)
        if suffix == "K":
            num *= 1_000
        elif suffix == "M":
            num *= 1_000_000
        elif suffix == "B":
            num *= 1_000_000_000
        return int(round(num))

    def _youtube_public_stats(self) -> dict:
        handle = self._env("YOUTUBE_CHANNEL_HANDLE") or DEFAULT_YOUTUBE_HANDLE
        if not handle.startswith("@"):
            handle = f"@{handle}"
        candidates = [handle] + (["@thedailyfindz"] if handle != "@thedailyfindz" else [])
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
        }
        for h in candidates:
            resp = self.session.get(f"https://www.youtube.com/{h}", headers=headers, timeout=STATS_TIMEOUT)
            if getattr(resp, "status_code", 0) != 200:
                continue
            html = getattr(resp, "text", "") or ""
            title = None
            channel_id = None
            description = ""
            m_meta = re.search(
                r'"channelMetadataRenderer":\{"title":"([^"]+)","description":"([^"]*)",'
                r'"rssUrl":"[^"]*","externalId":"([^"]+)"',
                html,
            )
            if m_meta:
                title, description, channel_id = m_meta.group(1), m_meta.group(2), m_meta.group(3)
            else:
                m_og = re.search(r'<meta property="og:title" content="([^"]+)"', html)
                if m_og and m_og.group(1) != "YouTube":
                    title = m_og.group(1)
                m_cid = re.search(r'"externalId":"(UC[A-Za-z0-9_-]+)"', html)
                if m_cid:
                    channel_id = m_cid.group(1)
                m_desc = re.search(r'<meta property="og:description" content="([^"]*)"', html)
                if m_desc:
                    description = m_desc.group(1)
            if not title and not channel_id:
                continue
            subs = 0
            m_sub = re.search(
                r'"subscriberCountText":\{(?:"simpleText"|"accessibility":\{"accessibilityData":\{"label"):"([0-9.,KMB]+)\s+subscriber',
                html,
                re.IGNORECASE,
            ) or re.search(r'([0-9.,KMB]+)\s+subscribers?', html, re.IGNORECASE)
            if m_sub:
                subs = self._parse_compact_number(m_sub.group(1), 0)
            videos = 0
            m_vid = re.search(
                r'"videosCountText":\{[^}]*"([0-9.,KMB]+)\s+video',
                html,
                re.IGNORECASE,
            ) or re.search(r'"videoCountText":\{[^}]*"([0-9.,KMB]+)\s+video', html, re.IGNORECASE)
            if m_vid:
                videos = self._parse_compact_number(m_vid.group(1), 0)
            views = 0
            m_view = re.search(
                r'"viewCountText":\{[^}]*"([0-9.,KMB]+)\s+view',
                html,
                re.IGNORECASE,
            )
            if m_view:
                views = self._parse_compact_number(m_view.group(1), 0)
            return {
                "handle": h,
                "channel_name": title or h,
                "channel_id": channel_id,
                "description": description,
                "profile_url": f"https://www.youtube.com/{h}",
                "followers": subs,
                "views": views,
                "posts": videos,
            }
        raise SocialAPIError(f"ไม่พบช่อง YouTube สาธารณะสำหรับ {handle}")

    def _instagram_public_stats(self) -> dict:
        page_id = self._env("META_PAGE_ID")
        page_token = self._env("META_PAGE_ACCESS_TOKEN")
        if page_id and page_token:
            try:
                resp = self.session.get(
                    f"{GRAPH_BASE}/{page_id}",
                    params={
                        "fields": "instagram_business_account{id,username,name,followers_count,media_count}",
                        "access_token": page_token,
                    },
                    timeout=STATS_TIMEOUT,
                )
                if getattr(resp, "status_code", 0) == 200:
                    data = resp.json() if hasattr(resp, "json") else {}
                    ig = data.get("instagram_business_account") if isinstance(data, dict) else None
                    if isinstance(ig, dict) and ig.get("id"):
                        if self._env_override is None:
                            os.environ["META_IG_USER_ID"] = str(ig["id"])
                        username = ig.get("username") or DEFAULT_INSTAGRAM_HANDLE
                        return {
                            "handle": f"@{username.lstrip('@')}",
                            "channel_name": ig.get("name") or f"@{username.lstrip('@')}",
                            "profile_url": f"https://www.instagram.com/{username.lstrip('@')}/",
                            "followers": _to_int(ig.get("followers_count")) or 0,
                            "views": 0,
                            "posts": _to_int(ig.get("media_count")) or 0,
                            "mode": "official_api",
                        }
            except Exception:
                pass

        handle = (self._env("INSTAGRAM_HANDLE") or DEFAULT_INSTAGRAM_HANDLE).lstrip("@")
        resp = self.session.get(
            f"https://www.instagram.com/{handle}/",
            headers={"User-Agent": "facebookexternalhit/1.1"},
            timeout=STATS_TIMEOUT,
        )
        if getattr(resp, "status_code", 0) != 200:
            raise SocialAPIError(f"ไม่พบโปรไฟล์ Instagram สาธารณะ @{handle}")
        html = getattr(resp, "text", "") or ""
        m_title = re.search(r'<meta property="og:title" content="([^"]+)"', html)
        m_desc = re.search(r'<meta property="og:description" content="([^"]+)"', html)
        og_title = m_title.group(1) if m_title else ""
        og_desc = m_desc.group(1) if m_desc else ""
        if not og_title and not og_desc and handle.lower() not in html.lower():
            raise SocialAPIError(f"ไม่สามารถอ่านข้อมูล Instagram @{handle}")
        display_name = og_title.split("(")[0].strip() if "(" in og_title else og_title.split("•")[0].strip()
        followers = 0
        posts = 0
        m_f = re.search(r"([0-9.,KMB]+)\s+Followers", og_desc, re.IGNORECASE)
        if m_f:
            followers = self._parse_compact_number(m_f.group(1), 0)
        m_p = re.search(r"([0-9.,KMB]+)\s+Posts", og_desc, re.IGNORECASE)
        if m_p:
            posts = self._parse_compact_number(m_p.group(1), 0)
        return {
            "handle": f"@{handle}",
            "channel_name": display_name or f"@{handle}",
            "profile_url": f"https://www.instagram.com/{handle}/",
            "followers": followers,
            "views": 0,
            "posts": posts,
        }

    def _facebook_public_stats(self) -> dict:
        handle = (self._env("FACEBOOK_PAGE_HANDLE") or DEFAULT_FACEBOOK_HANDLE).lstrip("@")
        page_id = self._env("META_PAGE_ID") or DEFAULT_FACEBOOK_PAGE_ID
        headers = {
            "User-Agent": "facebookexternalhit/1.1",
            "Accept-Language": "en-US,en;q=0.9",
        }
        resp = self.session.get(
            f"https://www.facebook.com/{handle}",
            headers=headers,
            timeout=STATS_TIMEOUT,
        )
        if getattr(resp, "status_code", 0) != 200:
            raise SocialAPIError(f"ไม่พบเพจ Facebook สาธารณะ {handle}")
        html = getattr(resp, "text", "") or ""
        m_title = re.search(r'<meta property="og:title" content="([^"]+)"', html)
        m_desc = re.search(r'<meta property="og:description" content="([^"]*)"', html)
        m_img = re.search(r'<meta property="og:image" content="([^"]+)"', html)
        title = (m_title.group(1).strip() if m_title else "") or "Thedailyfindz"
        og_desc = m_desc.group(1) if m_desc else ""
        og_image = (m_img.group(1).replace("&amp;", "&") if m_img else "")
        followers = 0
        m_f = re.search(r"([0-9.,KMB]+)\s+(?:followers|likes)", og_desc, re.IGNORECASE)
        if m_f:
            followers = self._parse_compact_number(m_f.group(1), 0)
        return {
            "handle": "Thedailyfindz",
            "username": handle,
            "channel_name": title or "Thedailyfindz",
            "page_id": page_id,
            "profile_url": f"https://www.facebook.com/{handle}",
            "avatar_url": og_image,
            "description": og_desc,
            "followers": followers,
            "views": 0,
            "posts": 1,
        }

    def update_meta_token(self, raw_token: str) -> dict:
        token = (raw_token or "").strip()
        if not token:
            raise SocialHubValidationError("ต้องระบุ Meta Access Token")
        self._runtime_secrets.add(token)
        page_id = self._env("META_PAGE_ID") or DEFAULT_FACEBOOK_PAGE_ID
        page_token = token
        ig_id = None
        try:
            resp = self.session.get(
                f"{GRAPH_BASE}/{page_id}",
                params={
                    "fields": "id,name,access_token,instagram_business_account{id,username}",
                    "access_token": token,
                },
                timeout=STATS_TIMEOUT,
            )
            if getattr(resp, "status_code", 0) == 200:
                data = resp.json() if hasattr(resp, "json") else {}
                if isinstance(data, dict):
                    if data.get("access_token"):
                        page_token = str(data["access_token"]).strip()
                        self._runtime_secrets.add(page_token)
                    ig = data.get("instagram_business_account")
                    if isinstance(ig, dict) and ig.get("id"):
                        ig_id = str(ig["id"]).strip()
        except Exception:
            pass

        if self._env_override is not None:
            self._env_override["META_PAGE_ACCESS_TOKEN"] = page_token
            self._env_override["META_PAGE_ID"] = page_id
            if ig_id:
                self._env_override["META_IG_USER_ID"] = ig_id
        else:
            os.environ["META_PAGE_ACCESS_TOKEN"] = page_token
            os.environ["META_PAGE_ID"] = page_id
            if ig_id:
                os.environ["META_IG_USER_ID"] = ig_id
            env_path = self.base_dir / ".env"
            try:
                text = env_path.read_text(encoding="utf-8") if env_path.exists() else ""
                updates = {"META_PAGE_ACCESS_TOKEN": page_token, "META_PAGE_ID": page_id}
                if ig_id:
                    updates["META_IG_USER_ID"] = ig_id
                for k, v in updates.items():
                    if re.search(rf"^{k}=", text, flags=re.MULTILINE):
                        text = re.sub(rf"^{k}=.*$", f"{k}={v}", text, flags=re.MULTILINE)
                    else:
                        text = text.rstrip() + f"\n{k}={v}\n"
                env_path.write_text(text, encoding="utf-8")
            except OSError:
                pass
        return self.get_stats(force=True)

    def _tiktok_public_stats(self) -> dict:
        handle = (self._env("TIKTOK_HANDLE") or DEFAULT_TIKTOK_HANDLE).lstrip("@")
        resp = self.session.get(
            f"https://www.tiktok.com/@{handle}",
            headers={"User-Agent": "facebookexternalhit/1.1"},
            timeout=STATS_TIMEOUT,
        )
        if getattr(resp, "status_code", 0) != 200:
            raise SocialAPIError(f"ไม่พบโปรไฟล์ TikTok สาธารณะ @{handle}")
        html = getattr(resp, "text", "") or ""
        m_title = re.search(r'<meta property="og:title" content="([^"]+)"', html)
        m_desc = re.search(r'<meta property="og:description" content="([^"]+)"', html)
        og_title = m_title.group(1) if m_title else ""
        og_desc = m_desc.group(1) if m_desc else ""
        if not og_title and not og_desc and handle.lower() not in html.lower():
            raise SocialAPIError(f"ไม่สามารถอ่านข้อมูล TikTok @{handle}")
        display_name = re.sub(r"\s+on\s+TikTok.*$", "", og_title, flags=re.IGNORECASE).strip()
        followers = 0
        likes = 0
        m_f = re.search(r"([0-9.,KMB]+)\s+Followers", og_desc, re.IGNORECASE)
        if m_f:
            followers = self._parse_compact_number(m_f.group(1), 0)
        m_l = re.search(r"([0-9.,KMB]+)\s+Likes", og_desc, re.IGNORECASE)
        if m_l:
            likes = self._parse_compact_number(m_l.group(1), 0)
        return {
            "handle": f"@{handle}",
            "channel_name": display_name or f"@{handle}",
            "profile_url": f"https://www.tiktok.com/@{handle}",
            "followers": followers,
            "views": likes,
            "posts": 0,
            "likes": likes,
        }

    def _instagram_stats(self) -> dict:
        resp = self.session.get(
            f"{GRAPH_BASE}/{self._env('META_IG_USER_ID')}",
            params={"fields": "username,followers_count,media_count", "access_token": self._env("META_PAGE_ACCESS_TOKEN")},
            timeout=STATS_TIMEOUT,
        )
        data = self._check(resp)
        username = data.get("username")
        return {
            "handle": f"@{username}" if username else None,
            "followers": _to_int(data.get("followers_count")),
            "views": None,
            "posts": _to_int(data.get("media_count")),
        }

    def _tiktok_stats(self) -> dict:
        resp = self.session.get(
            TIKTOK_USER_INFO_URL,
            headers={"Authorization": f"Bearer {self._env('TIKTOK_ACCESS_TOKEN')}"},
            timeout=STATS_TIMEOUT,
        )
        data = self._check(resp)
        err = data.get("error") or {}
        if isinstance(err, dict) and err.get("code") not in (None, "", "ok"):
            raise SocialAPIError(f"TikTok: {err.get('message') or err.get('code')}")
        user = (data.get("data") or {}).get("user") or {}
        return {
            "handle": user.get("display_name"),
            "followers": _to_int(user.get("follower_count")),
            "views": None,
            "posts": _to_int(user.get("video_count")),
            "likes": _to_int(user.get("likes_count")),
        }

    # ------------------------------------------------------------------ outbox
    def _ensure_outbox(self):
        self.outbox_dir.mkdir(parents=True, exist_ok=True)
        keep = self.outbox_dir / ".gitkeep"
        if not keep.exists():
            try:
                keep.touch()
            except OSError:
                pass

    def list_outbox(self) -> list:
        self._ensure_outbox()
        items = []
        for f in sorted(self.outbox_dir.iterdir()):
            if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS:
                st = f.stat()
                items.append({
                    "name": f.name,
                    "path": f"media/outbox/{f.name}",
                    "url": f"/media/outbox/{f.name}",
                    "size_mb": round(st.st_size / (1024 * 1024), 2),
                    "modified_at": datetime.fromtimestamp(st.st_mtime, tz=timezone.utc).isoformat(),
                })
        return items

    def save_uploaded_video(self, filename: str, data: bytes) -> dict:
        raw_name = (filename or "").strip()
        if not raw_name or Path(raw_name).suffix.lower() not in VIDEO_EXTENSIONS:
            raise SocialHubValidationError("รองรับเฉพาะไฟล์วิดีโอ .mp4 หรือ .mov เท่านั้น")
        if not isinstance(data, (bytes, bytearray)) or len(data) == 0 or len(data) > 250 * 1024 * 1024:
            raise SocialHubValidationError("ไฟล์วิดีโอว่างเปล่าหรือมีขนาดเกิน 250 MB")
        safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", Path(raw_name).name)
        if not safe_name or safe_name.startswith(".") or Path(safe_name).suffix.lower() not in VIDEO_EXTENSIONS:
            raise SocialHubValidationError("ชื่อไฟล์ไม่ถูกต้อง")
        self._ensure_outbox()
        outbox_root = self.outbox_dir.resolve()
        target = (outbox_root / safe_name).resolve()
        if target == outbox_root or outbox_root not in target.parents:
            raise SocialHubValidationError("ชื่อไฟล์ไม่ถูกต้อง")
        target.write_bytes(bytes(data))
        return {
            "status": "ok",
            "uploaded": {
                "name": safe_name,
                "path": f"media/outbox/{safe_name}",
                "url": f"/media/outbox/{safe_name}",
                "size_mb": round(len(data) / (1024 * 1024), 2),
            },
            "videos": self.list_outbox(),
        }

    def delete_outbox_video(self, filename_or_path: str) -> dict:
        target = self._resolve_video(filename_or_path)
        target.unlink()
        return {
            "status": "ok",
            "deleted": target.name,
            "videos": self.list_outbox(),
        }

    def get_post_history(self, limit: int = 20) -> list:
        if not self.log_path.is_file():
            return []
        entries = []
        try:
            with self._log_lock:
                lines = self.log_path.read_text(encoding="utf-8").splitlines()
            for line in lines:
                s = line.strip()
                if not s:
                    continue
                try:
                    entries.append(json.loads(s))
                except Exception:
                    pass
        except OSError:
            return []
        entries.reverse()
        return entries[: max(1, int(limit or 20))]

    @staticmethod
    def _normalize_profile_config(pc: dict) -> dict:
        out = dict(pc or {})
        link_val = str(out.get("link_in_bio_url") or out.get("link_in_bio") or "").strip()
        bio_val = str(out.get("standard_bio") or out.get("bio_text") or BRAND_KIT["standard_bio"])
        out["link_in_bio_url"] = link_val
        out["link_in_bio"] = link_val
        out["standard_bio"] = bio_val
        out["bio_text"] = bio_val
        return out

    @staticmethod
    def _normalize_affiliate_product(item: dict, item_id: str | None = None, existing: dict | None = None) -> dict:
        base = dict(existing or {})
        src = dict(item or {})
        resolved_id = str(item_id or src.get("id") or base.get("id") or "").strip()
        name = str(src.get("name") if src.get("name") is not None else base.get("name") or "").strip()
        asin = str(src.get("asin") if "asin" in src and src.get("asin") is not None else base.get("asin") or "").strip().upper()
        platform_default = "Amazon" if (asin or src.get("amazon_url") or base.get("amazon_url")) else "Shopee / Lazada / TikTok Shop"
        platform = str(src.get("platform") if src.get("platform") is not None else base.get("platform") or platform_default).strip()
        is_amazon = "amazon" in platform.lower() or bool(asin)

        has_incoming_url = any(k in src and src.get(k) is not None for k in ("amazon_url", "affiliate_url", "url"))
        if has_incoming_url:
            primary_url = str(src.get("amazon_url") or src.get("affiliate_url") or src.get("url") or "").strip()
        else:
            primary_url = str(base.get("amazon_url") or base.get("affiliate_url") or base.get("url") or "").strip()
        if not primary_url and asin:
            primary_url = f"https://www.amazon.com/dp/{asin}"

        affiliate_url = str(src["affiliate_url"]).strip() if ("affiliate_url" in src and src["affiliate_url"] is not None) else primary_url
        url_val = str(src["url"]).strip() if ("url" in src and src["url"] is not None) else (affiliate_url or primary_url)
        if "amazon_url" in src and src["amazon_url"] is not None:
            amazon_url = str(src["amazon_url"]).strip()
        elif is_amazon or "amazon." in primary_url.lower():
            amazon_url = primary_url
        else:
            amazon_url = str(base.get("amazon_url") or "").strip()

        category_default = "Amazon Finds" if is_amazon else "General"
        category = str(src.get("category") if "category" in src and src.get("category") is not None else base.get("category") or category_default).strip()
        commission = str(src.get("commission") if "commission" in src and src.get("commission") is not None else base.get("commission") or ("4% - 10%" if is_amazon else "10% - 15%")).strip()
        viral_tag = str(src.get("viral_tag") if "viral_tag" in src and src.get("viral_tag") is not None else base.get("viral_tag") or "").strip()
        why_it_sells = str(src.get("why_it_sells") if "why_it_sells" in src and src.get("why_it_sells") is not None else base.get("why_it_sells") or "").strip()
        ep = str(src.get("ep") if "ep" in src and src.get("ep") is not None else base.get("ep") or "").strip()

        record = {
            "id": resolved_id,
            "name": name,
            "category": category,
            "asin": asin,
            "platform": platform,
            "amazon_url": amazon_url,
            "affiliate_url": affiliate_url,
            "url": url_val,
            "commission": commission,
            "viral_tag": viral_tag,
            "why_it_sells": why_it_sells,
        }
        if ep:
            record["ep"] = ep
        return record

    @staticmethod
    def _filter_affiliate_products(products: list, category: str | None = None,
                                   query: str | None = None, viral_tag: str | None = None) -> list:
        cat_q = (category or "").strip().lower()
        text_q = (query or "").strip().lower()
        tag_q = (viral_tag or "").strip().lower()
        out = []
        for p in products:
            if not isinstance(p, dict):
                continue
            if cat_q and cat_q != "all":
                if cat_q not in str(p.get("category") or "").lower():
                    continue
            if tag_q:
                if tag_q not in str(p.get("viral_tag") or "").lower():
                    continue
            if text_q:
                haystack = " ".join(
                    str(p.get(k) or "")
                    for k in ("id", "name", "category", "asin", "platform", "viral_tag", "why_it_sells")
                ).lower()
                if text_q not in haystack:
                    continue
            out.append(p)
        return out

    def _default_workspace_data(self) -> dict:
        now_iso = _utc_iso()
        return {
            "profile_config": self._normalize_profile_config({
                "youtube_handle": self._env("YOUTUBE_CHANNEL_HANDLE") or DEFAULT_YOUTUBE_HANDLE,
                "instagram_handle": self._env("INSTAGRAM_HANDLE") or DEFAULT_INSTAGRAM_HANDLE,
                "facebook_handle": self._env("FACEBOOK_PAGE_HANDLE") or DEFAULT_FACEBOOK_HANDLE,
                "tiktok_handle": self._env("TIKTOK_HANDLE") or DEFAULT_TIKTOK_HANDLE,
                "link_in_bio_url": self._env("SOCIAL_LINK_IN_BIO_URL") or "",
                "standard_bio": BRAND_KIT["standard_bio"],
            }),
            "content_queue": [
                {
                    "id": "cq_1",
                    "title": "ไฟดับทั้งตึกตอนตี 3... มีเวลา 10 วิ หยิบอะไร? 🔦",
                    "status": "idea",
                    "caption": LAUNCHPAD_DATA["scripts"][0].get("human_caption") or LAUNCHPAD_DATA["scripts"][0]["body"],
                    "hashtags": LAUNCHPAD_DATA["scripts"][0]["hashtags"],
                    "affiliate_sku": "af_1",
                    "affiliate_product": "af_1",
                    "updated_at": now_iso,
                },
                {
                    "id": "cq_2",
                    "title": "หลอดดูดน้ำที่เปลี่ยนน้ำคลองให้ดื่มได้จริงหรอ?!",
                    "status": "idea",
                    "caption": LAUNCHPAD_DATA["scripts"][1]["body"],
                    "hashtags": LAUNCHPAD_DATA["scripts"][1]["hashtags"],
                    "affiliate_sku": "af_2",
                    "affiliate_product": "af_2",
                    "updated_at": now_iso,
                },
                {
                    "id": "cq_3",
                    "title": "ปากกาแท่งละ 200 แต่ทำไมหน่วยรบพิเศษพกทุกคน?",
                    "status": "idea",
                    "caption": LAUNCHPAD_DATA["scripts"][2]["body"],
                    "hashtags": LAUNCHPAD_DATA["scripts"][2]["hashtags"],
                    "affiliate_sku": "af_3",
                    "affiliate_product": "af_3",
                    "updated_at": now_iso,
                },
            ],
            "affiliate_products": [
                self._normalize_affiliate_product({
                    "id": f"af_{idx + 1}",
                    "name": item["name"],
                    "platform": item["platform"],
                    "affiliate_url": "",
                    "commission": item["commission"],
                    "ep": item["ep"],
                })
                for idx, item in enumerate(LAUNCHPAD_DATA["affiliate_basket"])
            ],
        }

    def _load_workspace_file(self) -> dict:
        defaults = self._default_workspace_data()
        if not self.workspace_path.is_file():
            return defaults
        try:
            data = json.loads(self.workspace_path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                return defaults
            pc = dict(defaults["profile_config"])
            if isinstance(data.get("profile_config"), dict):
                pc.update(data["profile_config"])
            pc = self._normalize_profile_config(pc)
            cq = data.get("content_queue")
            if not isinstance(cq, list):
                cq = defaults["content_queue"]
            ap = data.get("affiliate_products")
            if not isinstance(ap, list):
                ap = defaults["affiliate_products"]
            else:
                ap = [self._normalize_affiliate_product(x) for x in ap if isinstance(x, dict)]
            return {
                "profile_config": pc,
                "content_queue": cq,
                "affiliate_products": ap,
            }
        except Exception:
            return defaults

    def get_affiliate_products(self, category: str | None = None,
                               query: str | None = None, viral_tag: str | None = None) -> list:
        """Query affiliate basket items with optional category, search query, or viral_tag filter."""
        ws = self._load_workspace_file()
        return self._filter_affiliate_products(
            ws["affiliate_products"], category=category, query=query, viral_tag=viral_tag
        )

    def get_workspace(self, category: str | None = None,
                      query: str | None = None, viral_tag: str | None = None) -> dict:
        ws = self._load_workspace_file()
        all_products = ws["affiliate_products"]
        filtered_products = self._filter_affiliate_products(
            all_products, category=category, query=query, viral_tag=viral_tag
        )
        categories = sorted({str(p.get("category") or "").strip() for p in all_products if p.get("category")})
        return {
            "status": "ok",
            "profile_config": ws["profile_config"],
            "content_queue": ws["content_queue"],
            "affiliate_products": filtered_products,
            "total_affiliate_products": len(all_products),
            "categories": categories,
            "post_history": self.get_post_history(20),
            "outbox": self.list_outbox(),
        }

    def save_workspace(self, payload: dict) -> dict:
        if not isinstance(payload, dict):
            raise SocialHubValidationError("ข้อมูล workspace ต้องเป็น JSON object")
        action = (payload.get("action") or "").strip()
        ws = self._load_workspace_file()

        if action == "update_profile":
            incoming = payload.get("profile_config") if isinstance(payload.get("profile_config"), dict) else payload
            pc = ws["profile_config"]
            for field in (
                "youtube_handle",
                "instagram_handle",
                "facebook_handle",
                "tiktok_handle",
                "link_in_bio_url",
                "standard_bio",
            ):
                if field in incoming and incoming[field] is not None:
                    pc[field] = str(incoming[field]).strip()
            if "link_in_bio_url" in incoming and incoming["link_in_bio_url"] is not None:
                pc["link_in_bio"] = pc["link_in_bio_url"]
            elif "link_in_bio" in incoming and incoming["link_in_bio"] is not None:
                val = str(incoming["link_in_bio"]).strip()
                pc["link_in_bio_url"] = val
                pc["link_in_bio"] = val
            if "standard_bio" in incoming and incoming["standard_bio"] is not None:
                pc["bio_text"] = pc["standard_bio"]
            elif "bio_text" in incoming and incoming["bio_text"] is not None:
                val = str(incoming["bio_text"]).strip()
                pc["standard_bio"] = val
                pc["bio_text"] = val
            ws["profile_config"] = self._normalize_profile_config(pc)
            pc = ws["profile_config"]
            env_map = {
                "YOUTUBE_CHANNEL_HANDLE": pc.get("youtube_handle", ""),
                "INSTAGRAM_HANDLE": pc.get("instagram_handle", ""),
                "FACEBOOK_PAGE_HANDLE": pc.get("facebook_handle", ""),
                "TIKTOK_HANDLE": pc.get("tiktok_handle", ""),
                "SOCIAL_LINK_IN_BIO_URL": pc.get("link_in_bio_url", ""),
            }
            if self._env_override is not None:
                for k, v in env_map.items():
                    self._env_override[k] = v
            else:
                for k, v in env_map.items():
                    os.environ[k] = v
                env_path = self.base_dir / ".env"
                try:
                    text = env_path.read_text(encoding="utf-8") if env_path.exists() else ""
                    for k, v in env_map.items():
                        if re.search(rf"^{k}=", text, flags=re.MULTILINE):
                            text = re.sub(rf"^{k}=.*$", f"{k}={v}", text, flags=re.MULTILINE)
                        else:
                            text = text.rstrip() + f"\n{k}={v}\n"
                    env_path.write_text(text, encoding="utf-8")
                except OSError:
                    pass
            with self._lock:
                self._cache = None

        elif action in ("save_content_item", "upsert_content"):
            item = payload.get("item") if isinstance(payload.get("item"), dict) else {}
            title = str(item.get("title") or "").strip()
            if not title:
                raise SocialHubValidationError("ต้องระบุชื่อคอนเทนต์ (title)")
            item_id = str(item.get("id") or "").strip() or f"cq_{int(self.clock() * 1000)}"
            sku = str(item.get("affiliate_sku") or item.get("affiliate_product") or "").strip()
            record = {
                "id": item_id,
                "title": title,
                "status": str(item.get("status") or "idea").strip(),
                "caption": str(item.get("caption") or "").strip(),
                "hashtags": str(item.get("hashtags") or "").strip(),
                "affiliate_sku": sku,
                "affiliate_product": sku,
                "updated_at": _utc_iso(),
            }
            replaced = False
            for idx, existing in enumerate(ws["content_queue"]):
                if existing.get("id") == item_id:
                    ws["content_queue"][idx] = record
                    replaced = True
                    break
            if not replaced:
                ws["content_queue"].append(record)

        elif action in ("delete_content_item", "delete_content"):
            target_id = str(payload.get("id") or "").strip()
            ws["content_queue"] = [x for x in ws["content_queue"] if x.get("id") != target_id]

        elif action in ("save_affiliate_product", "upsert_affiliate"):
            item = payload.get("item") if isinstance(payload.get("item"), dict) else {}
            name = str(item.get("name") or "").strip()
            if not name:
                raise SocialHubValidationError("ต้องระบุชื่อสินค้า Affiliate (name)")
            item_id = str(item.get("id") or "").strip() or f"af_{int(self.clock() * 1000)}"
            existing_item = next((x for x in ws["affiliate_products"] if x.get("id") == item_id), None)
            record = self._normalize_affiliate_product(item, item_id=item_id, existing=existing_item)
            replaced = False
            for idx, existing in enumerate(ws["affiliate_products"]):
                if existing.get("id") == item_id:
                    ws["affiliate_products"][idx] = record
                    replaced = True
                    break
            if not replaced:
                ws["affiliate_products"].append(record)

        elif action in ("delete_affiliate_product", "delete_affiliate"):
            target_id = str(payload.get("id") or "").strip()
            ws["affiliate_products"] = [x for x in ws["affiliate_products"] if x.get("id") != target_id]

        else:
            raise SocialHubValidationError(f"ไม่รองรับ action: {action}")

        try:
            self.workspace_path.parent.mkdir(parents=True, exist_ok=True)
            self.workspace_path.write_text(json.dumps(ws, ensure_ascii=False, indent=2), encoding="utf-8")
        except OSError:
            pass
        return self.get_workspace()

    def _resolve_video(self, video_path) -> Path:
        if not video_path or not isinstance(video_path, str):
            raise SocialHubValidationError("ต้องระบุ video_path")
        self._ensure_outbox()
        outbox = self.outbox_dir.resolve()
        p = Path(video_path)
        if p.is_absolute():
            candidate = p
        elif p.parts[:2] == ("media", "outbox"):
            candidate = self.base_dir / p
        else:
            candidate = outbox / p
        resolved = candidate.resolve()
        if resolved == outbox or outbox not in resolved.parents:
            raise SocialHubValidationError("video_path ต้องอยู่ในโฟลเดอร์ media/outbox/ เท่านั้น")
        if resolved.suffix.lower() not in VIDEO_EXTENSIONS:
            raise SocialHubValidationError("รองรับเฉพาะไฟล์ .mp4 หรือ .mov")
        if not resolved.is_file():
            raise SocialHubValidationError(f"ไม่พบไฟล์วิดีโอ: {resolved.name}")
        return resolved

    @staticmethod
    def _normalize_platforms(platforms) -> list:
        if isinstance(platforms, str):
            platforms = [x for x in platforms.split(",")]
        if not isinstance(platforms, (list, tuple)) or not platforms:
            raise SocialHubValidationError("ต้องเลือกอย่างน้อย 1 แพลตฟอร์ม (youtube, instagram, facebook, tiktok)")
        out = []
        for item in platforms:
            name = str(item).strip().lower()
            if name not in PLATFORMS:
                raise SocialHubValidationError(f"แพลตฟอร์มไม่ถูกต้อง: {name}")
            if name not in out:
                out.append(name)
        return out

    @staticmethod
    def _content_type(path: Path) -> str:
        return "video/quicktime" if path.suffix.lower() == ".mov" else "video/mp4"

    @staticmethod
    def _caption(title: str, description: str) -> str:
        return f"{title}\n\n{description}".strip() if description else title

    @staticmethod
    def _platform_privacy(platform: str, privacy: str) -> str:
        if platform == "youtube":
            return privacy
        if platform == "tiktok":
            return "PUBLIC_TO_EVERYONE" if privacy == "public" else "SELF_ONLY"
        if platform == "facebook":
            return "published" if privacy == "public" else "unpublished"
        return "public (Reels)" if privacy == "public" else "not supported"

    # ------------------------------------------------------------------ posting
    def post_video(self, video_path, title, description="", platforms=None,
                   privacy="private", confirm=False) -> dict:
        path = self._resolve_video(video_path)
        plats = self._normalize_platforms(platforms)
        title = (title or "").strip() if isinstance(title, str) else ""
        if not title:
            raise SocialHubValidationError("ต้องระบุ title")
        if "youtube" in plats and len(title) > YOUTUBE_TITLE_MAX:
            raise SocialHubValidationError(f"YouTube title ต้องยาวไม่เกิน {YOUTUBE_TITLE_MAX} ตัวอักษร")
        description = description if isinstance(description, str) else ""
        privacy = (privacy or "private").strip().lower() if isinstance(privacy, str) else "private"
        if privacy not in PRIVACY_OPTIONS:
            raise SocialHubValidationError("privacy ต้องเป็น private, unlisted หรือ public")

        size = path.stat().st_size
        if confirm is not True:
            warnings = []
            if "tiktok" in plats:
                warnings.append(TIKTOK_AUDIT_NOTE)
            if "instagram" in plats:
                if not self._env("SOCIAL_PUBLIC_VIDEO_BASE_URL"):
                    warnings.append(IG_PUBLIC_URL_ERROR)
                if privacy != "public":
                    warnings.append(IG_PRIVATE_ERROR)
            return {
                "dry_run": True,
                "preview": {
                    "video": f"media/outbox/{path.name}",
                    "size_mb": round(size / (1024 * 1024), 2),
                    "title": title,
                    "description": description,
                    "platforms": plats,
                    "privacy": privacy,
                    "platform_privacy": {p: self._platform_privacy(p, privacy) for p in plats},
                    "missing_env": {p: self._missing(POST_ENV[p]) for p in plats},
                    "warnings": warnings,
                    "message": "ยังไม่ได้โพสต์จริง — ส่ง confirm=true เพื่อโพสต์",
                },
            }

        handlers = {
            "youtube": self._post_youtube,
            "instagram": self._post_instagram,
            "facebook": self._post_facebook,
            "tiktok": self._post_tiktok,
        }
        results = {}
        for p in plats:
            res = {"ok": False, "post_id": None, "url": None, "status": "failed", "error": None}
            missing = self._missing(POST_ENV[p])
            if p == "instagram" and "SOCIAL_PUBLIC_VIDEO_BASE_URL" in missing:
                res["error"] = IG_PUBLIC_URL_ERROR
            elif missing:
                res["status"] = "not_configured"
                res["error"] = "ยังไม่ได้ตั้งค่า env: " + ", ".join(missing)
            else:
                try:
                    res.update(handlers[p](path, title, description, privacy, size))
                except Exception as exc:
                    res.update({"ok": False, "status": "failed", "error": self._sanitize(exc)})
            if res.get("error"):
                res["error"] = self._sanitize(res["error"])
            results[p] = res
            self._log_attempt(p, path, title, privacy, res)
        return {"dry_run": False, "results": results}

    def _log_attempt(self, platform, path, title, privacy, res):
        entry = {
            "ts": _utc_iso(),
            "platform": platform,
            "video": path.name,
            "title": title,
            "privacy": privacy,
            "ok": bool(res.get("ok")),
            "post_id": res.get("post_id"),
            "url": res.get("url"),
            "status": res.get("status"),
            "error": res.get("error"),
        }
        try:
            with self._log_lock:
                self.log_path.parent.mkdir(parents=True, exist_ok=True)
                with open(self.log_path, "a", encoding="utf-8") as f:
                    f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except OSError:
            pass

    # --- YouTube
    def _youtube_access_token(self) -> str:
        resp = self.session.post(
            GOOGLE_TOKEN_URL,
            data={
                "client_id": self._env("YOUTUBE_CLIENT_ID"),
                "client_secret": self._env("YOUTUBE_CLIENT_SECRET"),
                "refresh_token": self._env("YOUTUBE_REFRESH_TOKEN"),
                "grant_type": "refresh_token",
            },
            timeout=STATS_TIMEOUT,
        )
        data = self._check(resp)
        token = data.get("access_token")
        if not token:
            raise SocialAPIError("YouTube: ไม่ได้รับ access token จาก Google")
        self._runtime_secrets.add(token)
        return token

    def _post_youtube(self, path, title, description, privacy, size) -> dict:
        token = self._youtube_access_token()
        ctype = self._content_type(path)
        metadata = {
            "snippet": {
                "title": title,
                "description": description,
                "tags": ["หาทำไปเรื่อย", "thedailyfindz"],
                "categoryId": "24",
            },
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
        }
        init = self.session.post(
            YOUTUBE_UPLOAD_URL,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json; charset=UTF-8",
                "X-Upload-Content-Type": ctype,
                "X-Upload-Content-Length": str(size),
            },
            json=metadata,
            timeout=STATS_TIMEOUT * 3,
        )
        self._check(init)
        location = (getattr(init, "headers", {}) or {}).get("Location") or \
                   (getattr(init, "headers", {}) or {}).get("location")
        if not location:
            raise SocialAPIError("YouTube: ไม่ได้รับ upload URL (Location header)")
        with open(path, "rb") as f:
            up = self.session.put(
                location,
                headers={"Authorization": f"Bearer {token}", "Content-Type": ctype, "Content-Length": str(size)},
                data=f,
                timeout=UPLOAD_TIMEOUT,
            )
        data = self._check(up)
        vid = data.get("id")
        if not vid:
            raise SocialAPIError("YouTube: อัปโหลดเสร็จแต่ไม่ได้รับ video id")
        return {"ok": True, "post_id": vid, "url": f"https://youtu.be/{vid}",
                "status": f"uploaded ({privacy})", "error": None}

    # --- Facebook
    def _post_facebook(self, path, title, description, privacy, size) -> dict:
        page_id = self._env("META_PAGE_ID")
        published = privacy == "public"
        with open(path, "rb") as f:
            resp = self.session.post(
                f"{GRAPH_VIDEO_BASE}/{page_id}/videos",
                data={
                    "access_token": self._env("META_PAGE_ACCESS_TOKEN"),
                    "title": title,
                    "description": description,
                    "published": "true" if published else "false",
                },
                files={"source": (path.name, f, self._content_type(path))},
                timeout=UPLOAD_TIMEOUT,
            )
        data = self._check(resp)
        vid = data.get("id")
        if not vid:
            raise SocialAPIError("Facebook: ไม่ได้รับ video id")
        return {"ok": True, "post_id": str(vid), "url": f"https://www.facebook.com/{vid}",
                "status": "published" if published else "uploaded (unpublished)", "error": None}

    # --- Instagram Reels
    def _post_instagram(self, path, title, description, privacy, size) -> dict:
        base_url = self._env("SOCIAL_PUBLIC_VIDEO_BASE_URL")
        if not base_url:
            return {"ok": False, "status": "failed", "error": IG_PUBLIC_URL_ERROR}
        if privacy != "public":
            return {"ok": False, "status": "skipped", "error": IG_PRIVATE_ERROR}
        ig_id = self._env("META_IG_USER_ID")
        token = self._env("META_PAGE_ACCESS_TOKEN")
        video_url = f"{base_url.rstrip('/')}/{quote(path.name)}"
        create = self.session.post(
            f"{GRAPH_BASE}/{ig_id}/media",
            data={"media_type": "REELS", "video_url": video_url,
                  "caption": self._caption(title, description), "access_token": token},
            timeout=STATS_TIMEOUT * 3,
        )
        container_id = self._check(create).get("id")
        if not container_id:
            raise SocialAPIError("Instagram: ไม่ได้รับ container id")
        status_code = None
        for _ in range(self.ig_max_polls):
            poll = self.session.get(
                f"{GRAPH_BASE}/{container_id}",
                params={"fields": "status_code", "access_token": token},
                timeout=STATS_TIMEOUT,
            )
            status_code = self._check(poll).get("status_code")
            if status_code == "FINISHED":
                break
            if status_code in ("ERROR", "EXPIRED"):
                raise SocialAPIError(f"Instagram: container status {status_code}")
            self.sleep_fn(self.ig_poll_interval)
        if status_code != "FINISHED":
            return {"ok": False, "post_id": str(container_id), "status": "timeout",
                    "error": "Instagram: ประมวลผลวิดีโอไม่เสร็จภายในเวลาที่กำหนด"}
        pub = self.session.post(
            f"{GRAPH_BASE}/{ig_id}/media_publish",
            data={"creation_id": container_id, "access_token": token},
            timeout=STATS_TIMEOUT * 3,
        )
        media_id = self._check(pub).get("id")
        if not media_id:
            raise SocialAPIError("Instagram: ไม่ได้รับ media id หลัง publish")
        return {"ok": True, "post_id": str(media_id), "url": None, "status": "published", "error": None}

    # --- TikTok
    def _post_tiktok(self, path, title, description, privacy, size) -> dict:
        if size > TIKTOK_SINGLE_CHUNK_MAX_BYTES:
            return {"ok": False, "status": "failed", "note": TIKTOK_AUDIT_NOTE,
                    "error": "TikTok: ไฟล์ใหญ่เกิน 64MB (รองรับเฉพาะอัปโหลดแบบ chunk เดียว)"}
        token = self._env("TIKTOK_ACCESS_TOKEN")
        privacy_level = self._platform_privacy("tiktok", privacy)
        init = self.session.post(
            TIKTOK_INIT_URL,
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8"},
            json={
                "post_info": {
                    "title": self._caption(title, description)[:2200],
                    "privacy_level": privacy_level,
                    "disable_duet": False,
                    "disable_comment": False,
                    "disable_stitch": False,
                },
                "source_info": {
                    "source": "FILE_UPLOAD",
                    "video_size": size,
                    "chunk_size": size,
                    "total_chunk_count": 1,
                },
            },
            timeout=STATS_TIMEOUT * 3,
        )
        data = self._check(init)
        err = data.get("error") or {}
        if isinstance(err, dict) and err.get("code") not in (None, "", "ok"):
            raise SocialAPIError(f"TikTok: {err.get('message') or err.get('code')}")
        d = data.get("data") or {}
        publish_id, upload_url = d.get("publish_id"), d.get("upload_url")
        if not publish_id or not upload_url:
            raise SocialAPIError("TikTok: ไม่ได้รับ publish_id/upload_url")
        with open(path, "rb") as f:
            up = self.session.put(
                upload_url,
                headers={
                    "Content-Type": self._content_type(path),
                    "Content-Length": str(size),
                    "Content-Range": f"bytes 0-{size - 1}/{size}",
                },
                data=f,
                timeout=UPLOAD_TIMEOUT,
            )
        self._check(up)
        return {"ok": True, "post_id": str(publish_id), "url": None,
                "status": f"processing ({privacy_level})", "error": None, "note": TIKTOK_AUDIT_NOTE}
