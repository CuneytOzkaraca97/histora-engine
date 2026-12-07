"""Render a dynamic Beluga-standard 1280x720 30fps MP4 from a Toast package.json."""

import argparse
import json
import math
import subprocess
import tempfile
import textwrap
import wave
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1280, 720
FPS = 30
SAMPLE_RATE = 44100

TOAST_DIR = Path(__file__).resolve().parent
ASSETS_DIR = TOAST_DIR / "assets"
SFX_DIR = ASSETS_DIR / "sfx"
MEMES_DIR = ASSETS_DIR / "memes"

BG_BLACK = (0, 0, 0)
BG_STRIP = (54, 57, 63)
BG_DARK = (47, 49, 54)
TEXT_NORMAL = (220, 221, 222)
TEXT_MUTED = (142, 146, 151)
TEXT_WHITE = (255, 255, 255)
STATUS_GREEN = (59, 165, 93)
ALERT_RED = (237, 66, 69)

CHARACTERS = {
    "toast": {"name": "Toast", "color": (255, 255, 255), "avatar": "tost_avatar.jpg", "sfx": "toast_pop.wav"},
    "hackerdog": {"name": "HackerDog", "color": (237, 66, 69), "avatar": "hacker_avatar.jpg", "sfx": "hacker_pop.wav"},
    "nugget": {"name": "Nugget", "color": (87, 242, 135), "avatar": "nugget_avatar.jpg", "sfx": "nugget_pop.wav"},
    "mamatoast": {"name": "MamaToast", "color": (235, 69, 158), "avatar": "mama_toast_avatar.jpg", "sfx": "msg_pop.wav"},
    "mr. woof": {"name": "Mr. Woof", "color": (250, 166, 26), "avatar": "mr_woof_avatar.jpg", "sfx": "woof_pop.wav"},
    "mr woof": {"name": "Mr. Woof", "color": (250, 166, 26), "avatar": "mr_woof_avatar.jpg", "sfx": "woof_pop.wav"},
}

AUTO_MEMES = {
    "shock": "shocked_pug_meme.jpg",
    "uh oh": "shocked_pug_meme.jpg",
    "ground": "shocked_pug_meme.jpg",
    "400": "shocked_pug_meme.jpg",
    "laugh": "laughing_shiba_meme.jpg",
    "haha": "laughing_shiba_meme.jpg",
    "pizza": "toast_meme.jpg",
    "bath": "baby_toast_bath.jpg",
}


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    win_candidates = ["segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]
    linux_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for name in win_candidates:
        p = Path("C:/Windows/Fonts") / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    for lp in linux_candidates:
        if Path(lp).exists():
            return ImageFont.truetype(lp, size)
    return ImageFont.load_default()


FONT_NAME = load_font(50, bold=True)
FONT_TIME = load_font(32, bold=False)
FONT_MSG = load_font(68, bold=False)
FONT_TYPING = load_font(38, bold=True)
FONT_SYS = load_font(42, bold=True)
FONT_END_BIG = load_font(78, bold=True)
FONT_END_SUB = load_font(46, bold=True)


def make_circle_avatar(path: Path, size: int = 152) -> Image.Image:
    if not path.exists():
        img = Image.new("RGBA", (size, size), (88, 101, 242, 255))
    else:
        img = Image.open(path).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size, size), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def strip_non_bmp(text: str) -> str:
    return "".join(ch for ch in text if ord(ch) <= 0xFFFF)


