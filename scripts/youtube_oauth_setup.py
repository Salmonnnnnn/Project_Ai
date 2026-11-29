#!/usr/bin/env python3
"""
YouTube OAuth 2.0 Refresh Token Setup Helper
============================================
Guides the user through obtaining a YOUTUBE_REFRESH_TOKEN for YouTube video uploads.

Reads:
- YOUTUBE_CLIENT_ID
- YOUTUBE_CLIENT_SECRET
from .env or os.environ.

Flow:
1. Generates Google consent URL with offline access and prompt=consent.
2. Runs a one-shot local HTTP server on port 8765 to capture the authorization code.
3. Exchanges code for tokens via Google OAuth2 token endpoint.
4. Prints YOUTUBE_REFRESH_TOKEN once in terminal for easy copying into .env.
5. Never writes secrets to log files or persistent storage.
"""

import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlencode, parse_qs, urlparse

import requests

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if load_dotenv is not None:
    try:
        load_dotenv(PROJECT_ROOT / ".env", override=False)
    except Exception:
        pass

DEFAULT_PORT = 8765
DEFAULT_REDIRECT_URI = f"http://localhost:{DEFAULT_PORT}"
OAUTH_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
OAUTH_TOKEN_URL = "https://oauth2.googleapis.com/token"
DEFAULT_SCOPES = (
    "https://www.googleapis.com/auth/youtube.upload "
    "https://www.googleapis.com/auth/youtube.readonly"
)


def build_consent_url(
    client_id: str,
    redirect_uri: str = DEFAULT_REDIRECT_URI,
    scope: str = DEFAULT_SCOPES,
) -> str:
    """Build the Google OAuth 2.0 authorization URL."""
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": scope,
        "access_type": "offline",
        "prompt": "consent",
    }
    return f"{OAUTH_AUTH_URL}?{urlencode(params)}"


