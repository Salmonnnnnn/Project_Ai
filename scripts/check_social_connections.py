#!/usr/bin/env python3
"""
Social Media Connection & Profile Audit Tool for "หาทำไปเรื่อย | thedailyfindz.ai"
Checks all 4 real user social profiles via SocialHub().get_stats(force=True)
and audits profile completeness across Facebook, Instagram, YouTube, and TikTok.
"""

import os
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from engine.social_hub import SocialHub, GRAPH_BASE, STATS_TIMEOUT

ENV_PATH = BASE_DIR / ".env"


def update_env_key(key: str, val: str):
    if not ENV_PATH.exists():
        return
    with open(ENV_PATH, "r", encoding="utf-8") as f:
        content = f.read()
    if re.search(rf"^{key}=", content, flags=re.MULTILINE):
        content = re.sub(rf"^{key}=.*$", f"{key}={val}", content, flags=re.MULTILINE)
    else:
        content = content.rstrip() + f"\n{key}={val}\n"
    with open(ENV_PATH, "w", encoding="utf-8") as f:
        f.write(content)


def audit_facebook_profile(hub: SocialHub, fb_stats: dict) -> list[str]:
    notes = []
    page_id = os.environ.get("META_PAGE_ID", "").strip()
    token = os.environ.get("META_PAGE_ACCESS_TOKEN", "").strip()
    if page_id and token:
        try:
            resp = hub.session.get(
                f"{GRAPH_BASE}/{page_id}",
                params={
                    "fields": "name,username,about,description,website,cover,picture{url},instagram_business_account{id,username}",
                    "access_token": token,
                },
                timeout=STATS_TIMEOUT,
            )
            if getattr(resp, "status_code", 0) == 200:
                data = resp.json()
                if not data.get("cover"):
                    notes.append("⚠️ ยังไม่มีรูปหน้าปกเพจ (Cover Banner) — แนะนำอัปโหลดภาพ Banner 16:9 โทนครีมเบจ/มินิมอล")
                else:
                    notes.append("✅ รูปหน้าปกเพจ (Cover Banner): ตั้งค่าแล้ว")
                if not data.get("about") and not data.get("description"):
                    notes.append("⚠️ ยังไม่ได้เขียนคำอธิบายเพจ (About/Bio) — แนะนำใส่สโลแกน 'หาทำไปเรื่อย | คัดของน่าใช้ ไอเดีย AI & รีวิวของแต่งบ้าน'")
                else:
                    notes.append("✅ คำอธิบายเพจ (About/Bio): ตั้งค่าแล้ว")
                if not data.get("website"):
                    notes.append("⚠️ ยังไม่ได้ใส่ลิงก์เว็บไซต์/Affiliate Link ในหน้าเพจ (Link in Bio)")
                else:
                    notes.append(f"✅ ลิงก์หน้าเพจ (Website): {data.get('website')}")
                ig = data.get("instagram_business_account")
                if isinstance(ig, dict) and ig.get("id"):
                    update_env_key("META_IG_USER_ID", str(ig["id"]))
                    notes.append(f"✅ ผูกบัญชี Instagram Business กับเพจเรียบร้อยแล้ว (IG ID: {ig['id']})")
                else:
                    notes.append("ℹ️ Instagram ยังไม่ได้กดเชื่อมเข้ากับ Facebook Page ในแอป IG (ตอนนี้ซิงค์ผ่าน Public Live Profile แล้ว)")
        except Exception:
            pass
    if not notes:
        if not fb_stats.get("username"):
            notes.append("ℹ️ แนะนำตั้งค่า Custom Username (@thedailyfindz) และตรวจสอบ Cover Banner + Link in Bio")
    return notes


def audit_instagram_profile(ig_stats: dict) -> list[str]:
    notes = []
    followers = ig_stats.get("followers") or 0
    posts = ig_stats.get("posts") or 0
    if posts == 0:
        notes.append("📌 ยังไม่มีโพสต์ (0 Posts) — แนะนำลง Reels คลิปแรก + ตั้งค่า Highlights (ป้ายยาของใช้ / AI Tools)")
    if followers == 0:
        notes.append("📌 บัญชีเริ่มต้นใหม่ (0 Followers) — แนะนำใส่ลิงก์รวมสินค้า (Linktree / Shopee Coll) ในช่อง Bio")
    notes.append("🔗 หากต้องการยิง Reels อัตโนมัติผ่าน Meta API: ในแอป IG > แก้ไขโปรไฟล์ > เพจ > เลือกเพจ 'Thedailyfindz'")
    return notes


def audit_youtube_profile(yt_stats: dict) -> list[str]:
    notes = []
    desc = (yt_stats.get("description") or "").strip()
    posts = yt_stats.get("posts") or 0
    if not desc:
        notes.append("⚠️ ยังไม่ได้ใส่คำอธิบายช่อง (Channel Description) และลิงก์โซเชียลในหน้า About")
    else:
        notes.append(f"✅ คำอธิบายช่อง (Description): {desc[:80]}")
    if posts == 0:
        notes.append("📌 ยังไม่มีคลิปวิดีโอ (0 Videos) — แนะนำอัปโหลด Shorts หรือคลิปยาว 8-12 นาทีคลิปแรก และเพิ่ม Channel Banner")
    return notes


