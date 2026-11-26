#!/usr/bin/env python3
"""
Native macOS 9:16 Viral Reels/TikTok Video Renderer for "หาทำไปเรื่อย | thedailyfindz.ai"
Generates real playable 720x1280 (30 FPS, H.264 + AAC) MP4 videos for EP.1, EP.2, and EP.3:
- Step A: Synthesizes Thai voiceover via /usr/bin/say (-v Kanya), mixes 124 BPM tactical synth pulse,
  sub-bass hook impact, and transition whooshes, and encodes AAC .m4a via /usr/bin/afconvert.
- Step B: Renders 9:16 vertical H.264 frames with 4 dynamic camera cuts, creator header bar,
  tactical HUD specs, kinetic Thai subtitles, and bottom progress bar via Swift (AVFoundation/CoreGraphics/CoreText),
  saves composite preview posters (media/branding/ep0X_preview_frame.jpg), and muxes video + audio
  into media/outbox/ep0X_*.mp4.
"""

import json
import math
import os
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
BRANDING_DIR = BASE_DIR / "media" / "branding"
OUTBOX_DIR = BASE_DIR / "media" / "outbox"

EPISODES = [
    {
        "id": "ep01",
        "ep_badge": "EP.1 VIRAL SURVIVAL",
        "scene_image": str(BRANDING_DIR / "ep01_scene.jpg"),
        "avatar_image": str(BRANDING_DIR / "thedailyfindz_avatar.jpg"),
        "preview_image": str(BRANDING_DIR / "ep01_preview_frame.jpg"),
        "output_mp4": str(OUTBOX_DIR / "ep01_zombie_3am_solar_flashlight.mp4"),
        "narration": (
            "ถ้าจู่ๆ มีเสียงเตือนภัยซอมบี้บุกตอนตีสาม แล้วไฟดับทั้งตึก คุณมีเวลาสิบวินาที จะหยิบอะไร? "
            "คนส่วนใหญ่จะวิ่งไปหยิบมีดทำครัว แต่สายหาทำแบบเราต้องตัวนี้! "
            "กระบองไฟฉายฉุกเฉินพลังงานแสงอาทิตย์ พร้อมวิทยุหมุนมือในตัว "
            "เช็คข่าวตอนเน็ตล่ม และเป็นพาวเวอร์แบงก์ปั่นไฟชาร์จมือถือได้ตลอดชีพ! "
            "แถมมีหัวทุบกระจกเปิดทางหนีด้วย พิกัดปักไว้ให้ที่ลิงก์หน้าโปรไฟล์แล้วนะ!"
        ),
        "cuts": [
            {
                "tag": "🚨 HOOK 0-3 วิ • ซอมบี้บุกตี 3",
                "caption": "ถ้าซอมบี้บุกตอนตี 3 แล้วไฟดับทั้งตึก...\nคุณมีเวลา 10 วินาที จะหยิบอะไร?!",
                "accent": "#EF4444",
            },
            {
                "tag": "📦 ไอเทมลับ AMAZON • สายหาทำ",
                "caption": "คนส่วนใหญ่หยิบมีดทำครัว แต่เราต้องตัวนี้!\nกระบองไฟฉายโซลาร์เซลล์ + วิทยุหมุนมือฉุกเฉิน",
                "accent": "#F59E0B",
            },
            {
                "tag": "⚡ สเปกเอาชีวิตรอด 4-IN-1",
                "caption": "เช็คข่าวตอนเน็ตล่ม ปั่นไฟชาร์จมือถือได้ตลอดชีพ\nแถมมีหัวทังสเตนทุบกระจกเปิดทางหนี!",
                "accent": "#10B981",
            },
            {
                "tag": "🛒 พิกัดสินค้าหน้าโปรไฟล์",
                "caption": "รอดตายเพราะแกดเจ็ตมีอยู่จริง!\nพิกัดปักไว้ที่ลิงก์ Bio หน้าโปรไฟล์แล้วนะ ⬇️",
                "accent": "#10B981",
            },
        ],
        "specs": [
            "☀️ ชาร์จโซลาร์เซลล์ + มือหมุนปั่นไฟ 100%",
            "📻 วิทยุฉุกเฉิน AM/FM เช็คข่าวตอนเน็ตล่ม",
            "🔨 หัวทุบกระจกนิรภัย + ไซเรนขอความช่วยเหลือ",
        ],
        "product_title": "วิทยุฉุกเฉินโซลาร์เซลล์ + ไฟฉายมือหมุน",
    },
    {
        "id": "ep02",
        "ep_badge": "EP.2 WATER SURVIVAL",
        "scene_image": str(BRANDING_DIR / "ep02_scene.jpg"),
        "avatar_image": str(BRANDING_DIR / "thedailyfindz_avatar.jpg"),
        "preview_image": str(BRANDING_DIR / "ep02_preview_frame.jpg"),
        "output_mp4": str(OUTBOX_DIR / "ep02_lifestraw_canal_water_test.mp4"),
        "narration": (
            "ถ้าวันนึงน้ำประปาหยุดไหล แล้วเหลือแค่น้ำโคลนขุ่นๆ คุณจะกล้ากินไหม? "
            "นี่คือ ไลฟ์สตรอว์ หลอดกรองน้ำฉุกเฉิน มีเมมเบรนกรองแบคทีเรียได้เก้าสิบเก้าจุดเก้าเก้าเปอร์เซ็นต์ "
            "ไม่ต้องใช้ถ่าน ไม่ต้องต้ม แค่จุ่มลงไปดูดผ่านหลอด น้ำที่ได้ใสสะอาดระดับน้ำดื่ม! "
            "สายแคมป์ปิ้งหรือเตรียมรับวันสิ้นโลก ต้องมีติดกระเป๋าไว้ พิกัดอยู่ที่ลิงก์ไบโอหน้าช่องเลยครับ!"
        ),
        "cuts": [
            {
                "tag": "🚨 HOOK 0-3 วิ • น้ำประปาหยุดไหล",
                "caption": "ถ้าน้ำประปาหยุดไหล เหลือแค่น้ำคลองขุ่นๆ...\nคุณจะกล้าก้มลงไปดื่มไหม?!",
                "accent": "#EF4444",
            },
            {
                "tag": "💧 ไอเทมลับ AMAZON • LIFESTRAW",
                "caption": "นี่คือ LifeStraw หลอดกรองน้ำฉุกเฉิน!\nจุ่มดูดจากแหล่งน้ำธรรมชาติได้ทันที ไม่ต้องต้ม",
                "accent": "#0EA5E9",
            },
            {
                "tag": "⚡ สเปกเมมเบรนระดับห้องแล็บ",
                "caption": "กรองแบคทีเรีย & ปรสิต 99.999%\nหลอดเดียวกรองน้ำสะอาดได้ถึง 4,000 ลิตร!",
                "accent": "#10B981",
            },
            {
                "tag": "🛒 พิกัดสินค้าหน้าโปรไฟล์",
                "caption": "สายแคมป์ปิ้งหรือเตรียมรับวันสิ้นโลกต้องมี!\nจิ้มพิกัดที่ลิงก์ Bio หน้าโปรไฟล์เลยครับ ⬇️",
                "accent": "#10B981",
            },
        ],
        "specs": [
            "🦠 กรองแบคทีเรีย & ปรสิต 99.999%",
            "💧 กรองน้ำสะอาดได้สูงสุด 4,000 ลิตร",
            "🎒 น้ำหนักเบาเพียง 46 กรัม ไม่ต้องใช้ไฟฟ้า",
        ],
        "product_title": "หลอดกรองน้ำพกพา LifeStraw",
    },
    {
        "id": "ep03",
        "ep_badge": "EP.3 TACTICAL EDC",
        "scene_image": str(BRANDING_DIR / "ep03_scene.jpg"),
        "avatar_image": str(BRANDING_DIR / "thedailyfindz_avatar.jpg"),
        "preview_image": str(BRANDING_DIR / "ep03_preview_frame.jpg"),
        "output_mp4": str(OUTBOX_DIR / "ep03_tactical_pen_special_forces.mp4"),
        "narration": (
            "ปากกาแท่งละสองร้อย แต่ทำไมหน่วยรบพิเศษถึงพกกันทุกคน? "
            "อย่ามองว่านี่เป็นแค่ปากกาธรรมดา เพราะมันอาจช่วยชีวิตคุณได้ในเสี้ยววินาที! "
            "นี่คือ แทคติคอลเพน อะลูมิเนียมเกรดอากาศยาน เขียนลื่นปกติ "
            "แต่หัวอีกด้านเป็นทังสเตนคาร์ไบด์ ใช้ทุบกระจกรถยนต์เวลาฉุกเฉินได้ในทีเดียว! "
            "พกขึ้นเครื่องได้ แข็งแกร่งระดับยุทธวิธี จิ้มลิงก์หน้าโปรไฟล์ได้เลย!"
        ),
        "cuts": [
            {
                "tag": "🚨 HOOK 0-3 วิ • ความลับหน่วยรบพิเศษ",
                "caption": "ปากกาแท่งละ 200 บาท...\nแต่ทำไมหน่วยรบพิเศษถึงพกติดตัวทุกคน?!",
                "accent": "#EF4444",
            },
            {
                "tag": "🖋️ ไอเทมลับ EDC • TACTICAL PEN",
                "caption": "อย่ามองว่าเป็นแค่ปากกาธรรมดา!\nตัวบอดี้ผลิตจากอะลูมิเนียมเกรดอากาศยาน แข็งแกร่งสุดๆ",
                "accent": "#F59E0B",
            },
            {
                "tag": "⚡ หัวทังสเตนคาร์ไบด์ ทุบกระจกแตก!",
                "caption": "หัวอีกด้านเป็นทังสเตนคาร์ไบด์ความแข็งสูง\nใช้กระแทกกระจกรถยนต์หนีตายในเสี้ยววินาที!",
                "accent": "#10B981",
            },
            {
                "tag": "🛒 พิกัดสินค้าหน้าโปรไฟล์",
                "caption": "ราคาหลักร้อยแต่คุ้มครองชีวิตได้จริง!\nจิ้มพิกัดที่ลิงก์ Bio หน้าโปรไฟล์ได้เลย ⬇️",
                "accent": "#10B981",
            },
        ],
        "specs": [
            "✈️ อะลูมิเนียมเกรดอากาศยาน (Aircraft Grade)",
            "💥 หัวทังสเตนคาร์ไบด์ ทุบกระจกนิรภัยแตกในทีเดียว",
            "🖊️ เขียนลื่นจริง + พกติดตัวได้ทุกวัน (EDC)",
        ],
        "product_title": "ปากกา Tactical Pen เกรดอากาศยาน",
    },
]


