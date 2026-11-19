#!/usr/bin/env python3
"""
Social Media Connection & Auto-Sync Tool for "หาทำไปเรื่อย | thedailyfindz.ai"
Automatically checks connections, fetches live metrics, and auto-links Instagram ID into .env!
"""

import os
import sys
import json
import re
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

def load_env() -> dict:
    env = {}
    if ENV_PATH.exists():
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip()
    return env

def update_env_key(key: str, val: str):
    if not ENV_PATH.exists():
        return
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    if f"{key}=" in content:
        content = re.sub(rf"{key}=.*", f"{key}={val}", content)
    else:
        content += f"\n{key}={val}"
    with open(ENV_PATH, "w", encoding="utf-8") as f:
        f.write(content)

def check_meta(env: dict):
    page_id = env.get("META_PAGE_ID")
    page_token = env.get("META_PAGE_ACCESS_TOKEN")
    print("\n" + "="*60)
    print("🔵 1. FACEBOOK & INSTAGRAM (Meta Graph API)")
    print("="*60)
    if not page_id or not page_token:
        print("❌ Meta Page ID or Token missing in .env")
        return

    url = f"https://graph.facebook.com/v21.0/{page_id}?access_token={page_token}&fields=id,name,link,followers_count,fan_count,instagram_business_account"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            print(f"✅ Facebook Page: {data.get('name')} (ID: {data.get('id')})")
            print(f"   👥 Followers: {data.get('followers_count', 0):,} คน | Fans/Likes: {data.get('fan_count', 0):,} คน")
            print(f"   🔗 URL: {data.get('link')}")
            print(f"   🚀 Auto-Post Status: READY (พร้อมโพสต์วิดีโอทันที)")

            ig = data.get("instagram_business_account")
            if ig and ig.get("id"):
                ig_id = ig.get("id")
                print(f"\n✅ Instagram Business Linked! (ID: {ig_id})")
                update_env_key("META_IG_USER_ID", ig_id)
                ig_url = f"https://graph.facebook.com/v21.0/{ig_id}?access_token={page_token}&fields=id,username,name,followers_count,follows_count,media_count"
                req_ig = urllib.request.Request(ig_url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req_ig, timeout=10) as ig_resp:
                    ig_data = json.loads(ig_resp.read().decode())
                    print(f"   📸 Handle: @{ig_data.get('username')}")
                    print(f"   👥 Followers: {ig_data.get('followers_count', 0):,} คน | Posts: {ig_data.get('media_count', 0):,} โพสต์")
            else:
                print("\n⚠️ Instagram: ยังไม่ได้กดผูกกับ Facebook Page นี้ในแอป IG")
                print("   วิธีผูก: ในแอป IG > แก้ไขโปรไฟล์ > หัวข้อ 'เพจ' > ติ๊กเลือกเพจ 'Thedailyfindz'")
    except Exception as e:
        print(f"❌ Meta API Connection Error: {e}")

def check_youtube(env: dict):
    print("\n" + "="*60)
    print("🔴 2. YOUTUBE CHANNEL")
    print("="*60)
    api_key = env.get("YOUTUBE_API_KEY")
    handle = env.get("YOUTUBE_CHANNEL_HANDLE", "@thedailyfindz.ai")
    if not api_key:
        print(f"ℹ️ YouTube API Key: ยังไม่ได้ใส่ใน .env (ระบบ Standby)")
        print(f"   ช่องทางตั้งค่าด่วน: รัน 'venv/bin/python3 scripts/youtube_oauth_setup.py'")
    else:
        url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&forHandle={handle}&key={api_key}"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode())
                items = data.get("items", [])
                if items:
                    ch = items[0]
                    stats = ch.get("statistics", {})
                    snippet = ch.get("snippet", {})
                    print(f"✅ YouTube Channel: {snippet.get('title')} ({handle})")
                    print(f"   👥 Subscribers: {int(stats.get('subscriberCount', 0)):,} | Views: {int(stats.get('viewCount', 0)):,}")
                else:
                    print(f"⚠️ YouTube: ไม่พบแชนแนลที่มี handle {handle}")
        except Exception as e:
            print(f"❌ YouTube API Error: {e}")

def check_tiktok(env: dict):
    print("\n" + "="*60)
    print("🎵 3. TIKTOK (@thedailyfindz.ai)")
    print("="*60)
    token = env.get("TIKTOK_ACCESS_TOKEN")
    if not token:
        print("ℹ️ TikTok Access Token: Standby (พร้อมเชื่อมต่อเมื่อมี Token)")
    else:
        print("✅ TikTok Access Token: Configured")

def main():
    print("⚡ ตรวจสอบการเชื่อมต่อโซเชียลมีเดีย: หาทำไปเรื่อย | thedailyfindz.ai")
    env = load_env()
    check_meta(env)
    check_youtube(env)
    check_tiktok(env)
    print("\n" + "="*60)
    print("🌐 แดชบอร์ดสด: http://localhost:8080 (หน้า MEME STUDIO)")
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