def audit_tiktok_profile(tt_stats: dict) -> list[str]:
    notes = []
    followers = tt_stats.get("followers") or 0
    likes = tt_stats.get("likes") or 0
    if followers == 0 and likes == 0:
        notes.append("📌 บัญชีพร้อมใช้งาน (0 Followers / 0 Likes) — แนะนำใส่ Bio 'หาทำไปเรื่อย | ป้ายยาของเด็ด & AI' และลงคลิปสั้น 45-60 วินาที")
    return notes


def main():
    print("\n" + "=" * 72)
    print("⚡ ระบบตรวจสอบการเชื่อมต่อโซเชียลมีเดียทั้ง 4 ช่องทาง: หาทำไปเรื่อย | thedailyfindz.ai")
    print("=" * 72)

    hub = SocialHub()
    stats = hub.get_stats(force=True)
    platforms = stats.get("platforms", {})

    # 1. Facebook Page
    fb = platforms.get("facebook", {})
    fb_status = "🟢 CONNECTED" if fb.get("connected") else "🔴 DISCONNECTED"
    print(f"\n1. 🔵 FACEBOOK PAGE ({fb_status})")
    print(f"   • ชื่อเพจ (Handle): {fb.get('handle') or 'Thedailyfindz'}")
    print(f"   • โหมดการเชื่อมต่อ: {fb.get('mode', 'official_api')}")
    print(f"   • ผู้ติดตาม (Followers): {(fb.get('followers') or 0):,} คน | โพสต์: {fb.get('posts') if fb.get('posts') is not None else 0} โพสต์")
    print(f"   • ลิงก์โปรไฟล์: {fb.get('profile_url') or 'https://www.facebook.com/1354737094398990'}")
    print(f"   • ความพร้อม Auto-Post: {'🚀 พร้อมโพสต์วิดีโอทันที (META_PAGE_ACCESS_TOKEN)' if fb.get('can_post') else '⏳ รอตั้งค่า Token'}")
    for note in audit_facebook_profile(hub, fb):
        print(f"   {note}")

    # 2. Instagram
    ig = platforms.get("instagram", {})
    ig_status = "🟢 CONNECTED" if ig.get("connected") else "🔴 DISCONNECTED"
    print(f"\n2. 📸 INSTAGRAM ({ig_status})")
    print(f"   • บัญชี (Handle): {ig.get('handle') or '@thedailyfindz.ai'} ({ig.get('channel_name') or 'Hatumpai'})")
    print(f"   • โหมดการเชื่อมต่อ: {ig.get('mode', 'public_live')}")
    print(f"   • ผู้ติดตาม (Followers): {(ig.get('followers') or 0):,} คน | โพสต์ (Posts): {(ig.get('posts') or 0):,} โพสต์")
    print(f"   • ลิงก์โปรไฟล์: {ig.get('profile_url') or 'https://www.instagram.com/thedailyfindz.ai/'}")
    for note in audit_instagram_profile(ig):
        print(f"   {note}")

    # 3. YouTube
    yt = platforms.get("youtube", {})
    yt_status = "🟢 CONNECTED" if yt.get("connected") else "🔴 DISCONNECTED"
    print(f"\n3. 🔴 YOUTUBE CHANNEL ({yt_status})")
    print(f"   • ชื่อช่อง (Channel): {yt.get('channel_name') or 'The Daily Findz'} ({yt.get('handle') or '@thedailyfindz'})")
    if yt.get("channel_id"):
        print(f"   • Channel ID: {yt.get('channel_id')}")
    print(f"   • โหมดการเชื่อมต่อ: {yt.get('mode', 'public_live')}")
    print(f"   • ผู้ติดตาม (Subscribers): {(yt.get('followers') or 0):,} คน | ยอดวิวรวม: {(yt.get('views') or 0):,} วิว | คลิป: {(yt.get('posts') or 0):,} คลิป")
    print(f"   • ลิงก์โปรไฟล์: {yt.get('profile_url') or 'https://www.youtube.com/@thedailyfindz'}")
    for note in audit_youtube_profile(yt):
        print(f"   {note}")

    # 4. TikTok
    tt = platforms.get("tiktok", {})
    tt_status = "🟢 CONNECTED" if tt.get("connected") else "🔴 DISCONNECTED"
    print(f"\n4. 🎵 TIKTOK ({tt_status})")
    print(f"   • บัญชี (Handle): {tt.get('handle') or '@thedailyfindz.ai'} ({tt.get('channel_name') or 'Hatum Pai'})")
    print(f"   • โหมดการเชื่อมต่อ: {tt.get('mode', 'public_live')}")
    print(f"   • ผู้ติดตาม (Followers): {(tt.get('followers') or 0):,} คน | ยอดหัวใจ (Likes): {(tt.get('likes') or 0):,} ครั้ง")
    print(f"   • ลิงก์โปรไฟล์: {tt.get('profile_url') or 'https://www.tiktok.com/@thedailyfindz.ai'}")
    for note in audit_tiktok_profile(tt):
        print(f"   {note}")

    connected_total = sum(1 for p in ("facebook", "instagram", "youtube", "tiktok") if platforms.get(p, {}).get("connected"))
    print("\n" + "=" * 72)
    print(f"✅ สรุปสถานะ: เชื่อมต่อสำเร็จครบ {connected_total}/4 ช่องทาง | แดชบอร์ดสด: http://localhost:8080")
    print("=" * 72 + "\n")


if __name__ == "__main__":
    main()
