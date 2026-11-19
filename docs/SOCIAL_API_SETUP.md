# 📡 คู่มือเชื่อม API โซเชียล — หาทำไปเรื่อย | thedailyfindz.ai

ระบบ Social Hub ในแดชบอร์ด (หน้า YouTube Studio) ใช้ **API ทางการ** ของแต่ละแพลตฟอร์มเท่านั้น
ไม่มีการล็อกอินแทนหรือคลิกหน้าเว็บแทนคุณ คีย์ทั้งหมดเก็บในไฟล์ `.env` (ไฟล์นี้ไม่ถูก commit ขึ้น Git)

> [!IMPORTANT]
> ห้ามส่งคีย์/โทเคนให้ใครหรือวางในแชต ใส่ในไฟล์ `.env` บนเครื่องคุณเท่านั้น
> ดูชื่อตัวแปรทั้งหมดได้ที่ `.env.example`

---

## 1. ▶️ YouTube

### 1A. ยอดสมาชิก/ยอดวิว (ง่าย ~5 นาที)
1. เข้า <https://console.cloud.google.com/> → สร้างโปรเจกต์ใหม่ เช่น `thedailyfindz`
2. **APIs & Services → Library** → เปิด **YouTube Data API v3**
3. **Credentials → Create credentials → API key** → คัดลอกคีย์
4. ใส่ใน `.env`:
   ```
   YOUTUBE_API_KEY=คีย์ที่ได้
   YOUTUBE_CHANNEL_HANDLE=@thedailyfindz.ai
   ```

### 1B. อัปโหลดคลิปอัตโนมัติ (~10 นาที)
1. **OAuth consent screen** → User type **External** → ใส่ชื่อแอป + อีเมล → เพิ่มอีเมลตัวเองใน **Test users**
2. **Credentials → Create credentials → OAuth client ID** → ประเภท **Desktop app** → คัดลอก Client ID / Client Secret
3. ใส่ใน `.env`:
   ```
   YOUTUBE_CLIENT_ID=...
   YOUTUBE_CLIENT_SECRET=...
   ```
4. รัน `venv/bin/python3 scripts/youtube_oauth_setup.py` → เปิดลิงก์ที่ขึ้น → ล็อกอินบัญชีช่อง → กดอนุญาต
5. นำ refresh token ที่แสดงในเทอร์มินัลไปใส่ `.env` เป็น `YOUTUBE_REFRESH_TOKEN=...`

> [!NOTE]
> แอปที่ยังไม่ผ่านการตรวจของ Google อัปโหลดได้วันละประมาณ 6 คลิป (โควต้า 10,000 หน่วย/วัน, อัปโหลดคลิปละ ~1,600 หน่วย)
> คลิปจะตั้งค่า **ไม่ได้สร้างมาเพื่อเด็ก** อัตโนมัติ (`selfDeclaredMadeForKids=false`) เพื่อเปิดคอมเมนต์และโฆษณาคั่นได้

---

## 2. 📸 Instagram + 👥 Facebook Page (Meta)

**ต้องมีก่อน:** IG เป็นบัญชี **Professional (Creator/Business)** และเชื่อมกับ Facebook Page แล้ว (Accounts Center)

1. เข้า <https://developers.facebook.com/> → **My Apps → Create App** → ประเภท **Business**
2. เพิ่ม product **Facebook Login for Business** และ **Instagram Graph API**
3. เปิด **Graph API Explorer** → เลือกแอป → ขอสิทธิ์:
   `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `instagram_basic`, `instagram_content_publish`, `business_management`
4. กด **Generate Access Token** → แล้วแลกเป็น **long-lived token** (Access Token Debugger → Extend)
5. เรียก `GET /me/accounts` → จะได้ `id` ของเพจ (= `META_PAGE_ID`) และ `access_token` ของเพจ (= `META_PAGE_ACCESS_TOKEN`)
6. เรียก `GET /{page-id}?fields=instagram_business_account` → ได้ `META_IG_USER_ID`
7. ใส่ใน `.env`:
   ```
   META_PAGE_ID=...
   META_PAGE_ACCESS_TOKEN=...
   META_IG_USER_ID=...
   ```

> [!WARNING]
> **Instagram Reels ต้องใช้ลิงก์วิดีโอสาธารณะ** (Meta ดาวน์โหลดไฟล์จาก URL เอง) — ต้องอัปไฟล์ไว้ที่ที่เข้าถึงได้จากอินเทอร์เน็ต
> แล้วตั้ง `SOCIAL_PUBLIC_VIDEO_BASE_URL=https://.../` (ระบบจะต่อชื่อไฟล์ท้าย URL ให้)
> ถ้ายังไม่ตั้ง ระบบจะโพสต์ Facebook ได้ แต่ข้าม IG พร้อมแจ้งเหตุผล — ทางลัดคือเปิด "แชร์ไปยัง Facebook" ในแอป IG แล้วโพสต์ Reels จากมือถือแทน

---

## 3. 🎵 TikTok

1. เข้า <https://developers.tiktok.com/> → สร้างแอป → เพิ่ม product **Login Kit** และ **Content Posting API**
2. ขอ scope: `user.info.basic`, `user.info.stats`, `video.publish`
3. ทำ OAuth ล็อกอินบัญชี `thedailyfindz.ai` เพื่อรับ access token → ใส่ `.env`:
   ```
   TIKTOK_ACCESS_TOKEN=...
   ```

> [!WARNING]
> แอปที่ **ยังไม่ผ่าน TikTok audit** โพสต์ได้แค่แบบ **ส่วนตัว (SELF_ONLY)** — คลิปจะขึ้นในบัญชีแต่คนอื่นไม่เห็น ต้องเข้าแอปไปเปลี่ยนเป็นสาธารณะเอง
> ส่ง audit ได้ในหน้า developer เมื่อพร้อม (ใช้เวลาหลายวัน) และ access token หมดอายุทุก 24 ชม. ต้องต่ออายุด้วย refresh token

---

## 4. ✅ หลังใส่คีย์แล้ว

1. รีสตาร์ตเซิร์ฟเวอร์: `./start_company.sh`
2. เปิด <http://localhost:8080> → หน้า **YouTube Studio** → แผง **📡 Social Hub** → กด **🔄 รีเฟรชยอดจริง**
3. วางคลิป `.mp4` ไว้ที่ `media/outbox/` → เลือกไฟล์ → **👀 ตรวจสอบก่อนโพสต์** → **🚀 ยืนยันโพสต์จริง**
4. ประวัติการโพสต์ถูกบันทึกที่ `data/social_post_log.jsonl`

| แพลตฟอร์ม | ดูยอดจริง | โพสต์อัตโนมัติ | ข้อจำกัด |
|---|---|---|---|
| YouTube | ✅ API key | ✅ OAuth | ~6 คลิป/วัน (โควต้าฟรี) |
| Facebook Page | ✅ | ✅ อัปไฟล์ตรง | — |
| Instagram | ✅ | ⚠️ ต้องมีลิงก์วิดีโอสาธารณะ | Reels เท่านั้น |
| TikTok | ✅ | ⚠️ ส่วนตัวจนกว่าจะผ่าน audit | token หมดอายุ 24 ชม. |
