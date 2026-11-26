#!/usr/bin/env python3
"""
Native macOS 9:16 Viral Reels/TikTok Video Renderer for "หาทำไปเรื่อย | thedailyfindz.ai"
Generates real playable 720x1280 (30 FPS, H.264 + AAC) MP4 videos for EP.1, EP.2, and EP.3:
- Human-Crafted Creator Edit Style (CapCut / TikTok Native Typography):
  * EP.1 uses 5 real handheld B-roll shots (Blackout POV -> Balcony -> Hand Crank -> USB Phone Charge -> LED Flashlight Beam)
  * Subtle natural handheld camera drift/scale (1.02 -> 1.08), clean cuts between shots
  * Clean CapCut white top hook pill during the opening hook (0% - 36%)
  * 9 rapid pop-in conversational spoken subtitle pills at lower third with zero robotic HUD boxes
  * Natural conversational Thai voiceover (Kanya @ -r 192 with comma breathing pauses) over a warm ~10% lo-fi ambient pulse and soft cut clicks.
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
        "speech_rate": 192,
        "preview_progress": 0.42,
        "top_hook_pill": "ไฟดับทั้งตึกตอนตี 3... มีเวลา 10 วิ หยิบอะไร? 🔦",
        "top_hook_end": 0.36,
        "scene_image": str(BRANDING_DIR / "ep01_shot3_crank.jpg"),
        "avatar_image": str(BRANDING_DIR / "thedailyfindz_avatar.jpg"),
        "preview_image": str(BRANDING_DIR / "ep01_preview_frame.jpg"),
        "output_mp4": str(OUTBOX_DIR / "ep01_zombie_3am_solar_flashlight.mp4"),
        "narration": (
            "ลองคิดดูนะ, ถ้าตีสามคืนนี้ไฟดับทั้งตึก, เน็ตล่ม, มือถือแบตเหลือสองเปอร์เซ็นต์, จะทำยังไง? "
            "ส่วนใหญ่คว้ามือถือ, แต่แบตหมดคือจบเลยนะ. "
            "ไปเจอตัวนี้มา, วิทยุไฟฉายปั่นไฟฉุกเฉิน. "
            "ไม่ต้องง้อปลั๊กเลย, แค่กางก้านนี้ออกมาหมุนปั่นไฟ, หรือวางรับแสงอาทิตย์, ชาร์จไฟเก็บไว้ใช้ได้ตลอด. "
            "เสียบสายชาร์จมือถือได้จริง, แถมรับคลื่นวิทยุตอนเน็ตล่มได้ด้วย. "
            "ไฟฉายสว่างทะลุทางเดินมืดๆ, มีติดห้องไว้อุ่นใจมาก. "
            "ไฟดับคืนเดียวก็คุ้มแล้ว, พิกัดแปะไว้ให้ที่หน้าโปรไฟล์นะ"
        ),
        "shots": [
            {
                "image": str(BRANDING_DIR / "ep01_shot1_blackout.jpg"),
                "start": 0.00,
                "end": 0.18,
                "zoom_start": 1.02,
                "zoom_end": 1.07,
                "pan_x": 8.0,
                "pan_y": 10.0,
            },
            {
                "image": str(BRANDING_DIR / "ep01_shot2_balcony.jpg"),
                "start": 0.18,
                "end": 0.36,
                "zoom_start": 1.03,
                "zoom_end": 1.08,
                "pan_x": -10.0,
                "pan_y": 6.0,
            },
            {
                "image": str(BRANDING_DIR / "ep01_shot3_crank.jpg"),
                "start": 0.36,
                "end": 0.58,
                "zoom_start": 1.02,
                "zoom_end": 1.08,
                "pan_x": 6.0,
                "pan_y": -8.0,
            },
            {
                "image": str(BRANDING_DIR / "ep01_shot4_charge.jpg"),
                "start": 0.58,
                "end": 0.80,
                "zoom_start": 1.03,
                "zoom_end": 1.07,
                "pan_x": -8.0,
                "pan_y": -6.0,
            },
            {
                "image": str(BRANDING_DIR / "ep01_shot5_beam.jpg"),
                "start": 0.80,
                "end": 1.00,
                "zoom_start": 1.02,
                "zoom_end": 1.08,
                "pan_x": 0.0,
                "pan_y": 10.0,
            },
        ],
        "subtitles": [
            {"start": 0.00, "end": 0.10, "text": "ลองคิดดูนะ... ถ้าตี 3 คืนนี้ไฟดับทั้งตึก", "highlight": False},
            {"start": 0.10, "end": 0.18, "text": "เน็ตล่ม มือถือแบตเหลือ 2%... จะทำยังไง?", "highlight": True},
            {"start": 0.18, "end": 0.27, "text": "ส่วนใหญ่คว้ามือถือ แต่แบตหมดคือจบเลยนะ", "highlight": False},
            {"start": 0.27, "end": 0.36, "text": "ไปเจอตัวนี้มา... วิทยุไฟฉายปั่นไฟฉุกเฉิน", "highlight": True},
            {"start": 0.36, "end": 0.47, "text": "ไม่ต้องง้อปลั๊ก แค่กางก้านนี้ออกมาหมุนปั่นไฟ", "highlight": False},
            {"start": 0.47, "end": 0.58, "text": "หรือวางรับแสงอาทิตย์ ชาร์จไฟเก็บไว้ใช้ได้ตลอด", "highlight": False},
            {"start": 0.58, "end": 0.70, "text": "เสียบสายชาร์จมือถือได้จริง + ฟังวิทยุตอนเน็ตล่ม", "highlight": True},
            {"start": 0.70, "end": 0.85, "text": "ไฟฉายสว่างทะลุทางเดินมืดๆ มีติดห้องไว้อุ่นใจมาก", "highlight": False},
            {"start": 0.85, "end": 1.00, "text": "ไฟดับคืนเดียวก็คุ้มแล้ว พิกัดแปะไว้หน้าโปรไฟล์นะ 👇", "highlight": True},
        ],
    },
    {
        "id": "ep02",
        "speech_rate": 192,
        "preview_progress": 0.45,
        "top_hook_pill": "น้ำประปาไม่ไหล เหลือแค่น้ำขุ่นๆ กล้าดื่มไหม? 💧",
        "top_hook_end": 0.35,
        "scene_image": str(BRANDING_DIR / "ep02_scene.jpg"),
        "avatar_image": str(BRANDING_DIR / "thedailyfindz_avatar.jpg"),
        "preview_image": str(BRANDING_DIR / "ep02_preview_frame.jpg"),
        "output_mp4": str(OUTBOX_DIR / "ep02_lifestraw_canal_water_test.mp4"),
        "narration": (
            "ถ้าวันนึงน้ำประปาที่บ้านหยุดไหล, แล้วเหลือแค่น้ำขุ่นๆ, คุณจะกล้ากินไหม? "
            "อันนี้คือ ไลฟ์สตรอว์, หลอดกรองน้ำฉุกเฉินที่สายเดินป่าพกกัน. "
            "ข้างในมีเมมเบรนละเอียดมาก, กรองแบคทีเรียได้เก้าสิบเก้าจุดเก้าเก้าเปอร์เซ็นต์เลย. "
            "ไม่ต้องใช้ถ่าน, ไม่ต้องต้ม, แค่จุ่มลงไปดูดผ่านหลอด, น้ำที่ได้คือสะอาดดื่มได้ทันที. "
            "ใครชอบแคมป์ปิ้งหรืออยากมีติดกระเป๋าฉุกเฉินไว้สักอัน, พิกัดอยู่ที่หน้าโปรไฟล์เลยครับ"
        ),
        "shots": [
            {
                "image": str(BRANDING_DIR / "ep02_scene.jpg"),
                "start": 0.00,
                "end": 0.35,
                "zoom_start": 1.02,
                "zoom_end": 1.07,
                "pan_x": 8.0,
                "pan_y": 10.0,
            },
            {
                "image": str(BRANDING_DIR / "ep02_scene.jpg"),
                "start": 0.35,
                "end": 0.70,
                "zoom_start": 1.05,
                "zoom_end": 1.09,
                "pan_x": -8.0,
                "pan_y": -8.0,
            },
            {
                "image": str(BRANDING_DIR / "ep02_scene.jpg"),
                "start": 0.70,
                "end": 1.00,
                "zoom_start": 1.08,
                "zoom_end": 1.03,
                "pan_x": 0.0,
                "pan_y": 6.0,
            },
        ],
        "subtitles": [
            {"start": 0.00, "end": 0.18, "text": "ถ้าวันนึงน้ำประปาหยุดไหล เหลือแค่น้ำขุ่นๆ...", "highlight": False},
            {"start": 0.18, "end": 0.35, "text": "อันนี้คือ LifeStraw หลอดกรองน้ำฉุกเฉินพกพา", "highlight": True},
            {"start": 0.35, "end": 0.56, "text": "มีเมมเบรนกรองแบคทีเรียและสิ่งสกปรก 99.999%", "highlight": False},
            {"start": 0.56, "end": 0.78, "text": "ไม่ต้องใช้ถ่าน ไม่ต้องต้ม จุ่มดูดดื่มได้ทันที", "highlight": True},
            {"start": 0.78, "end": 1.00, "text": "พกติดกระเป๋าฉุกเฉินไว้อุ่นใจมาก พิกัดหน้าโปรไฟล์นะ 👇", "highlight": True},
        ],
    },
    {
        "id": "ep03",
        "speech_rate": 192,
        "preview_progress": 0.45,
        "top_hook_pill": "ปากกาแท่งละ 200... ทำไมคนขับรถควรมีติดไว้? 🖋️",
        "top_hook_end": 0.35,
        "scene_image": str(BRANDING_DIR / "ep03_scene.jpg"),
        "avatar_image": str(BRANDING_DIR / "thedailyfindz_avatar.jpg"),
        "preview_image": str(BRANDING_DIR / "ep03_preview_frame.jpg"),
        "output_mp4": str(OUTBOX_DIR / "ep03_tactical_pen_special_forces.mp4"),
        "narration": (
            "ดูเผินๆ เหมือนปากกาธรรมดาใช่ไหม, แต่จริงๆ มันช่วยชีวิตเวลาฉุกเฉินได้เลยนะ. "
            "ตัวนี้คือ แทคติคอลเพน, บอดี้ทำจากอะลูมิเนียมเกรดอากาศยาน, จับถนัดมือและเขียนลื่นปกติเลย. "
            "แต่จุดเด่นคือหัวอีกด้านเป็นทังสเตนคาร์ไบด์ที่แข็งมาก, ใช้กระแทกกระจกรถยนต์เวลาฉุกเฉินให้แตกได้ในทีเดียว. "
            "เหน็บกระเป๋าหรือติดรถไว้สักแท่ง, ราคาหลักร้อยแต่อุ่นใจสุดๆ, พิกัดแปะไว้หน้าโปรไฟล์นะ"
        ),
        "shots": [
            {
                "image": str(BRANDING_DIR / "ep03_scene.jpg"),
                "start": 0.00,
                "end": 0.35,
                "zoom_start": 1.02,
                "zoom_end": 1.07,
                "pan_x": 8.0,
                "pan_y": 10.0,
            },
            {
                "image": str(BRANDING_DIR / "ep03_scene.jpg"),
                "start": 0.35,
                "end": 0.70,
                "zoom_start": 1.05,
                "zoom_end": 1.09,
                "pan_x": -8.0,
                "pan_y": -8.0,
            },
            {
                "image": str(BRANDING_DIR / "ep03_scene.jpg"),
                "start": 0.70,
                "end": 1.00,
                "zoom_start": 1.08,
                "zoom_end": 1.03,
                "pan_x": 0.0,
                "pan_y": 6.0,
            },
        ],
        "subtitles": [
            {"start": 0.00, "end": 0.18, "text": "ดูเผินๆ เหมือนปากกาธรรมดา แต่ช่วยชีวิตได้เลยนะ", "highlight": False},
            {"start": 0.18, "end": 0.38, "text": "ตัวนี้คือ Tactical Pen อะลูมิเนียมเกรดอากาศยาน", "highlight": True},
            {"start": 0.38, "end": 0.60, "text": "เขียนลื่นปกติ แต่หัวอีกด้านเป็นทังสเตนคาร์ไบด์", "highlight": False},
            {"start": 0.60, "end": 0.80, "text": "ใช้ทุบกระจกรถยนต์เปิดทางหนีเวลาฉุกเฉินได้ในทีเดียว", "highlight": True},
            {"start": 0.80, "end": 1.00, "text": "มีติดรถไว้สักแท่งอุ่นใจมาก พิกัดหน้าโปรไฟล์นะ 👇", "highlight": True},
        ],
    },
]


def _generate_fallback_vo_wav(wav_path: Path, duration_sec: float = 19.5, sample_rate: int = 44100):
    total_frames = int(duration_sec * sample_rate)
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        buf = bytearray()
        for i in range(total_frames):
            t = i / sample_rate
            env = 0.5 * (1.0 + math.sin(2.0 * math.pi * 2.2 * t))
            sig = int(3800 * env * math.sin(2.0 * math.pi * 210.0 * t))
            buf.extend(struct.pack("<hh", sig, sig))
        wf.writeframes(bytes(buf))


def synthesize_and_mix_audio(ep: dict, tmp_dir: Path) -> tuple[Path, float]:
    """
    Synthesizes conversational Thai narration via /usr/bin/say -v Kanya -r 192,
    mixes a subtle warm lo-fi ambient background pulse (~10% volume) + soft camera cut clicks
    (NO harsh sirens), and encodes AAC .m4a.
    """
    ep_id = ep["id"]
    rate = str(ep.get("speech_rate", 192))
    aiff_path = tmp_dir / f"{ep_id}_vo.aiff"
    vo_wav_path = tmp_dir / f"{ep_id}_vo.wav"
    mixed_wav_path = tmp_dir / f"{ep_id}_mixed.wav"
    m4a_path = tmp_dir / f"{ep_id}_audio.m4a"

    say_ok = False
    if Path("/usr/bin/say").exists():
        try:
            subprocess.run(
                ["/usr/bin/say", "-v", "Kanya", "-r", rate, "-o", str(aiff_path), ep["narration"]],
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
        _generate_fallback_vo_wav(vo_wav_path, duration_sec=20.0)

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

    tail_frames = int(0.65 * sample_rate)
    total_frames = len(vo_samples) + tail_frames
    duration_sec = total_frames / float(sample_rate)

    cut_times = [
        shot["start"] * duration_sec
        for shot in ep.get("shots", [])[1:]
        if 0.0 < shot.get("start", 0.0) < 1.0
    ]
    bpm = 96.0
    beat_period = 60.0 / bpm

    mixed_buf = bytearray(total_frames * 4)
    two_pi = 2.0 * math.pi

    for i in range(total_frames):
        t = i / float(sample_rate)
        if i < len(vo_samples):
            vo_l, vo_r = vo_samples[i]
        else:
            vo_l, vo_r = 0, 0

        # Keep voiceover warm, natural, and upfront
        vo_l = int(vo_l * 1.15)
        vo_r = int(vo_r * 1.15)

        bg = 0.0

        # Warm lo-fi ambient background pulse (~10% amplitude, no sirens!)
        beat_phase = (t % beat_period) / beat_period
        soft_thump_env = math.exp(-beat_phase * 8.5)
        soft_thump = math.sin(two_pi * 68.0 * (t % beat_period)) * soft_thump_env * 1150.0

        # Warm electric piano / lo-fi chord pad (A minor 7 gentle hum)
        chord_mod = 0.65 + 0.35 * math.sin(two_pi * 0.25 * t)
        pad = (
            math.sin(two_pi * 220.0 * t) * 0.45
            + math.sin(two_pi * 261.63 * t) * 0.30
            + math.sin(two_pi * 329.63 * t) * 0.25
        ) * chord_mod * 620.0

        bg += soft_thump + pad

        # Subtle camera shutter/cut click at shot transitions
        for ct in cut_times:
            dt = t - ct
            if 0.0 <= dt < 0.06:
                c_env = math.exp(-dt * 75.0)
                bg += math.sin(two_pi * 420.0 * dt) * c_env * 1300.0

        out_l = max(-32760, min(32760, int(vo_l + bg)))
        out_r = max(-32760, min(32760, int(vo_r + bg)))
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

struct ShotSpec: Codable {
    let image: String
    let start: Double
    let end: Double
    let zoom_start: Double
    let zoom_end: Double
    let pan_x: Double
    let pan_y: Double
}

struct SubtitleSpec: Codable {
    let start: Double
    let end: Double
    let text: String
    let highlight: Bool
}

struct EpisodeJob: Codable {
    let id: String
    let preview_progress: Double
    let top_hook_pill: String
    let top_hook_end: Double
    let preview_image: String
    let output_mp4: String
    let audio_m4a: String
    let duration: Double
    let shots: [ShotSpec]
    let subtitles: [SubtitleSpec]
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
    guard let data = rep.representation(using: .jpeg, properties: [.compressionFactor: 0.93]) else { return }
    try? data.write(to: URL(fileURLWithPath: path))
}

func measureAndDrawText(
    _ ctx: CGContext,
    text: String,
    centerX: CGFloat,
    centerY: CGFloat,
    maxWidth: CGFloat,
    fontName: String,
    fontSize: CGFloat,
    textColor: NSColor,
    pillFill: CGColor,
    pillStroke: CGColor?,
    padX: CGFloat,
    padY: CGFloat,
    cornerRadius: CGFloat,
    addShadow: Bool = true
) {
    NSGraphicsContext.saveGraphicsState()
    let nsCtx = NSGraphicsContext(cgContext: ctx, flipped: false)
    NSGraphicsContext.current = nsCtx

    let font = NSFont(name: fontName, size: fontSize) ?? NSFont.boldSystemFont(ofSize: fontSize)
    let para = NSMutableParagraphStyle()
    para.alignment = .center
    para.lineBreakMode = .byWordWrapping
    para.lineSpacing = 3.0

    let attrs: [NSAttributedString.Key: Any] = [
        .font: font,
        .foregroundColor: textColor,
        .paragraphStyle: para
    ]
    let attrStr = NSAttributedString(string: text, attributes: attrs)
    let bound = attrStr.boundingRect(
        with: NSSize(width: maxWidth, height: 240),
        options: [.usesLineFragmentOrigin, .usesFontLeading]
    )

    let boxW = min(maxWidth + padX * 2.0, max(240.0, ceil(bound.width) + padX * 2.0))
    let boxH = ceil(bound.height) + padY * 2.0
    let boxRect = CGRect(
        x: centerX - boxW * 0.5,
        y: centerY - boxH * 0.5,
        width: boxW,
        height: boxH
    )

    ctx.saveGState()
    if addShadow {
        ctx.setShadow(
            offset: CGSize(width: 0, height: -4),
            blur: 14.0,
            color: CGColor(srgbRed: 0, green: 0, blue: 0, alpha: 0.42)
        )
    }
    let path = CGPath(roundedRect: boxRect, cornerWidth: cornerRadius, cornerHeight: cornerRadius, transform: nil)
    ctx.addPath(path)
    ctx.setFillColor(pillFill)
    ctx.fillPath()
    ctx.restoreGState()

    if let stroke = pillStroke {
        ctx.saveGState()
        ctx.addPath(path)
        ctx.setStrokeColor(stroke)
        ctx.setLineWidth(1.5)
        ctx.strokePath()
        ctx.restoreGState()
    }

    let textRect = CGRect(
        x: boxRect.origin.x + padX,
        y: boxRect.origin.y + padY - 1.0,
        width: boxW - padX * 2.0,
        height: ceil(bound.height) + 4.0
    )
    attrStr.draw(with: textRect, options: [.usesLineFragmentOrigin, .usesFontLeading])
    NSGraphicsContext.restoreGraphicsState()
}

func drawSubtleWatermark(_ ctx: CGContext, text: String, x: CGFloat, y: CGFloat) {
    NSGraphicsContext.saveGraphicsState()
    let nsCtx = NSGraphicsContext(cgContext: ctx, flipped: false)
    NSGraphicsContext.current = nsCtx

    let font = NSFont(name: "Thonburi-Bold", size: 17) ?? NSFont.boldSystemFont(ofSize: 17)
    let shadow = NSShadow()
    shadow.shadowColor = NSColor.black.withAlphaComponent(0.65)
    shadow.shadowOffset = NSSize(width: 0, height: -1)
    shadow.shadowBlurRadius = 3.0

    let attrs: [NSAttributedString.Key: Any] = [
        .font: font,
        .foregroundColor: NSColor.white.withAlphaComponent(0.65),
        .shadow: shadow
    ]
    let attrStr = NSAttributedString(string: text, attributes: attrs)
    attrStr.draw(at: NSPoint(x: x, y: y))
    NSGraphicsContext.restoreGraphicsState()
}

func renderFrame(
    ctx: CGContext,
    width: CGFloat,
    height: CGFloat,
    t: Double,
    duration: Double,
    job: EpisodeJob,
    shotImages: [String: CGImage]
) {
    let progress = max(0.0, min(1.0, t / max(duration, 0.1)))
    ctx.setFillColor(hexColor("#090D16"))
    ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))

    // 1. Find active B-roll shot & compute natural handheld drift
    var activeShot = job.shots.first!
    for s in job.shots {
        if progress >= s.start && progress <= s.end {
            activeShot = s
            break
        }
    }
    let shotSpan = max(0.01, activeShot.end - activeShot.start)
    let localP = max(0.0, min(1.0, (progress - activeShot.start) / shotSpan))
    // Smooth ease-in-out drift
    let eased = 0.5 - 0.5 * cos(localP * Double.pi)
    let zoom = CGFloat(activeShot.zoom_start + (activeShot.zoom_end - activeShot.zoom_start) * eased)
    // Gentle handheld micro-sway
    let swayX = CGFloat(activeShot.pan_x * (eased - 0.5) + 3.5 * sin(t * 1.9))
    let swayY = CGFloat(activeShot.pan_y * (eased - 0.5) + 2.5 * cos(t * 2.3))

    if let img = shotImages[activeShot.image] {
        ctx.saveGState()
        let imgW = CGFloat(img.width)
        let imgH = CGFloat(img.height)
        let baseScale = max(width / imgW, height / imgH) * zoom
        let drawW = imgW * baseScale
        let drawH = imgH * baseScale
        let drawX = (width - drawW) * 0.5 + swayX
        let drawY = (height - drawH) * 0.5 + swayY
        ctx.draw(img, in: CGRect(x: drawX, y: drawY, width: drawW, height: drawH))
        ctx.restoreGState()
    }

    // Subtle natural lower vignette so subtitles pop cleanly without blocking the B-roll
    let colorSpace = CGColorSpaceCreateDeviceRGB()
    if let grad = CGGradient(
        colorsSpace: colorSpace,
        colors: [
            CGColor(srgbRed: 0.0, green: 0.0, blue: 0.0, alpha: 0.52),
            CGColor(srgbRed: 0.0, green: 0.0, blue: 0.0, alpha: 0.0),
            CGColor(srgbRed: 0.0, green: 0.0, blue: 0.0, alpha: 0.25)
        ] as CFArray,
        locations: [0.0, 0.35, 1.0]
    ) {
        ctx.drawLinearGradient(
            grad,
            start: CGPoint(x: width * 0.5, y: 0),
            end: CGPoint(x: width * 0.5, y: height),
            options: []
        )
    }

    // 2. Subtle Creator Watermark in top-left corner (no clunky dashboard bars)
    drawSubtleWatermark(ctx, text: "@thedailyfindz.ai", x: 32, y: 1218)

    // 3. Clean CapCut White Hook Pill (ONLY visible during Shot 1 & Shot 2, 0% - 36%)
    if progress <= job.top_hook_end && !job.top_hook_pill.isEmpty {
        measureAndDrawText(
            ctx,
            text: job.top_hook_pill,
            centerX: width * 0.5,
            centerY: 1125,
            maxWidth: 550,
            fontName: "Thonburi-Bold",
            fontSize: 23,
            textColor: NSColor(calibratedRed: 0.06, green: 0.09, blue: 0.16, alpha: 1.0),
            pillFill: CGColor(srgbRed: 1.0, green: 1.0, blue: 1.0, alpha: 0.95),
            pillStroke: nil,
            padX: 24,
            padY: 14,
            cornerRadius: 18,
            addShadow: true
        )
    }

    // 4. Rapid Pop-In Conversational Spoken Subtitles (y = 220..340)
    var activeSub: SubtitleSpec? = nil
    for sub in job.subtitles {
        if progress >= sub.start && progress <= sub.end {
            activeSub = sub
            break
        }
    }
    if activeSub == nil {
        activeSub = job.subtitles.last
    }

    if let sub = activeSub {
        let subSpan = max(0.01, sub.end - sub.start)
        let subLocal = max(0.0, min(1.0, (progress - sub.start) / subSpan))
        // Subtle pop-in bounce on the first 12% of each spoken phrase
        let popOffset: CGFloat = subLocal < 0.12 ? CGFloat((1.0 - subLocal / 0.12) * -6.0) : 0.0

        let textColor = sub.highlight
            ? NSColor(calibratedRed: 0.99, green: 0.88, blue: 0.28, alpha: 1.0) // #fde047 warm yellow
            : NSColor.white

        measureAndDrawText(
            ctx,
            text: sub.text,
            centerX: width * 0.5,
            centerY: 268 + popOffset,
            maxWidth: 580,
            fontName: "Thonburi-Bold",
            fontSize: 26,
            textColor: textColor,
            pillFill: CGColor(srgbRed: 0.06, green: 0.09, blue: 0.16, alpha: 0.82),
            pillStroke: CGColor(srgbRed: 1.0, green: 1.0, blue: 1.0, alpha: 0.20),
            padX: 26,
            padY: 15,
            cornerRadius: 16,
            addShadow: true
        )
    }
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
            AVVideoAverageBitRateKey: 3_000_000,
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

    var shotImages: [String: CGImage] = [:]
    for s in job.shots {
        if shotImages[s.image] == nil, let cg = loadCGImage(s.image) {
            shotImages[s.image] = cg
        }
    }

    let fps: Int32 = 30
    let totalFrames = Int(job.duration * Double(fps))
    let previewFrameIndex = Int(Double(totalFrames) * job.preview_progress)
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
                        shotImages: shotImages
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
    print("🎬 [Swift] Rendering 9:16 H.264 creator-edit video for \(job.id) (\(String(format: "%.1f", job.duration))s @ 30fps)...")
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
            print(f"🎙️ [Audio] Synthesizing conversational Thai TTS (Kanya @ -r {ep.get('speech_rate', 192)}) + warm lo-fi mix for {ep['id']}...")
            m4a_path, duration = synthesize_and_mix_audio(ep, tmp_dir)
            print(f"   -> Audio ready: {m4a_path.name} ({duration:.2f}s)")
            jobs.append({
                "id": ep["id"],
                "preview_progress": ep.get("preview_progress", 0.42),
                "top_hook_pill": ep.get("top_hook_pill", ""),
                "top_hook_end": ep.get("top_hook_end", 0.36),
                "preview_image": ep["preview_image"],
                "output_mp4": ep["output_mp4"],
                "audio_m4a": str(m4a_path),
                "duration": round(duration, 2),
                "shots": ep["shots"],
                "subtitles": ep["subtitles"],
            })

        jobs_json_path = tmp_dir / "jobs.json"
        jobs_json_path.write_text(json.dumps(jobs, ensure_ascii=False, indent=2), encoding="utf-8")

        swift_src_path = tmp_dir / "viral_renderer.swift"
        swift_bin_path = tmp_dir / "viral_renderer_bin"
        mod_cache_dir = tmp_dir / "module_cache"
        mod_cache_dir.mkdir(parents=True, exist_ok=True)
        swift_src_path.write_text(SWIFT_RENDERER_SOURCE, encoding="utf-8")

        print("⚙️ [Swift] Compiling AVFoundation 9:16 human-edit video renderer...")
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
    print("🚀 VIRAL 9:16 CREATOR-EDIT RENDER SUMMARY")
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