def _generate_fallback_vo_wav(wav_path: Path, duration_sec: float = 18.0, sample_rate: int = 44100):
    total_frames = int(duration_sec * sample_rate)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        buf = bytearray()
        for i in range(total_frames):
            t = i / sample_rate
            env = 0.5 * (1.0 + math.sin(2.0 * math.pi * 2.5 * t))
            sig = int(4500 * env * math.sin(2.0 * math.pi * 220.0 * t))
            buf.extend(struct.pack("<hh", sig, sig))
        wf.writeframes(bytes(buf))


def synthesize_and_mix_audio(ep: dict, tmp_dir: Path) -> tuple[Path, float]:
    """
    Synthesizes Thai narration via /usr/bin/say -v Kanya, converts to 44.1kHz stereo WAV,
    mixes background synth pulse + sound effects, and encodes AAC .m4a.
    Returns (m4a_path, duration_seconds).
    """
    ep_id = ep["id"]
    aiff_path = tmp_dir / f"{ep_id}_vo.aiff"
    vo_wav_path = tmp_dir / f"{ep_id}_vo.wav"
    mixed_wav_path = tmp_dir / f"{ep_id}_mixed.wav"
    m4a_path = tmp_dir / f"{ep_id}_audio.m4a"

    say_ok = False
    if Path("/usr/bin/say").exists():
        try:
            subprocess.run(
                ["/usr/bin/say", "-v", "Kanya", "-r", "205", "-o", str(aiff_path), ep["narration"]],
                check=True,
                timeout=60,
            )
            subprocess.run(
                ["/usr/bin/afconvert", "-f", "WAVE", "-d", "LEI16@44100", "-c", "2", str(aiff_path), str(vo_wav_path)],
                check=True,
                timeout=60,
            )
            if vo_wav_path.exists() and vo_wav_path.stat().st_size > 88200:
                say_ok = True
        except Exception as exc:
            print(f"⚠️ [Audio] /usr/bin/say fallback triggered for {ep_id}: {exc}")

    if not say_ok:
        _generate_fallback_vo_wav(vo_wav_path, duration_sec=19.5)

    with wave.open(str(vo_wav_path), "rb") as wf:
        sample_rate = wf.getframerate()
        n_channels = wf.getnchannels()
        n_frames = wf.getnframes()
        raw_bytes = wf.readframes(n_frames)

    vo_samples = []
    step = 2 * n_channels
    for idx in range(0, len(raw_bytes), step):
        frame = raw_bytes[idx: idx + step]
        if len(frame) < step:
            break
        if n_channels >= 2:
            l_val, r_val = struct.unpack("<hh", frame[:4])
        else:
            (l_val,) = struct.unpack("<h", frame[:2])
            r_val = l_val
        vo_samples.append((l_val, r_val))

    tail_frames = int(0.8 * sample_rate)
    total_frames = len(vo_samples) + tail_frames
    duration_sec = total_frames / float(sample_rate)

    cut_times = [0.22 * duration_sec, 0.52 * duration_sec, 0.78 * duration_sec]
    bpm = 124.0
    beat_period = 60.0 / bpm

    mixed_buf = bytearray(total_frames * 4)
    two_pi = 2.0 * math.pi

    for i in range(total_frames):
        t = i / float(sample_rate)
        if i < len(vo_samples):
            vo_l, vo_r = vo_samples[i]
        else:
            vo_l, vo_r = 0, 0

        # Boost voiceover clarity slightly
        vo_l = int(vo_l * 1.18)
        vo_r = int(vo_r * 1.18)

        sfx = 0.0

        # 1. Opening sub-bass impact + alert chime (0.0s - 0.7s)
        if t < 0.7:
            decay = math.exp(-t * 4.5)
            freq_drop = 115.0 - 65.0 * (t / 0.7)
            sub_impact = math.sin(two_pi * freq_drop * t) * decay * 6500.0
            chime_env = math.exp(-max(0.0, t - 0.08) * 9.0) if t >= 0.08 else 0.0
            chime = math.sin(two_pi * 880.0 * t) * chime_env * 3200.0
            sfx += sub_impact + chime

        # 2. Dark 124 BPM synthwave/tactical pulse beat (~18% amplitude)
        beat_phase = (t % beat_period) / beat_period
        kick_env = math.exp(-beat_phase * 7.5)
        kick_freq = 92.0 - 42.0 * min(1.0, beat_phase * 3.0)
        kick = math.sin(two_pi * kick_freq * (t % beat_period)) * kick_env * 2800.0

        # Off-beat cyberpunk bass drone
        bass_freq = 110.0 if int(t / (beat_period * 4)) % 2 == 0 else 98.0
        bass_pulse = (0.5 + 0.5 * math.sin(two_pi * (t / (beat_period * 0.5))))
        bass = math.sin(two_pi * bass_freq * t) * bass_pulse * 1250.0

        # Hi-hat tick on half-beats
        sub_beat = (t + beat_period * 0.5) % beat_period
        hat = 0.0
        if sub_beat < 0.035:
            hat_env = math.exp(-sub_beat * 95.0)
            hat = math.sin(two_pi * 5200.0 * t + math.sin(two_pi * 1730.0 * t) * 4.0) * hat_env * 900.0

        sfx += kick + bass + hat

        # 3. Scene transition whoosh clicks at 22%, 52%, 78%
        for ct in cut_times:
            dt = t - ct
            if 0.0 <= dt < 0.28:
                w_env = math.sin((dt / 0.28) * math.pi)
                sweep_freq = 280.0 + 950.0 * (dt / 0.28)
                sfx += math.sin(two_pi * sweep_freq * dt) * w_env * 3400.0

        out_l = max(-32760, min(32760, int(vo_l + sfx)))
        out_r = max(-32760, min(32760, int(vo_r + sfx)))
        struct.pack_into("<hh", mixed_buf, i * 4, out_l, out_r)

    with wave.open(str(mixed_wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(bytes(mixed_buf))

    subprocess.run(
        [
            "/usr/bin/afconvert",
            "-f", "m4af",
            "-d", "aac",
            "-b", "128000",
            str(mixed_wav_path),
            str(m4a_path),
        ],
        check=True,
        timeout=60,
    )
    return m4a_path, duration_sec


SWIFT_RENDERER_SOURCE = r"""
import Foundation
import AVFoundation
import CoreGraphics
import CoreText
import AppKit

struct CutSpec: Codable {
    let tag: String
    let caption: String
    let accent: String
}

struct EpisodeJob: Codable {
    let id: String
    let ep_badge: String
    let scene_image: String
    let avatar_image: String
    let preview_image: String
    let output_mp4: String
    let audio_m4a: String
    let duration: Double
    let cuts: [CutSpec]
    let specs: [String]
    let product_title: String
}

func hexColor(_ hex: String, alpha: CGFloat = 1.0) -> CGColor {
    var s = hex.trimmingCharacters(in: .whitespacesAndNewlines).uppercased()
    if s.hasPrefix("#") { s.removeFirst() }
    var rgb: UInt64 = 0
    Scanner(string: s).scanHexInt64(&rgb)
    let r = CGFloat((rgb >> 16) & 0xFF) / 255.0
    let g = CGFloat((rgb >> 8) & 0xFF) / 255.0
    let b = CGFloat(rgb & 0xFF) / 255.0
    return CGColor(srgbRed: r, green: g, blue: b, alpha: alpha)
}

func loadCGImage(_ path: String) -> CGImage? {
    let url = URL(fileURLWithPath: path)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil) else { return nil }
    return CGImageSourceCreateImageAtIndex(src, 0, nil)
}

func savePreviewJPEG(_ cgImage: CGImage, to path: String) {
    let rep = NSBitmapImageRep(cgImage: cgImage)
    guard let data = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.92]) else { return }
    try? data.write(to: URL(fileURLWithPath: path))
}

func drawText(_ ctx: CGContext, text: String, rect: CGRect, fontName: String, fontSize: CGFloat, color: NSColor, alignment: NSTextAlignment = .left) {
    NSGraphicsContext.saveGraphicsState()
    let nsCtx = NSGraphicsContext(cgContext: ctx, flipped: false)
    NSGraphicsContext.current = nsCtx

    let font = NSFont(name: fontName, size: fontSize) ?? NSFont.boldSystemFont(ofSize: fontSize)
    let para = NSMutableParagraphStyle()
    para.alignment = alignment
    para.lineBreakMode = .byWordWrapping
    para.lineSpacing = 4.0

    let shadow = NSShadow()
    shadow.shadowColor = NSColor.black.withAlphaComponent(0.75)
    shadow.shadowOffset = NSSize(width: 0, height: -2)
    shadow.shadowBlurRadius = 4.0

    let attrs: [NSAttributedString.Key: Any] = [
        .font: font,
        .foregroundColor: color,
        .paragraphStyle: para,
        .shadow: shadow
    ]
    let attrStr = NSAttributedString(string: text, attributes: attrs)
    attrStr.draw(with: rect, options: [.usesLineFragmentOrigin, .usesFontLeading])
    NSGraphicsContext.restoreGraphicsState()
}

func drawRoundedRect(_ ctx: CGContext, rect: CGRect, radius: CGFloat, fill: CGColor, stroke: CGColor? = nil, lineWidth: CGFloat = 2.0) {
    let path = CGPath(roundedRect: rect, cornerWidth: radius, cornerHeight: radius, transform: nil)
    ctx.saveGState()
    ctx.addPath(path)
    ctx.setFillColor(fill)
    ctx.fillPath()
    if let sc = stroke {
        ctx.addPath(path)
        ctx.setStrokeColor(sc)
        ctx.setLineWidth(lineWidth)
        ctx.strokePath()
    }
    ctx.restoreGState()
}

func renderFrame(
    ctx: CGContext,
    width: CGFloat,
    height: CGFloat,
    t: Double,
    duration: Double,
    job: EpisodeJob,
    sceneImg: CGImage?,
    avatarImg: CGImage?
) {
    let progress = max(0.0, min(1.0, t / max(duration, 0.1)))
    ctx.setFillColor(hexColor("#070B14"))
    ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))

    // Determine camera cut (0: 0-22%, 1: 22-52%, 2: 52-78%, 3: 78-100%)
    var cutIdx = 0
    var localP = 0.0
    var zoom: CGFloat = 1.0
    var panX: CGFloat = 0.0
    var panY: CGFloat = 0.0

    if progress < 0.22 {
        cutIdx = 0
        localP = progress / 0.22
        zoom = CGFloat(1.0 + 0.14 * localP)
        panY = CGFloat(18.0 * localP)
    } else if progress < 0.52 {
        cutIdx = 1
        localP = (progress - 0.22) / 0.30
        zoom = CGFloat(1.12 + 0.12 * localP)
        panX = CGFloat(-16.0 + 32.0 * localP)
        panY = CGFloat(-14.0 * localP)
    } else if progress < 0.78 {
        cutIdx = 2
        localP = (progress - 0.52) / 0.26
        zoom = CGFloat(1.20 + 0.08 * localP)
        panX = CGFloat(12.0 * (1.0 - localP))
        panY = CGFloat(-22.0 * localP)
    } else {
        cutIdx = 3
        localP = (progress - 0.78) / 0.22
        zoom = CGFloat(1.18 - 0.13 * localP)
        panY = 0.0
    }

    // 1. Draw 9:16 Scene Image with Ken Burns Zoom/Pan
    if let img = sceneImg {
        ctx.saveGState()
        let imgW = CGFloat(img.width)
        let imgH = CGFloat(img.height)
        let baseScale = max(width / imgW, height / imgH) * zoom
        let drawW = imgW * baseScale
        let drawH = imgH * baseScale
        let drawX = (width - drawW) * 0.5 + panX
        let drawY = (height - drawH) * 0.5 + panY
        ctx.draw(img, in: CGRect(x: drawX, y: drawY, width: drawW, height: drawH))
        ctx.restoreGState()
    }

    // Cinematic top & bottom dark gradient vignettes for text readability
    let colorSpace = CGColorSpaceCreateDeviceRGB()
    if let grad = CGGradient(
        colorsSpace: colorSpace,
        colors: [
            CGColor(srgbRed: 0.02, green: 0.04, blue: 0.08, alpha: 0.85),
            CGColor(srgbRed: 0.02, green: 0.04, blue: 0.08, alpha: 0.10),
            CGColor(srgbRed: 0.02, green: 0.04, blue: 0.08, alpha: 0.90)
        ] as CFArray,
        locations: [0.0, 0.52, 1.0]
    ) {
        ctx.drawLinearGradient(
            grad,
            start: CGPoint(x: width * 0.5, y: height),
            end: CGPoint(x: width * 0.5, y: 0),
            options: []
        )
    }

    // Cut 1 Emergency Hook Flashing Red Glow
    if cutIdx == 0 {
        let pulse = CGFloat(0.35 + 0.35 * sin(t * 14.0))
        let borderRect = CGRect(x: 6, y: 6, width: width - 12, height: height - 12)
        drawRoundedRect(ctx, rect: borderRect, radius: 22, fill: CGColor(srgbRed: 0, green: 0, blue: 0, alpha: 0), stroke: hexColor("#EF4444", alpha: pulse), lineWidth: 8.0)
    }

    // 2. Top Creator Header Bar (y = 1160..1234)
    let headerRect = CGRect(x: 28, y: 1162, width: width - 56, height: 72)
    drawRoundedRect(
        ctx,
        rect: headerRect,
        radius: 36,
        fill: hexColor("#0B111E", alpha: 0.84),
        stroke: hexColor("#F59E0B", alpha: 0.55),
        lineWidth: 2.0
    )

    if let av = avatarImg {
        let avRect = CGRect(x: 40, y: 1172, width: 52, height: 52)
        ctx.saveGState()
        ctx.addEllipse(in: avRect)
        ctx.clip()
        ctx.draw(av, in: avRect)
        ctx.restoreGState()
        ctx.saveGState()
        ctx.setStrokeColor(hexColor("#F59E0B"))
        ctx.setLineWidth(2.5)
        ctx.strokeEllipse(in: avRect)
        ctx.restoreGState()
    }

    drawText(
        ctx,
        text: "@thedailyfindz.ai • หาทำไปเรื่อย",
        rect: CGRect(x: 104, y: 1194, width: 360, height: 30),
        fontName: "Thonburi-Bold",
        fontSize: 20,
        color: NSColor.white
    )
    drawText(
        ctx,
        text: "Amazon & Survival Gadget Lab",
        rect: CGRect(x: 104, y: 1170, width: 340, height: 24),
        fontName: "Thonburi",
        fontSize: 15,
        color: NSColor(calibratedRed: 0.75, green: 0.82, blue: 0.92, alpha: 1.0)
    )

    // Episode badge pill on top-right
    let badgeRect = CGRect(x: width - 252, y: 1178, width: 210, height: 40)
    drawRoundedRect(ctx, rect: badgeRect, radius: 20, fill: hexColor("#EF4444", alpha: 0.92))
    drawText(
        ctx,
        text: job.ep_badge,
        rect: CGRect(x: width - 246, y: 1185, width: 198, height: 26),
        fontName: "Thonburi-Bold",
        fontSize: 15,
        color: NSColor.white,
        alignment: .center
    )

    // 3. Cut 3 (52% - 78%): Tactical HUD Spec Pills
    if cutIdx == 2 {
        for (idx, specText) in job.specs.enumerated() {
            let threshold = Double(idx) * 0.22
            if localP >= threshold {
                let pillY = CGFloat(980 - idx * 78)
                let pillRect = CGRect(x: 38, y: pillY, width: width - 76, height: 64)
                drawRoundedRect(
                    ctx,
                    rect: pillRect,
                    radius: 18,
                    fill: hexColor("#0A1324", alpha: 0.88),
                    stroke: hexColor("#10B981", alpha: 0.90),
                    lineWidth: 2.5
                )
                drawText(
                    ctx,
                    text: specText,
                    rect: CGRect(x: 58, y: pillY + 14, width: width - 116, height: 36),
                    fontName: "Thonburi-Bold",
                    fontSize: 22,
                    color: NSColor(calibratedRed: 0.65, green: 0.98, blue: 0.83, alpha: 1.0)
                )
            }
        }
    }

    // 4. Cut 4 (78% - 100%): Affiliate CTA Finale Card
    if cutIdx == 3 {
        ctx.saveGState()
        ctx.setFillColor(hexColor("#050914", alpha: 0.62))
        ctx.fill(CGRect(x: 0, y: 380, width: width, height: 760))
        ctx.restoreGState()

        let ctaCard = CGRect(x: 44, y: 540, width: width - 88, height: 480)
        drawRoundedRect(
            ctx,
            rect: ctaCard,
            radius: 28,
            fill: hexColor("#0F172A", alpha: 0.94),
            stroke: hexColor("#10B981", alpha: 0.95),
            lineWidth: 3.5
        )

        if let av = avatarImg {
            let avBig = CGRect(x: (width - 130) * 0.5, y: 860, width: 130, height: 130)
            ctx.saveGState()
            ctx.addEllipse(in: avBig)
            ctx.clip()
            ctx.draw(av, in: avBig)
            ctx.restoreGState()
            ctx.saveGState()
            ctx.setStrokeColor(hexColor("#F59E0B"))
            ctx.setLineWidth(4.0)
            ctx.strokeEllipse(in: avBig)
            ctx.restoreGState()
        }

        drawText(
            ctx,
            text: job.product_title,
            rect: CGRect(x: 68, y: 780, width: width - 136, height: 64),
            fontName: "Thonburi-Bold",
            fontSize: 26,
            color: NSColor.white,
            alignment: .center
        )
        drawText(
            ctx,
            text: "คัดของเจ๋ง • รีวิวไอเทมรอดตาย • ปักตะกร้าพร้อมส่ง",
            rect: CGRect(x: 68, y: 734, width: width - 136, height: 36),
            fontName: "Thonburi",
            fontSize: 19,
            color: NSColor(calibratedRed: 0.98, green: 0.82, blue: 0.35, alpha: 1.0),
            alignment: .center
        )

        let btnRect = CGRect(x: 76, y: 590, width: width - 152, height: 84)
        drawRoundedRect(
            ctx,
            rect: btnRect,
            radius: 42,
            fill: hexColor("#10B981", alpha: 0.96),
            stroke: hexColor("#A7F3D0", alpha: 1.0),
            lineWidth: 2.5
        )
        drawText(
            ctx,
            text: "🛒 พิกัดสินค้าที่ลิงก์หน้าโปรไฟล์ ⬇️",
            rect: CGRect(x: 86, y: 612, width: width - 172, height: 42),
            fontName: "Thonburi-Bold",
            fontSize: 25,
            color: NSColor.white,
            alignment: .center
        )
    }

    // 5. Kinetic Thai Subtitles Card (Lower Third y = 110..360)
    let activeCut = job.cuts[min(cutIdx, job.cuts.count - 1)]
    let subCard = CGRect(x: 28, y: 112, width: width - 56, height: 235)
    drawRoundedRect(
        ctx,
        rect: subCard,
        radius: 24,
        fill: hexColor("#0A0E17", alpha: 0.90),
        stroke: hexColor(activeCut.accent, alpha: 0.95),
        lineWidth: 3.5
    )

    // Segment Tag Pill inside top of subtitle card
    let tagPill = CGRect(x: 48, y: 288, width: width - 96, height: 42)
    drawRoundedRect(
        ctx,
        rect: tagPill,
        radius: 14,
        fill: hexColor(activeCut.accent, alpha: 0.24),
        stroke: hexColor(activeCut.accent, alpha: 0.85),
        lineWidth: 1.5
    )
    drawText(
        ctx,
        text: activeCut.tag,
        rect: CGRect(x: 62, y: 294, width: width - 124, height: 30),
        fontName: "Thonburi-Bold",
        fontSize: 19,
        color: NSColor(calibratedRed: 1.0, green: 0.92, blue: 0.55, alpha: 1.0),
        alignment: .left
    )

    // Main Thai Caption Lines
    drawText(
        ctx,
        text: activeCut.caption,
        rect: CGRect(x: 48, y: 132, width: width - 96, height: 144),
        fontName: "Thonburi-Bold",
        fontSize: 28,
        color: NSColor.white,
        alignment: .left
    )

    // Footer watermark bar above progress bar
    drawText(
        ctx,
        text: "🎬 หาทำไปเรื่อย | @thedailyfindz • YouTube / IG / FB / TikTok",
        rect: CGRect(x: 36, y: 42, width: width - 72, height: 32),
        fontName: "Thonburi-Bold",
        fontSize: 17,
        color: NSColor(calibratedRed: 0.82, green: 0.88, blue: 0.96, alpha: 0.92),
        alignment: .center
    )

    // 6. Bottom TikTok/Reels Neon Progress Bar (y = 0..10)
    ctx.setFillColor(hexColor("#1E293B", alpha: 0.85))
    ctx.fill(CGRect(x: 0, y: 0, width: width, height: 10))
    ctx.setFillColor(hexColor(activeCut.accent, alpha: 1.0))
    ctx.fill(CGRect(x: 0, y: 0, width: width * CGFloat(progress), height: 10))
}

func renderSilentVideo(job: EpisodeJob, tempVideoURL: URL) throws {
    try? FileManager.default.removeItem(at: tempVideoURL)
    let writer = try AVAssetWriter(outputURL: tempVideoURL, fileType: .mp4)
    let width = 720
    let height = 1280
    let settings: [String: Any] = [
        AVVideoCodecKey: AVVideoCodecType.h264,
        AVVideoWidthKey: width,
        AVVideoHeightKey: height,
        AVVideoCompressionPropertiesKey: [
            AVVideoAverageBitRateKey: 2_800_000,
            AVVideoProfileLevelKey: AVVideoProfileLevelH264HighAutoLevel
        ]
    ]
    let input = AVAssetWriterInput(mediaType: .video, outputSettings: settings)
    input.expectsMediaDataInRealTime = false

    let attrs: [String: Any] = [
        kCVPixelBufferPixelFormatTypeKey as String: Int(kCVPixelFormatType_32BGRA),
        kCVPixelBufferWidthKey as String: width,
        kCVPixelBufferHeightKey as String: height,
        kCVPixelBufferCGImageCompatibilityKey as String: true,
        kCVPixelBufferCGBitmapContextCompatibilityKey as String: true
    ]
    let adaptor = AVAssetWriterInputPixelBufferAdaptor(assetWriterInput: input, sourcePixelBufferAttributes: attrs)
    writer.add(input)
    writer.startWriting()
    writer.startSession(atSourceTime: .zero)

    let sceneImg = loadCGImage(job.scene_image)
    let avatarImg = loadCGImage(job.avatar_image)

    let fps: Int32 = 30
    let totalFrames = Int(job.duration * Double(fps))
    let previewFrameIndex = Int(Double(totalFrames) * 0.60)
    var savedPreview = false
    let colorSpace = CGColorSpaceCreateDeviceRGB()
    let bitmapInfo = CGImageAlphaInfo.premultipliedFirst.rawValue | CGBitmapInfo.byteOrder32Little.rawValue

    for frameIdx in 0..<totalFrames {
        autoreleasepool {
            while !input.isReadyForMoreMediaData {
                Thread.sleep(forTimeInterval: 0.002)
            }
            var pbOut: CVPixelBuffer?
            if let pool = adaptor.pixelBufferPool {
                CVPixelBufferPoolCreatePixelBuffer(nil, pool, &pbOut)
            } else {
                CVPixelBufferCreate(nil, width, height, kCVPixelFormatType_32BGRA, attrs as CFDictionary, &pbOut)
            }
            guard let pixelBuffer = pbOut else { return }

            CVPixelBufferLockBaseAddress(pixelBuffer, [])
            if let baseAddr = CVPixelBufferGetBaseAddress(pixelBuffer) {
                let bytesPerRow = CVPixelBufferGetBytesPerRow(pixelBuffer)
                if let ctx = CGContext(
                    data: baseAddr,
                    width: width,
                    height: height,
                    bitsPerComponent: 8,
                    bytesPerRow: bytesPerRow,
                    space: colorSpace,
                    bitmapInfo: bitmapInfo
                ) {
                    let t = Double(frameIdx) / Double(fps)
                    renderFrame(
                        ctx: ctx,
                        width: CGFloat(width),
                        height: CGFloat(height),
                        t: t,
                        duration: job.duration,
                        job: job,
                        sceneImg: sceneImg,
                        avatarImg: avatarImg
                    )
                    if !savedPreview && frameIdx >= previewFrameIndex {
                        if let cgSnap = ctx.makeImage() {
                            savePreviewJPEG(cgSnap, to: job.preview_image)
                            savedPreview = true
                        }
                    }
                }
            }
            CVPixelBufferUnlockBaseAddress(pixelBuffer, [])
            let pts = CMTime(value: CMTimeValue(frameIdx), timescale: fps)
            adaptor.append(pixelBuffer, withPresentationTime: pts)
        }
    }

    input.markAsFinished()
    let sem = DispatchSemaphore(value: 0)
    writer.finishWriting { sem.signal() }
    sem.wait()
}

func muxVideoAndAudio(videoURL: URL, audioURL: URL, outputURL: URL, duration: Double) throws {
    try? FileManager.default.removeItem(at: outputURL)
    let comp = AVMutableComposition()
    let vAsset = AVURLAsset(url: videoURL)
    let aAsset = AVURLAsset(url: audioURL)
    let durTime = CMTime(seconds: duration, preferredTimescale: 600)

    if let vTrack = vAsset.tracks(withMediaType: .video).first,
       let compV = comp.addMutableTrack(withMediaType: .video, preferredTrackID: kCMPersistentTrackID_Invalid) {
        let range = CMTimeRange(start: .zero, duration: min(vAsset.duration, durTime))
        try compV.insertTimeRange(range, of: vTrack, at: .zero)
    }

    if let aTrack = aAsset.tracks(withMediaType: .audio).first,
       let compA = comp.addMutableTrack(withMediaType: .audio, preferredTrackID: kCMPersistentTrackID_Invalid) {
        let range = CMTimeRange(start: .zero, duration: min(aAsset.duration, durTime))
        try compA.insertTimeRange(range, of: aTrack, at: .zero)
    }

    guard let exporter = AVAssetExportSession(asset: comp, presetName: AVAssetExportPresetHighestQuality) else {
        throw NSError(domain: "ViralRenderer", code: 2, userInfo: [NSLocalizedDescriptionKey: "Failed to create export session"])
    }
    exporter.outputURL = outputURL
    exporter.outputFileType = .mp4
    exporter.shouldOptimizeForNetworkUse = true

    let sem = DispatchSemaphore(value: 0)
    exporter.exportAsynchronously { sem.signal() }
    sem.wait()

    if exporter.status != .completed {
        throw exporter.error ?? NSError(domain: "ViralRenderer", code: 3, userInfo: [NSLocalizedDescriptionKey: "Export failed"])
    }
}

let args = CommandLine.arguments
guard args.count >= 2 else {
    fputs("Usage: viral_renderer <jobs.json>\n", stderr)
    exit(1)
}
let jsonURL = URL(fileURLWithPath: args[1])
let data = try Data(contentsOf: jsonURL)
let jobs = try JSONDecoder().decode([EpisodeJob].self, from: data)

for job in jobs {
    print("🎬 [Swift] Rendering 9:16 H.264 video for \(job.id) (\(String(format: "%.1f", job.duration))s @ 30fps)...")
    let tempVideoURL = URL(fileURLWithPath: job.output_mp4 + ".silent.mp4")
    let audioURL = URL(fileURLWithPath: job.audio_m4a)
    let outURL = URL(fileURLWithPath: job.output_mp4)
    try renderSilentVideo(job: job, tempVideoURL: tempVideoURL)
    try muxVideoAndAudio(videoURL: tempVideoURL, audioURL: audioURL, outputURL: outURL, duration: job.duration)
    try? FileManager.default.removeItem(at: tempVideoURL)
    print("✅ [Swift] Completed \(job.output_mp4)")
}
"""


def render_all_episodes():
    BRANDING_DIR.mkdir(parents=True, exist_ok=True)
    OUTBOX_DIR.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="viral_render_", dir="/tmp") as tmp:
        tmp_dir = Path(tmp)
        jobs = []
        for ep in EPISODES:
            print(f"🎙️ [Audio] Synthesizing Thai TTS (Kanya) + 124 BPM synthwave mix for {ep['id']}...")
            m4a_path, duration = synthesize_and_mix_audio(ep, tmp_dir)
            print(f"   -> Audio ready: {m4a_path.name} ({duration:.2f}s)")
            jobs.append({
                "id": ep["id"],
                "ep_badge": ep["ep_badge"],
                "scene_image": ep["scene_image"],
                "avatar_image": ep["avatar_image"],
                "preview_image": ep["preview_image"],
                "output_mp4": ep["output_mp4"],
                "audio_m4a": str(m4a_path),
                "duration": round(duration, 2),
                "cuts": ep["cuts"],
                "specs": ep["specs"],
                "product_title": ep["product_title"],
            })

        jobs_json_path = tmp_dir / "jobs.json"
        jobs_json_path.write_text(json.dumps(jobs, ensure_ascii=False, indent=2), encoding="utf-8")

        swift_src_path = tmp_dir / "viral_renderer.swift"
        swift_bin_path = tmp_dir / "viral_renderer_bin"
        mod_cache_dir = tmp_dir / "module_cache"
        mod_cache_dir.mkdir(parents=True, exist_ok=True)
        swift_src_path.write_text(SWIFT_RENDERER_SOURCE, encoding="utf-8")

        print("⚙️ [Swift] Compiling AVFoundation 9:16 video renderer...")
        subprocess.run(
            [
                "/usr/bin/swiftc",
                "-O",
                "-module-cache-path",
                str(mod_cache_dir),
                str(swift_src_path),
                "-o",
                str(swift_bin_path),
            ],
            check=True,
            timeout=120,
        )

        subprocess.run(
            [str(swift_bin_path), str(jobs_json_path)],
            check=True,
            timeout=300,
        )

    print("\n" + "=" * 68)
    print("🚀 VIRAL 9:16 REELS/TIKTOK RENDER SUMMARY")
    print("=" * 68)
    for ep in EPISODES:
        mp4_p = Path(ep["output_mp4"])
        prev_p = Path(ep["preview_image"])
        mp4_kb = mp4_p.stat().st_size / 1024.0 if mp4_p.exists() else 0.0
        prev_kb = prev_p.stat().st_size / 1024.0 if prev_p.exists() else 0.0
        print(f"• {ep['id'].upper()}: {mp4_p.name} ({mp4_kb:,.1f} KB) | Poster: {prev_p.name} ({prev_kb:,.1f} KB)")
    print("=" * 68)


if __name__ == "__main__":
    render_all_episodes()
