"""Render a fast, dynamic Beluga-style 1280x720 30fps MP4 with location cutscenes and grouped Discord."""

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
    "bella": {"name": "Bella", "color": (255, 115, 250), "avatar": "mama_toast_avatar.jpg", "sfx": "msg_pop.wav"},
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


FONT_NAME = load_font(44, bold=True)
FONT_TIME = load_font(28, bold=False)
FONT_MSG = load_font(56, bold=False)
FONT_TYPING = load_font(34, bold=True)
FONT_SYS = load_font(38, bold=True)
FONT_CAPTION = load_font(42, bold=True)
FONT_SMALL_LABEL = load_font(28, bold=True)


def make_circle_avatar(path: Path, size: int = 124) -> Image.Image:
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
            buf[i] += bgm[i % len(bgm)] * 0.13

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
    groups: list[dict],
    avatars: dict,
    typing_who: str | None = None,
    typing_dots: int = 3,
    shake_xy: tuple[int, int] = (0, 0),
    red_alert: bool = False,
) -> Image.Image:
    """Render Discord chat with grouped consecutive messages (no repeated username)."""
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_BLACK)
    draw = ImageDraw.Draw(img)

    visible = groups[-2:]
    line_h = 66
    block_heights = [max(145, 58 + len(g["lines"]) * line_h + 22) for g in visible]
    typing_h = 48 if typing_who else 0
    strip_h = min(HEIGHT - 30, sum(block_heights) + typing_h + 36)
    y0 = (HEIGHT - strip_h) // 2

    sx, sy = shake_xy
    draw.rectangle([0, y0 + sy, WIDTH, y0 + strip_h + sy], fill=BG_STRIP)
    if red_alert:
        draw.rectangle([4, y0 + sy, WIDTH - 5, y0 + strip_h + sy], outline=ALERT_RED, width=8)

    cy = y0 + 18 + sy
    for idx, grp in enumerate(visible):
        av = avatars.get(grp["key"], avatars["toast"])
        img.paste(av, (36 + sx, cy), av)
        dx, dy = 36 + sx + 106, cy + 106
        draw.ellipse([dx - 13, dy - 13, dx + 13, dy + 13], fill=BG_STRIP)
        draw.ellipse([dx - 9, dy - 9, dx + 9, dy + 9], fill=STATUS_GREEN)

        x_tx = 184 + sx
        draw.text((x_tx, cy), grp["name"], font=FONT_NAME, fill=grp["color"])
        nw = draw.textlength(grp["name"], font=FONT_NAME)
        draw.text((x_tx + nw + 16, cy + 12), grp["ts"], font=FONT_TIME, fill=TEXT_MUTED)

        ty = cy + 56
        for ln in grp["lines"]:
            draw.text((x_tx, ty), strip_non_bmp(ln), font=FONT_MSG, fill=TEXT_NORMAL)
            ty += line_h
        cy += block_heights[idx]

    if typing_who:
        dots = "." * typing_dots
        draw.text((44 + sx, y0 + strip_h - 46 + sy), f"{typing_who} is typing{dots}", font=FONT_TYPING, fill=TEXT_MUTED)

    return img


