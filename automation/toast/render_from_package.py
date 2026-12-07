"""Render a Toast the Dog Beluga-standard 1280x720 30fps MP4 from a package.json."""

import argparse
import json
import os
import struct
import subprocess
import tempfile
import textwrap
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1280, 720
FPS = 30
SAMPLE_RATE = 44100

TOAST_DIR = Path(__file__).resolve().parent
ASSETS_DIR = TOAST_DIR / "assets"
SFX_DIR = ASSETS_DIR / "sfx"

BG_BLACK = (0, 0, 0)
BG_STRIP = (54, 57, 63)
TEXT_NORMAL = (220, 221, 222)
TEXT_MUTED = (142, 146, 151)
TEXT_WHITE = (255, 255, 255)

CHARACTERS = {
    "toast": {"name": "Toast", "color": (255, 255, 255), "avatar": "tost_avatar.jpg", "sfx": "toast_pop.wav"},
    "hackerdog": {"name": "HackerDog", "color": (237, 66, 69), "avatar": "hacker_avatar.jpg", "sfx": "hacker_pop.wav"},
    "nugget": {"name": "Nugget", "color": (87, 242, 135), "avatar": "nugget_avatar.jpg", "sfx": "nugget_pop.wav"},
    "mamatoast": {"name": "MamaToast", "color": (235, 69, 158), "avatar": "mama_toast_avatar.jpg", "sfx": "msg_pop.wav"},
    "mr. woof": {"name": "Mr. Woof", "color": (250, 166, 26), "avatar": "mr_woof_avatar.jpg", "sfx": "woof_pop.wav"},
    "mr woof": {"name": "Mr. Woof", "color": (250, 166, 26), "avatar": "mr_woof_avatar.jpg", "sfx": "woof_pop.wav"},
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


FONT_NAME = load_font(54, bold=True)
FONT_TIME = load_font(34, bold=False)
FONT_MSG = load_font(76, bold=False)
FONT_END_BIG = load_font(78, bold=True)
FONT_END_SUB = load_font(46, bold=True)


def make_circle_avatar(path: Path, size: int = 172) -> Image.Image:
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
    """Keep clean ASCII/BMP text when color emoji font isn't loaded."""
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
            buf[i] += bgm[i % len(bgm)] * 0.16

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


def build_discord_frame(avatar: Image.Image, speaker: str, color: tuple[int, int, int], timestamp: str, lines: list[str]) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_BLACK)
    draw = ImageDraw.Draw(img)

    line_h = 92
    header_h = 74
    pad_y = 32
    strip_h = max(236, pad_y * 2 + header_h + len(lines) * line_h)
    y0 = (HEIGHT - strip_h) // 2

    draw.rectangle([0, y0, WIDTH, y0 + strip_h], fill=BG_STRIP)
    img.paste(avatar, (36, y0 + pad_y), avatar)

    x_tx = 232
    draw.text((x_tx, y0 + pad_y), speaker, font=FONT_NAME, fill=color)
    name_w = draw.textlength(speaker, font=FONT_NAME)
    draw.text((x_tx + name_w + 22, y0 + pad_y + 16), timestamp, font=FONT_TIME, fill=TEXT_MUTED)

    ty = y0 + pad_y + header_h
    for line in lines:
        draw.text((x_tx, ty), strip_non_bmp(line), font=FONT_MSG, fill=TEXT_NORMAL)
        ty += line_h
    return img


def build_ending_frame(text: str = "TO BE CONTINUED...") -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_BLACK)
    draw = ImageDraw.Draw(img)
    w1 = draw.textlength(text, font=FONT_END_BIG)
    draw.text(((WIDTH - w1) / 2, HEIGHT / 2 - 70), text, font=FONT_END_BIG, fill=TEXT_WHITE)
    sub = "Subscribe for Part 2"
    w2 = draw.textlength(sub, font=FONT_END_SUB)
    draw.text(((WIDTH - w2) / 2, HEIGHT / 2 + 35), sub, font=FONT_END_SUB, fill=(250, 166, 26))
    return img


def render_package(package_path: Path, out_mp4: Path) -> Path:
    pkg = json.loads(package_path.read_text(encoding="utf-8"))
    scenes = pkg.get("scenes", [])
    if not scenes:
        raise ValueError("Package has no scenes")

    avatars = {k: make_circle_avatar(ASSETS_DIR / v["avatar"], 172) for k, v in CHARACTERS.items()}
    default_avatar = avatars["toast"]

    timeline: list[tuple[Image.Image, float, Path, float]] = []
    hour, minute = 1, 57

    for i, sc in enumerate(scenes):
        raw_speaker = sc.get("speaker", "Toast")
        key = raw_speaker.strip().lower()
        text = sc.get("text", "").strip()
        is_last = i == len(scenes) - 1

        if key == "system" or "TO BE CONTINUED" in text.upper():
            frame = build_ending_frame()
            dur = 5.5
            sfx_path = SFX_DIR / "vine_boom.wav"
            timeline.append((frame, dur, sfx_path, 0.8))
            continue

        meta = CHARACTERS.get(key, {"name": raw_speaker, "color": TEXT_WHITE, "avatar": "tost_avatar.jpg", "sfx": "msg_pop.wav"})
        av = avatars.get(key, default_avatar)

        wrapped = textwrap.wrap(text, width=26)
        chunks = [wrapped[j : j + 5] for j in range(0, max(1, len(wrapped)), 5)]

        next_speaker = scenes[i + 1].get("speaker", "").strip().lower() if i + 1 < len(scenes) else ""
        speaker_changes = next_speaker != key

        for c_idx, lines in enumerate(chunks):
            if i > 0 and i % 3 == 0 and c_idx == 0:
                minute += 1
                if minute >= 60:
                    minute = 0
                    hour += 1
            ts = f"Today at {hour}:{minute:02d} PM"
            chars = len("".join(lines).replace(" ", ""))
            dur = round(max(1.35, chars * 0.115 + (0.65 if (c_idx == len(chunks) - 1 and speaker_changes) else 0.0)), 2)

            req_sfx = sc.get("sfx", "")
            sfx_file = SFX_DIR / req_sfx if (req_sfx and (SFX_DIR / req_sfx).exists()) else (SFX_DIR / meta["sfx"])
            frame = build_discord_frame(av, meta["name"], meta["color"], ts, lines)
            timeline.append((frame, dur, sfx_file, 0.85))

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        concat_lines = []
        audio_events = []
        t_cursor = 0.0

        for idx, (frame, dur, sfx_path, gain) in enumerate(timeline):
            img_path = tmp_dir / f"sc_{idx:04d}.png"
            frame.save(img_path)
            concat_lines.append(f"file '{img_path.as_posix()}'")
            concat_lines.append(f"duration {dur}")
            audio_events.append((t_cursor, sfx_path, gain))
            t_cursor += dur

        last_img = tmp_dir / f"sc_{len(timeline) - 1:04d}.png"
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

    print(f"Rendered Toast Beluga MP4 ({t_cursor:.1f}s) -> {out_mp4}")
    return out_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Toast the Dog MP4 from package.json")
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    render_package(args.package, args.out)


if __name__ == "__main__":
    main()