class _OAuthCaptureHandler(BaseHTTPRequestHandler):
    """One-shot request handler capturing the authorization code."""

    auth_code = None
    auth_error = None

    def log_message(self, format, *args):
        # Suppress default server access logs to prevent token/code leakage
        pass

    def do_GET(self):
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)

        if "code" in params:
            _OAuthCaptureHandler.auth_code = params["code"][0]
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            html = (
                "<!DOCTYPE html><html><head><meta charset='utf-8'><title>Authorization Successful</title></head>"
                "<body style='font-family:system-ui,sans-serif;padding:2rem;text-align:center;background:#0f172a;color:#f8fafc;'>"
                "<h1 style='color:#10b981;'>✓ ได้รับสิทธิ์เรียบร้อยแล้ว</h1>"
                "<p>คุณสามารถปิดหน้าต่างนี้และกลับไปดูผลลัพธ์ที่ Terminal ได้เลย</p>"
                "</body></html>"
            )
            self.wfile.write(html.encode("utf-8"))
        elif "error" in params:
            _OAuthCaptureHandler.auth_error = params["error"][0]
            self.send_response(400)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            err_msg = _OAuthCaptureHandler.auth_error
            html = (
                f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>Authorization Failed</title></head>"
                f"<body style='font-family:system-ui,sans-serif;padding:2rem;text-align:center;background:#0f172a;color:#f8fafc;'>"
                f"<h1 style='color:#ef4444;'>✗ การยืนยันสิทธิ์ไม่สำเร็จ</h1>"
                f"<p>ข้อผิดพลาด: {err_msg}</p>"
                f"</body></html>"
            )
            self.wfile.write(html.encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()


def wait_for_auth_code(port: int = DEFAULT_PORT) -> str:
    """Run a one-shot HTTP server on port and wait for the authorization code."""
    server = HTTPServer(("127.0.0.1", port), _OAuthCaptureHandler)
    server.timeout = 180  # wait up to 3 minutes

    try:
        while _OAuthCaptureHandler.auth_code is None and _OAuthCaptureHandler.auth_error is None:
            server.handle_request()
    finally:
        server.server_close()

    if _OAuthCaptureHandler.auth_error:
        raise RuntimeError(f"Google OAuth Error: {_OAuthCaptureHandler.auth_error}")
    if not _OAuthCaptureHandler.auth_code:
        raise RuntimeError("หมดเวลารอ Authorization Code หรือไม่ได้รับ Code จาก Google")

    return _OAuthCaptureHandler.auth_code


def exchange_code_for_tokens(
    code: str,
    client_id: str,
    client_secret: str,
    redirect_uri: str = DEFAULT_REDIRECT_URI,
    session: requests.Session | None = None,
) -> dict:
    """Exchange authorization code for access and refresh tokens."""
    sess = session if session is not None else requests.Session()
    payload = {
        "code": code,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code",
    }
    resp = sess.post(OAUTH_TOKEN_URL, data=payload, timeout=30)
    if resp.status_code != 200:
        detail = ""
        try:
            err = resp.json()
            detail = err.get("error_description") or err.get("error") or ""
        except Exception:
            pass
        raise RuntimeError(f"Token exchange failed (HTTP {resp.status_code}): {detail}")
    return resp.json()


def main():
    print("=" * 70)
    print("🎬 YouTube OAuth 2.0 Setup Helper — thedailyfindz.ai")
    print("=" * 70)

    client_id = os.environ.get("YOUTUBE_CLIENT_ID", "").strip()
    client_secret = os.environ.get("YOUTUBE_CLIENT_SECRET", "").strip()

    if not client_id or not client_secret:
        print("\n❌ ไม่พบ YOUTUBE_CLIENT_ID หรือ YOUTUBE_CLIENT_SECRET ใน .env หรือสภาพแวดล้อม")
        print("กรุณาสร้าง OAuth Client ID (Desktop / Web App) ใน Google Cloud Console:")
        print("1. ไปที่ https://console.cloud.google.com/apis/credentials")
        print("2. สร้าง OAuth 2.0 Client ID (ประเภท Web Application หรือ Desktop App)")
        print(f"3. ตั้ง Authorized redirect URIs ให้มี: {DEFAULT_REDIRECT_URI}")
        print("4. นำ Client ID และ Client Secret มาใส่ในไฟล์ .env")
        print("   YOUTUBE_CLIENT_ID=your_client_id.apps.googleusercontent.com")
        print("   YOUTUBE_CLIENT_SECRET=your_client_secret")
        print("5. รันสคริปต์นี้ใหม่อีกครั้ง\n")
        sys.exit(1)

    auth_url = build_consent_url(client_id, DEFAULT_REDIRECT_URI)

    print("\n👉 ขั้นตอนที่ 1: เปิดลิงก์ด้านล่างในเบราว์เซอร์เพื่ออนุญาตสิทธิ์เข้าถึง YouTube:")
    print("-" * 70)
    print(auth_url)
    print("-" * 70)
    print(f"\n👉 ขั้นตอนที่ 2: ระบบกำลังเปิด Local Server รอรับ Callback ที่ {DEFAULT_REDIRECT_URI} ...")
    print("(กดเข้าสู่ระบบด้วยบัญชี Google ที่เป็นเจ้าของช่อง YouTube แล้วกด 'อนุญาต' / 'Continue')\n")

    try:
        code = wait_for_auth_code(port=DEFAULT_PORT)
    except KeyboardInterrupt:
        print("\n⚠️ ยกเลิกการทำงานโดยผู้ใช้")
        sys.exit(1)
    except Exception as exc:
        print(f"\n❌ เกิดข้อผิดพลาดขณะรอ Authorization Code: {exc}")
        sys.exit(1)

    print("✓ ได้รับ Authorization Code เรียบร้อยแล้ว กำลังขอ Refresh Token จาก Google...")

    try:
        token_data = exchange_code_for_tokens(code, client_id, client_secret, DEFAULT_REDIRECT_URI)
    except Exception as exc:
        print(f"\n❌ แลกเปลี่ยน Token ไม่สำเร็จ: {exc}")
        sys.exit(1)

    refresh_token = token_data.get("refresh_token")

    if not refresh_token:
        print("\n⚠️ ไม่ได้รับ refresh_token ในคำตอบของ Google!")
        print("สาเหตุที่เป็นไปได้: คุณเคยให้สิทธิ์แอปนี้ไปแล้ว Google จึงส่งเฉพาะ access_token")
        print("วิธีแก้ไข:")
        print("1. ไปที่ https://myaccount.google.com/permissions")
        print("2. ลบสิทธิ์ของแอปนี้ออก (Remove access)")
        print("3. รันสคริปต์นี้ใหม่อีกครั้งเพื่อขอ refresh_token ใหม่")
        sys.exit(1)

    print("\n" + "=" * 70)
    print("🎉 ดึง Refresh Token สำเร็จเรียบร้อยแล้ว!")
    print("=" * 70)
    print("คัดลอกค่านี้ไปบันทึกในไฟล์ .env ในโปรเจกต์ของคุณ:\n")
    print(f"YOUTUBE_REFRESH_TOKEN={refresh_token}")
    print("\n" + "=" * 70)
    print("🔒 ข้อควรระวัง: อย่า commit ค่านี้ลงใน git หรือแชร์ให้ผู้อื่นเด็ดขาด!")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