def draw_location_scene(
    location: str,
    caption: str,
    avatars: dict,
    actors: list[str],
    bob_phase: float = 0.0,
) -> Image.Image:
    """Draw an illustrated cartoon location (classroom, bedroom, living_room) with characters."""
    img = Image.new("RGB", (WIDTH, HEIGHT), (30, 35, 48))
    draw = ImageDraw.Draw(img)

    if location == "classroom":
        # Classroom wall & floor
        draw.rectangle([0, 0, WIDTH, 470], fill=(224, 214, 190))
        draw.rectangle([0, 470, WIDTH, HEIGHT], fill=(168, 126, 86))
        # Chalkboard
        draw.rectangle([280, 45, 1000, 275], fill=(32, 78, 56), outline=(110, 68, 36), width=12)
        draw.text((470, 125), "MATH CLASS 101", font=FONT_CAPTION, fill=(235, 240, 235))
        # Teacher + 2 student desks
        positions = [(640, 260), (340, 390), (840, 390)]
        for idx, actor_key in enumerate(actors[:3]):
            cx, cy = positions[idx]
            bob = int(math.sin(bob_phase + idx * 1.4) * 6)
            av = avatars.get(actor_key, avatars["toast"])
            # Body/shirt
            draw.rounded_rectangle([cx - 50, cy + 70 + bob, cx + 50, cy + 165 + bob], radius=22, fill=(70, 95, 150))
            img.paste(av, (cx - 62, cy - 45 + bob), av)
            if idx > 0:
                # Wooden student desk in front
                draw.rectangle([cx - 120, cy + 115, cx + 120, cy + 150], fill=(185, 130, 72), outline=(80, 50, 25), width=4)
                draw.rectangle([cx - 95, cy + 150, cx - 80, cy + 235], fill=(90, 90, 95))
                draw.rectangle([cx + 80, cy + 150, cx + 95, cy + 235], fill=(90, 90, 95))

    elif location == "bedroom":
        # Cozy night bedroom
        draw.rectangle([0, 0, WIDTH, 480], fill=(42, 48, 72))
        draw.rectangle([0, 480, WIDTH, HEIGHT], fill=(82, 62, 52))
        # Window with moon
        draw.rectangle([90, 70, 310, 270], fill=(20, 26, 48), outline=(140, 110, 80), width=10)
        draw.ellipse([215, 95, 275, 155], fill=(245, 235, 175))
        # Bed
        draw.rectangle([370, 410, 980, 560], fill=(92, 128, 195), outline=(45, 55, 85), width=6)
        draw.rectangle([370, 345, 490, 410], fill=(235, 235, 245))
        # Character sitting on bed with glowing laptop
        for idx, actor_key in enumerate(actors[:2]):
            cx = 620 + idx * 180
            cy = 290
            bob = int(math.sin(bob_phase + idx) * 6)
            av = avatars.get(actor_key, avatars["toast"])
            draw.rounded_rectangle([cx - 48, cy + 60 + bob, cx + 48, cy + 145 + bob], radius=20, fill=(210, 85, 85))
            img.paste(av, (cx - 62, cy - 55 + bob), av)
        # Laptop glow
        draw.polygon([(560, 415), (690, 415), (670, 360), (580, 360)], fill=(140, 210, 255))

    else:  # living_room
        draw.rectangle([0, 0, WIDTH, 470], fill=(212, 196, 172))
        draw.rectangle([0, 470, WIDTH, HEIGHT], fill=(138, 102, 72))
        # Cracked TV on stand
        draw.rectangle([420, 130, 860, 370], fill=(28, 30, 36), outline=(55, 55, 62), width=12)
        draw.line([(540, 155), (640, 260), (590, 340)], fill=(230, 240, 255), width=5)
        draw.line([(640, 260), (740, 210)], fill=(230, 240, 255), width=4)
        for idx, actor_key in enumerate(actors[:2]):
            cx = 260 if idx == 0 else 1020
            cy = 330
            bob = int(math.sin(bob_phase + idx * 1.5) * 6)
            av = avatars.get(actor_key, avatars["toast"])
            draw.rounded_rectangle([cx - 50, cy + 60 + bob, cx + 50, cy + 160 + bob], radius=20, fill=(140, 80, 145))
            img.paste(av, (cx - 62, cy - 55 + bob), av)

    if caption:
        draw.rectangle([80, HEIGHT - 108, WIDTH - 80, HEIGHT - 28], fill=(18, 20, 26), outline=(255, 255, 255), width=4)
        cw = draw.textlength(caption, font=FONT_CAPTION)
        draw.text(((WIDTH - cw) / 2, HEIGHT - 90), caption, font=FONT_CAPTION, fill=TEXT_WHITE)

    return img


