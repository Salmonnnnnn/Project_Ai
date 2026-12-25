# For Nong Chompoo — 26 December 2026

> *"A little world made just for you."*
> เว็บไซต์เซอร์ไพรส์วันเกิดแบบ Interactive Editorial สำหรับ **น้องชม (Chompoo / Nong Chompoo)** — `26 December 2026` (`Asia/Bangkok`, UTC+7)

---

## Overview · ภาพรวมโปรเจกต์

**For Nong Chompoo** คือเว็บไซต์อวยพรวันเกิดสไตล์ **Pink Luxury Editorial** (โทนสี `#F7DDE5`, `#FCEEF0`, `#FFF9F4`, `#FFFFFF`, `#D7A9B5`, `#9B6578`) ที่ออกแบบให้เหมือนเปิดกล่องของขวัญและการ์ดระดับไฮเอนด์บนเว็บ ผ่านประสบการณ์ต่อเนื่อง 6 บท (Single-Page Editorial Journey):

1. **N° 01 — Welcome Gate (`WelcomeSection` + `Countdown`)**
   หน้าต้อนรับแบบเต็มจอพร้อมดอกกุหลาบสีขาว/ชมพู ริบบิ้นผ้าซาติน สายไข่มุก และนาฬิกานับถอยหลังแบบเรียลไทม์สู่วันที่ `26 ธันวาคม 2026 00:00` ตามเวลา `Asia/Bangkok`
2. **N° 02 — The Celebration (`BirthdayHero`)**
   หน้าอวยพรหลักพร้อมเค้กวันเกิดสองชั้นประดับกุหลาบขาว และปุ่ม `"Let's Celebrate"` ที่เลื่อนไปยังช่วงอธิษฐานอย่างนุ่มนวล
3. **N° 03 — Make a Wish (`BirthdayCake`)**
   เค้กวันเกิดแบบอินเทอร์แอคทีฟ — กด `"Make a Wish"` เพื่อหลับตาอธิษฐาน แล้วกด `"Blow the Candles"` เพื่อเป่าเทียนพร้อมควันจางๆ ประกายดาว และ Confetti
4. **N° 04 — A Little Gift (`GiftBox`)**
   กล่องของขวัญผูกโบว์ซาตินที่ขยับเบาๆ เมื่อแตะ และเมื่อกด `"OPEN YOUR GIFT"` โบว์จะคลายออก ฝาเปิดขึ้นพร้อมลำแสงอบอุ่น หัวใจ ดวงดาว และข้อความเซอร์ไพรส์
5. **N° 05 — A Letter For You (`EnvelopeLetter`)**
   ซองจดหมายปิดผนึกครั่งสีชมพู (`Wax Seal`) — เมื่อกดเปิด ครั่งจะแตกออก ฝาซองพับเปิด และกระดาษจดหมายจะเลื่อนขึ้นมาเป็นแผ่นจดหมายภาษาไทยฉบับเต็มที่อ่านง่ายทั้งบนมือถือและเดสก์ท็อป
6. **N° 06 — One Last Thing (`FinalSurprise`)**
   บทส่งท้ายสุดอบอุ่นพร้อมสายฝน Confetti ฉลองวันเกิด ข้อความขอบคุณ และปุ่ม `"Replay Your Surprise"` สำหรับรีเซ็ตสถานะทั้งหมดเพื่อย้อนกลับมาเปิดประสบการณ์ใหม่อีกครั้ง
7. **Persistent Floating Music Controller (`MusicPlayer` + `MusicProvider`)**
   เครื่องเล่นเพลงเปียโนลอยตัวแบบ Glass Pill ที่ทำงานต่อเนื่องตลอดการเลื่อนหน้า เริ่มบรรเลงเฉพาะหลังจากผู้ใช้กด `"ENTER THE SURPRISE"` เท่านั้น พร้อมปุ่ม Play/Pause, แถบปรับระดับเสียง (Volume Slider), ไฟ Equalizer และสถานะเสียงตามจริง

---

## Tech Stack & Architecture · เทคโนโลยีและสถาปัตยกรรม

- **Framework**: React 19 + TypeScript (Strict Mode, `noUnusedLocals`, `noUnusedParameters`)
- **Build Tool**: Vite 8
- **Styling**: Tailwind CSS v4 (`@tailwindcss/vite`) + Custom Editorial CSS Tokens (`src/index.css`)
- **Animation**: Motion (`motion/react`) + Lightweight Canvas Confetti + CSS Keyframe Particles (รองรับ `prefers-reduced-motion` ครบทุกจุด)
- **Typography** (Self-hosted ผ่าน `@fontsource` ไม่ต้องพึ่ง CDN ภายนอก):
  - Display & Editorial Serif: `Cormorant Garamond`
  - Thai & UI Sans: `Noto Sans Thai`
  - Handwritten Letter Script: `Charm`