def read_wav_mono(path: Path) -> list[int]:
    if not path.exists():
        return []
    with wave.open(str(path), "rb") as w:
        n_channels = w.getnchannels()
        sampwidth = w.getsampwidth()
        frames = w.readframes(w.getnframes())
    if sampwidth != 2:
        return []
    total = len(frames) // 2
    samples = list(struct.unpack(f"<{total}h", frames))
    if n_channels == 2:
        samples = [(samples[i] + samples[i + 1]) // 2 for i in range(0, len(samples) - 1, 2)]
    return samples


def mix_audio(events: list[tuple[float, Path, float]], total_sec: float, out_wav: Path) -> None:
    n_samples = int(total_sec * SAMPLE_RATE) + SAMPLE_RATE
    buf = [0.0] * n_samples

    bgm = read_wav_mono(SFX_DIR / "bgm_tense.wav")
    if bgm:
        for i in range(n_samples):
            buf[i] += bgm[i % len(bgm)] * 0.14

    for start_sec, sfx_path, gain in events:
        samples = read_wav_mono(sfx_path)
        if not samples:
            continue
        offset = int(start_sec * SAMPLE_RATE)
        for i, s in enumerate(samples):
            idx = offset + i
            if 0 <= idx < n_samples:
                buf[idx] += s * gain

    pcm = bytearray()
    for v in buf:
        clamped = max(-32767, min(32767, int(v)))
        pcm.extend(struct.pack("<h", clamped))

    with wave.open(str(out_wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(bytes(pcm))


def draw_chat_frame(
    history: list[dict],
    avatars: dict,
    typing_who: str | None = None,
    typing_dots: int = 3,
    shake_xy: tuple[int, int] = (0, 0),
    red_alert: bool = False,
) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_BLACK)
    draw = ImageDraw.Draw(img)

    visible = history[-2:]
    line_h = 80
    block_heights = [max(180, 68 + len(m["lines"]) * line_h + 26) for m in visible]
    typing_h = 58 if typing_who else 0
    strip_h = min(HEIGHT - 40, sum(block_heights) + typing_h + 44)
    y0 = (HEIGHT - strip_h) // 2

    sx, sy = shake_xy
    draw.rectangle([0, y0 + sy, WIDTH, y0 + strip_h + sy], fill=BG_STRIP)
    if red_alert:
        draw.rectangle([4, y0 + sy, WIDTH - 5, y0 + strip_h + sy], outline=ALERT_RED, width=8)

    cy = y0 + 22 + sy
    for idx, msg in enumerate(visible):
        av = avatars.get(msg["key"], avatars["toast"])
        img.paste(av, (36 + sx, cy), av)
        # Green online dot
        dx, dy = 36 + sx + 132, cy + 132
        draw.ellipse([dx - 15, dy - 15, dx + 15, dy + 15], fill=BG_STRIP)
        draw.ellipse([dx - 11, dy - 11, dx + 11, dy + 11], fill=STATUS_GREEN)

        x_tx = 212 + sx
        draw.text((x_tx, cy), msg["name"], font=FONT_NAME, fill=msg["color"])
        nw = draw.textlength(msg["name"], font=FONT_NAME)
        draw.text((x_tx + nw + 18, cy + 14), msg["ts"], font=FONT_TIME, fill=TEXT_MUTED)

        ty = cy + 66
        for ln in msg["lines"]:
            draw.text((x_tx, ty), strip_non_bmp(ln), font=FONT_MSG, fill=TEXT_NORMAL)
            ty += line_h
        cy += block_heights[idx]

    if typing_who:
        dots = "." * typing_dots
        draw.text((44 + sx, y0 + strip_h - 54 + sy), f"{typing_who} is typing{dots}", font=FONT_TYPING, fill=TEXT_MUTED)

    return img


def draw_sys_frame(text: str) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_BLACK)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, HEIGHT // 2 - 70, WIDTH, HEIGHT // 2 + 70], fill=BG_DARK)
    w = draw.textlength(text, font=FONT_SYS)
    draw.text(((WIDTH - w) / 2, HEIGHT // 2 - 24), text, font=FONT_SYS, fill=STATUS_GREEN)
    return img


def draw_meme_zoom_frame(meme_path: Path, progress: float) -> Image.Image:
    base = Image.open(meme_path).convert("RGB")
    scale = 1.0 + 0.16 * progress
    bw, bh = base.size
    aspect = bw / bh
    target_h = int(HEIGHT * scale)
    target_w = int(target_h * aspect)
    resized = base.resize((target_w, target_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (WIDTH, HEIGHT), BG_BLACK)
    canvas.paste(resized, ((WIDTH - target_w) // 2, (HEIGHT - target_h) // 2))
    return canvas


def draw_ending_frame(text: str = "TO BE CONTINUED...") -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_BLACK)
    draw = ImageDraw.Draw(img)
    w1 = draw.textlength(text, font=FONT_END_BIG)
    draw.text(((WIDTH - w1) / 2, HEIGHT / 2 - 70), text, font=FONT_END_BIG, fill=TEXT_WHITE)
    sub = "Subscribe for Part 2"
    w2 = draw.textlength(sub, font=FONT_END_SUB)
    draw.text(((WIDTH - w2) / 2, HEIGHT / 2 + 35), sub, font=FONT_END_SUB, fill=(250, 166, 26))
    return img


def resolve_sfx(req_sfx: str, fallback: str) -> Path:
    if req_sfx:
        for base in (SFX_DIR, MEMES_DIR):
            p = base / req_sfx
            if p.exists():
                return p
            if not req_sfx.endswith(".wav"):
                pw = base / (Path(req_sfx).stem + ".wav")
                if pw.exists():
                    return pw
    return SFX_DIR / fallback


def render_package(package_path: Path, out_mp4: Path) -> Path:
    pkg = json.loads(package_path.read_text(encoding="utf-8"))
    scenes = pkg.get("scenes", [])
    if not scenes:
        raise ValueError("Package has no scenes")

    avatars = {k: make_circle_avatar(ASSETS_DIR / v["avatar"], 152) for k, v in CHARACTERS.items()}
    history: list[dict] = []
    # (frame_img, dur_sec, sfx_path_or_None, gain)
    segments: list[tuple[Image.Image, float, Path | None, float]] = []
    hour, minute = 1, 57

    for i, sc in enumerate(scenes):
        sc_type = sc.get("type", "chat").lower()
        raw_speaker = sc.get("speaker", "Toast")
        key = raw_speaker.strip().lower()
        text = sc.get("text", "").strip()

        if key == "system" or "TO BE CONTINUED" in text.upper():
            segments.append((draw_ending_frame(), 5.5, SFX_DIR / "vine_boom.wav", 0.85))
            continue

        if sc_type == "sys":
            segments.append((draw_sys_frame(text), 1.3, SFX_DIR / "discord_join.wav", 0.85))
            continue

        if sc_type == "meme":
            meme_name = sc.get("meme", "shocked_pug_meme.jpg")
            meme_path = ASSETS_DIR / meme_name
            if meme_path.exists():
                for step in range(12):
                    segments.append((draw_meme_zoom_frame(meme_path, step / 11.0), 0.12, SFX_DIR / "vine_boom.wav" if step == 0 else None, 0.9))
                continue

        meta = CHARACTERS.get(key, {"name": raw_speaker, "color": TEXT_WHITE, "avatar": "tost_avatar.jpg", "sfx": "msg_pop.wav"})

        # Add animated typing indicator before every 2nd message or dramatic entry
        if i > 0 and (i % 2 == 1 or len(text) > 45):
            typ_sfx = SFX_DIR / ("typing_aggressive.wav" if text.isupper() or "!" in text else "typing_normal.wav")
            for dot_step in range(3):
                segments.append((
                    draw_chat_frame(history, avatars, typing_who=meta["name"], typing_dots=dot_step + 1),
                    0.32,
                    typ_sfx if dot_step == 0 else None,
                    0.65,
                ))

        wrapped = textwrap.wrap(text, width=28)
        chunks = [wrapped[j : j + 4] for j in range(0, max(1, len(wrapped)), 4)]
        next_speaker = scenes[i + 1].get("speaker", "").strip().lower() if i + 1 < len(scenes) else ""
        speaker_changes = next_speaker != key

        for c_idx, lines in enumerate(chunks):
            if i > 0 and i % 3 == 0 and c_idx == 0:
                minute += 1
                if minute >= 60:
                    minute, hour = 0, hour + 1
            ts = f"Today at {hour}:{minute:02d} PM"
            history.append({"key": key if key in avatars else "toast", "name": meta["name"], "color": meta["color"], "ts": ts, "lines": lines})

            chars = len("".join(lines).replace(" ", ""))
            dur = round(max(1.35, chars * 0.115 + (0.65 if (c_idx == len(chunks) - 1 and speaker_changes) else 0.0)), 2)
            sfx_path = resolve_sfx(sc.get("sfx", ""), meta["sfx"])

            is_dramatic = "!" in text or text.isupper() or "boom" in sc.get("sfx", "").lower() or key in ("mamatoast", "mr. woof", "mr woof")
            if is_dramatic:
                # 6-frame impact shake + red alert border, then hold
                shake_dur = 0.06
                for s_idx in range(6):
                    ang = s_idx * 2.1
                    ox = int(math.cos(ang) * (14 - s_idx * 2))
                    oy = int(math.sin(ang) * (10 - s_idx * 1.5))
                    segments.append((
                        draw_chat_frame(history, avatars, shake_xy=(ox, oy), red_alert=(s_idx % 2 == 0)),
                        shake_dur,
                        sfx_path if s_idx == 0 else None,
                        0.9,
                    ))
                rem = max(0.9, round(dur - 6 * shake_dur, 2))
                segments.append((draw_chat_frame(history, avatars, red_alert=True), rem, None, 0.0))
            else:
                segments.append((draw_chat_frame(history, avatars), dur, sfx_path, 0.85))

        # Auto meme cut-in on punchline keywords
        lower_t = text.lower()
        for kw, meme_file in AUTO_MEMES.items():
            if kw in lower_t and (ASSETS_DIR / meme_file).exists():
                for step in range(10):
                    segments.append((draw_meme_zoom_frame(ASSETS_DIR / meme_file, step / 9.0), 0.11, SFX_DIR / "vine_boom.wav" if step == 0 else None, 0.85))
                break

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        concat_lines = []
        audio_events = []
        t_cursor = 0.0

        for idx, (frame, dur, sfx_path, gain) in enumerate(segments):
            img_path = tmp_dir / f"sc_{idx:04d}.png"
            frame.save(img_path)
            concat_lines.append(f"file '{img_path.as_posix()}'")
            concat_lines.append(f"duration {dur}")
            if sfx_path:
                audio_events.append((t_cursor, sfx_path, gain))
            t_cursor += dur

        last_img = tmp_dir / f"sc_{len(segments) - 1:04d}.png"
        concat_lines.append(f"file '{last_img.as_posix()}'")

        concat_file = tmp_dir / "concat.txt"
        concat_file.write_text("\n".join(concat_lines), encoding="utf-8")

        wav_path = tmp_dir / "mix.wav"
        mix_audio(audio_events, t_cursor, wav_path)

        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y",
                "-f", "concat", "-safe", "0", "-i", str(concat_file),
                "-i", str(wav_path),
                "-vf", f"fps={FPS},format=yuv420p",
                "-c:v", "libx264", "-crf", "18",
                "-c:a", "aac", "-b:a", "192k",
                "-shortest",
                str(out_mp4),
            ],
            check=True,
        )

    print(f"Rendered dynamic Toast Beluga MP4 ({t_cursor:.1f}s) -> {out_mp4}")
    return out_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Toast the Dog MP4 from package.json")
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    render_package(args.package, args.out)


if __name__ == "__main__":
    main()