def draw_sys_frame(text: str) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_BLACK)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, HEIGHT // 2 - 64, WIDTH, HEIGHT // 2 + 64], fill=BG_DARK)
    w = draw.textlength(text, font=FONT_SYS)
    draw.text(((WIDTH - w) / 2, HEIGHT // 2 - 22), text, font=FONT_SYS, fill=STATUS_GREEN)
    return img


def draw_meme_zoom_frame(meme_path: Path, progress: float) -> Image.Image:
    base = Image.open(meme_path).convert("RGB")
    scale = 1.0 + 0.18 * progress
    bw, bh = base.size
    target_h = int(HEIGHT * scale)
    target_w = int(target_h * (bw / bh))
    resized = base.resize((target_w, target_h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (WIDTH, HEIGHT), BG_BLACK)
    canvas.paste(resized, ((WIDTH - target_w) // 2, (HEIGHT - target_h) // 2))
    return canvas


def resolve_sfx(req_sfx: str, fallback: str) -> Path:
    if req_sfx:
        for base in (SFX_DIR, MEMES_DIR):
            p = base / req_sfx
            if p.exists():
                return p
            pw = base / (Path(req_sfx).stem + ".wav")
            if pw.exists():
                return pw
    return SFX_DIR / fallback


def render_package(package_path: Path, out_mp4: Path) -> Path:
    pkg = json.loads(package_path.read_text(encoding="utf-8"))
    scenes = pkg.get("scenes", [])
    if not scenes:
        raise ValueError("Package has no scenes")

    avatars = {k: make_circle_avatar(ASSETS_DIR / v["avatar"], 124) for k, v in CHARACTERS.items()}
    groups: list[dict] = []
    segments: list[tuple[Image.Image, float, Path | None, float]] = []
    hour, minute = 1, 57

    for i, sc in enumerate(scenes):
        sc_type = sc.get("type", "chat").lower()
        raw_speaker = sc.get("speaker", "Toast")
        key = raw_speaker.strip().lower()
        text = sc.get("text", "").strip()

        # Rule 1: Never include "TO BE CONTINUED" or "Subscribe"
        if "TO BE CONTINUED" in text.upper() or "SUBSCRIBE" in text.upper():
            continue

        if sc_type == "location":
            loc = sc.get("location", "classroom")
            actors = sc.get("actors", ["mr. woof", "toast", "bella"])
            caption = sc.get("caption", text)
            sfx_p = resolve_sfx(sc.get("sfx", ""), "discord_join.wav")
            for step in range(8):
                segments.append((
                    draw_location_scene(loc, caption, avatars, actors, bob_phase=step * 0.7),
                    0.22,
                    sfx_p if step == 0 else None,
                    0.8,
                ))
            continue

        if sc_type == "sys":
            sfx_p = resolve_sfx(sc.get("sfx", ""), "discord_join.wav")
            segments.append((draw_sys_frame(text), 1.05, sfx_p, 0.85))
            continue

        if sc_type == "meme":
            meme_path = ASSETS_DIR / sc.get("meme", "shocked_pug_meme.jpg")
            if meme_path.exists():
                for step in range(10):
                    segments.append((draw_meme_zoom_frame(meme_path, step / 9.0), 0.10, SFX_DIR / "vine_boom.wav" if step == 0 else None, 0.9))
                continue

        meta = CHARACTERS.get(key, {"name": raw_speaker, "color": TEXT_WHITE, "avatar": "tost_avatar.jpg", "sfx": "msg_pop.wav"})
        same_as_prev = bool(groups) and groups[-1]["key"] == (key if key in avatars else "toast")

        # Short, snappy typing flash only when speaker changes on key beats
        if i > 0 and not same_as_prev and (i % 3 == 1):
            typ_sfx = SFX_DIR / ("typing_aggressive.wav" if text.isupper() or "!" in text else "typing_normal.wav")
            for dot_step in range(3):
                segments.append((
                    draw_chat_frame(groups, avatars, typing_who=meta["name"], typing_dots=dot_step + 1),
                    0.18,
                    typ_sfx if dot_step == 0 else None,
                    0.55,
                ))

        wrapped = textwrap.wrap(text, width=34)
        # Rule 2: Group consecutive messages from the same speaker without repeating name/avatar!
        if same_as_prev and len(groups[-1]["lines"]) + len(wrapped) <= 4:
            groups[-1]["lines"].extend(wrapped)
        else:
            if i > 0 and i % 4 == 0:
                minute += 1
                if minute >= 60:
                    minute, hour = 0, hour + 1
            groups.append({
                "key": key if key in avatars else "toast",
                "name": meta["name"],
                "color": meta["color"],
                "ts": f"Today at {hour}:{minute:02d} PM",
                "lines": wrapped[:4],
            })

        # Rule 3: Snappy pacing — no long empty waits!
        chars = len(text.replace(" ", ""))
        dur = round(max(0.85, min(2.5, chars * 0.055 + (0.25 if not same_as_prev else 0.0))), 2)
        sfx_path = resolve_sfx(sc.get("sfx", ""), meta["sfx"])

        is_dramatic = "!" in text or text.isupper() or "boom" in sc.get("sfx", "").lower()
        if is_dramatic:
            shake_dur = 0.05
            for s_idx in range(5):
                ang = s_idx * 2.2
                ox = int(math.cos(ang) * (12 - s_idx * 2))
                oy = int(math.sin(ang) * (8 - s_idx * 1.4))
                segments.append((
                    draw_chat_frame(groups, avatars, shake_xy=(ox, oy), red_alert=(s_idx % 2 == 0)),
                    shake_dur,
                    sfx_path if s_idx == 0 else None,
                    0.9,
                ))
            rem = max(0.6, round(dur - 5 * shake_dur, 2))
            segments.append((draw_chat_frame(groups, avatars, red_alert=True), rem, None, 0.0))
        else:
            segments.append((draw_chat_frame(groups, avatars), dur, sfx_path, 0.85))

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

    print(f"Rendered snappy Toast MP4 ({t_cursor:.1f}s) -> {out_mp4}")
    return out_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Toast the Dog MP4 from package.json")
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    render_package(args.package, args.out)


if __name__ == "__main__":
    main()