- **Audio Engine**:
  - **Built-in Web Audio Piano Synth (`src/lib/pianoSynth.ts`)**: บรรเลงเพลงเปียโนต้นฉบับ *"Little World"* (F major, 72 BPM, 16-bar loop พร้อม soft dynamics & convolution reverb) ทันทีโดยไม่ต้องมีไฟล์เสียงภายนอก และปลดล็อกเสียงบน iOS Safari ภายใน user click gesture
  - **Optional MP3 Override**: รองรับการวางไฟล์ `public/music/piano.mp3` แล้วตั้งค่า `"file": "piano.mp3"` ใน `public/music/manifest.json` เพื่อใช้เพลงที่ต้องการแทนอัตโนมัติ (โดยไม่เกิด Network 404 บน GitHub Pages หรือ Vercel เมื่อไม่ได้ใส่ไฟล์ MP3)
- **Icons & Artwork**: Custom bespoke SVG illustrations (`Rose`, `Ribbon`, `Pearl`, `Cake`, `GiftBox`, `Envelope`, `WaxSeal`) + `lucide-react`

---

## Project Structure · โครงสร้างไฟล์

```text
for-norn-chom/
├── index.html                      # HTML entry, Thai/English metadata, Open Graph, mobile viewport-fit
├── package.json                    # Scripts & dependencies
├── tsconfig.json                   # Root TypeScript project references
├── tsconfig.app.json               # Strict app TypeScript config
├── tsconfig.node.json              # Vite config TypeScript settings
├── vite.config.ts                  # Vite + React + Tailwind CSS v4 plugin config
├── vercel.json                     # Vercel SPA static deployment configuration
├── public/
│   ├── favicon.svg                 # Custom pastel-pink heart & pearl emblem
│   └── music/
│       ├── manifest.json           # Zero-404 optional audio manifest ("file": null by default)
│       └── README.md               # Instructions for optional piano.mp3 drop-in track
└── src/
    ├── main.tsx                    # Self-hosted @fontsource imports + React root mount
    ├── App.tsx                     # Scene orchestration (Welcome gate ↔ 6-section journey + Replay)
    ├── content.ts                  # Single source of truth for all English/Thai copy & 26.12.2026 date
    ├── index.css                   # Pink Luxury Editorial theme tokens, glass, buttons, animations
    ├── vite-env.d.ts               # Vite client types
    ├── hooks/
    │   ├── useBirthdayStatus.ts    # Live Asia/Bangkok countdown & phase detector (+ ?now= test param)
    │   ├── useMusic.ts             # Music context hook & typed status/source API
    │   └── useSvgId.ts             # Instance-unique SVG gradient ID helper
    ├── lib/
    │   ├── css.ts                  # Typed CSS custom property helper
    │   └── pianoSynth.ts           # Procedural Web Audio API piano synthesizer ("Little World")
    └── components/
        ├── MusicProvider.tsx       # Root audio controller (MP3 auto-detect + Web Audio synth fallback)
        ├── MusicPlayer.tsx         # Persistent floating glass music pill (Play/Pause, Volume, Equalizer)
        ├── WelcomeSection.tsx      # Page 01: Editorial welcome gate + live countdown
        ├── Countdown.tsx           # Real-time Bangkok countdown / birthday day banner
        ├── BirthdayHero.tsx        # Page 02: Happy Birthday hero & floral two-tier cake
        ├── BirthdayCake.tsx        # Page 03: Interactive Make a Wish & Blow the Candles scene
        ├── GiftBox.tsx             # Page 04: Interactive satin-bow gift box reveal
        ├── EnvelopeLetter.tsx      # Page 05: Wax-sealed envelope & accessible Thai letter modal
        ├── FinalSurprise.tsx       # Page 06: Grand editorial finale, confetti rain & Replay button
        ├── Confetti.tsx            # Self-cleaning high-DPI canvas confetti (burst & rain modes)
        ├── FloatingParticles.tsx   # Respectful ambient hearts, sparkles, pearls & falling petals
        └── decor/
            ├── Cake.tsx            # Bespoke two-tier SVG birthday cake, roses, pearls, candles & smoke
            ├── Editorial.tsx       # SectionLabel, LuxButton & scroll Reveal primitives
            ├── Pearl.tsx           # SVG pearls & draped PearlStrand
            ├── Ribbon.tsx          # Flowing satin SVG ribbon & BowArt
            ├── Rose.tsx            # Layered white, cream & blush SVG roses
            └── Sparkle.tsx         # Four-point sparkles & glossy hearts
```

---

## Local Setup & Commands · วิธีติดตั้งและรันบนเครื่อง

ต้องมี **Node.js 20+** และ **npm** ติดตั้งอยู่บนเครื่อง จากนั้นรันคำสั่งในโฟลเดอร์ `for-norn-chom/`:

```bash
# 1. เข้าไปยังโฟลเดอร์โปรเจกต์
cd for-norn-chom

# 2. ติดตั้ง dependencies
npm install

# 3. รันโหมดพัฒนา (Development Server — http://localhost:5173)
npm run dev

# 4. ตรวจสอบ TypeScript และ Build สำหรับ Production (สร้างโฟลเดอร์ dist/)
npm run build

# 5. ทดสอบรันไฟล์ Production Build บนเครื่อง
npm run preview
```

> **การแก้ไขข้อความคำอวยพร**: ข้อความภาษาไทยและภาษาอังกฤษทั้งหมดรวมอยู่ในไฟล์เดียวที่ `src/content.ts` สามารถเปิดแก้ไขได้ทันทีโดยไม่ต้องแก้โค้ดในแต่ละ Component

---

## Environment & Optional Configuration · การตั้งค่าเพิ่มเติม

- **ไม่ต้องใช้ไฟล์ `.env` หรือ API Keys ใดๆ (Zero Secrets Required)** — เว็บไซต์นี้ทำงานแบบ Static Client-Side 100% ปลอดภัยและพร้อม Deploy ทันทีโดยไม่ต้องตั้งค่า Environment Variables
- **การเปลี่ยนเพลงพื้นหลังเป็นไฟล์ MP3 ของตัวเอง (Optional Drop-in Audio)**:
  - ค่าเริ่มต้น (`"file": null` ใน `public/music/manifest.json`) จะบรรเลงเพลงเปียโนต้นฉบับผ่าน Web Audio API โดยอัตโนมัติแบบ Zero-404 บนทุก Static Host
  - หากต้องการใช้ไฟล์เพลง MP3 ของตนเอง เพียงนำไฟล์ชื่อ `piano.mp3` ไปวางไว้ที่ `public/music/piano.mp3` และแก้ไข `public/music/manifest.json` เป็น `{ "file": "piano.mp3" }` ระบบจะตรวจสอบไฟล์เสียงและสลับไปเล่นไฟล์ `piano.mp3` แบบวนลูปให้อัตโนมัติ
- **การจำลองเวลาเพื่อทดสอบสถานะก่อนถึงวันเกิด / วันเกิดจริง / หลังวันเกิด (`Asia/Bangkok`)**:
  - สามารถใส่ Query Parameter `?now=` (รูปแบบ ISO-8601 พร้อม Timezone `+07:00`) ต่อท้าย URL เพื่อทดสอบสถานะของ `Countdown` ได้ทุกช่วงเวลา:
    - **ก่อนวันเกิด (Countdown กำลังนับถอยหลัง)**:
      `http://localhost:5173/?now=2026-12-25T23:58:30%2B07:00`
    - **ตรงกับวันเกิด (`26 December 2026` — "Today is your day / วันนี้เป็นวันของน้องชมนะ")**:
      `http://localhost:5173/?now=2026-12-26T09:00:00%2B07:00`
    - **หลังผ่านวันเกิดไปแล้ว ("Birthday celebrated · 26.12.2026")**:
      `http://localhost:5173/?now=2026-12-27T12:00:00%2B07:00`

---

## Deploying to Vercel · วิธีนำขึ้นออนไลน์บน Vercel

โปรเจกต์มีไฟล์ `vercel.json` ตั้งค่าไว้พร้อมสำหรับการใช้งานแบบ Static Vite SPA เรียบร้อยแล้ว สามารถ Deploy ได้ 2 วิธี:

### วิธีที่ 1: Deploy ผ่าน GitHub Import บนหน้าเว็บ Vercel (แนะนำ)

1. Push โค้ดขึ้น GitHub Repository ของคุณ
2. เข้าไปที่ [vercel.com/new](https://vercel.com/new) แล้วเลือก **Import Git Repository**
3. ตั้งค่าโปรเจกต์ดังนี้:
   - **Root Directory**: `for-norn-chom` *(หาก Repository มีโฟลเดอร์ `for-norn-chom` เป็นโฟลเดอร์ย่อย; แต่หากอัปโหลดเฉพาะเนื้อหาข้างใน `for-norn-chom` เป็น root ของ repo ให้เว้นเป็น `./`)*
   - **Framework Preset**: `Vite`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
   - **Environment Variables**: *ไม่ต้องระบุ*
4. กด **Deploy** — รอประมาณ 30–60 วินาทีจะได้ลิงก์ HTTPS พร้อมส่งเป็นของขวัญวันเกิดให้น้องชมได้ทันที

### วิธีที่ 2: Deploy ผ่าน Vercel CLI จากเครื่องโดยตรง

```bash
cd for-norn-chom

# ทดสอบ Deploy แบบ Preview
npx vercel

# หรือ Deploy ขึ้น Production URL ทันที
npx vercel --prod
```
