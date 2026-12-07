"""Render a 90-120s Beluga-style 1280x720 30fps MP4 with varied apps, realistic locations, and meme clips."""

import argparse
import json
import math
import subprocess
import tempfile
import textwrap
import wave
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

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

CHARACTERS = {
    "toast": {"name": "Toast", "color": (255, 255, 255), "avatar": "tost_avatar.jpg", "sfx": "toast_pop.wav"},
    "hackerdog": {"name": "HackerDog", "color": (237, 66, 69), "avatar": "hacker_avatar.jpg", "sfx": "hacker_pop.wav"},
    "nugget": {"name": "Nugget", "color": (87, 242, 135), "avatar": "nugget_avatar.jpg", "sfx": "nugget_pop.wav"},
    "mamatoast": {"name": "MamaToast", "color": (235, 69, 158), "avatar": "mama_toast_avatar.jpg", "sfx": "msg_pop.wav"},
    "mr. woof": {"name": "Mr. Woof", "color": (250, 166, 26), "avatar": "mr_woof_avatar.jpg", "sfx": "woof_pop.wav"},
    "mr woof": {"name": "Mr. Woof", "color": (250, 166, 26), "avatar": "mr_woof_avatar.jpg", "sfx": "woof_pop.wav"},
    "daisy": {"name": "Daisy", "color": (255, 135, 210), "avatar": "daisy_avatar.jpg", "sfx": "msg_pop.wav"},
}

LOCATION_BGS = {
    "classroom": "classroom_bg.jpg",
    "bedroom": "bedroom_bg.jpg",
    "living_room": "living_room_bg.jpg",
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
FONT_CAPTION = load_font(40, bold=True)
FONT_BROWSER_TAB = load_font(24, bold=True)
FONT_BROWSER_BODY = load_font(34, bold=True)
FONT_BIG_NUM = load_font(76, bold=True)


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


def mix_audio(events: list[tuple[float, Path, float, float | None]], total_sec: float, out_wav: Path) -> None:
    n_samples = int(total_sec * SAMPLE_RATE) + SAMPLE_RATE
    buf = [0.0] * n_samples

    bgm = read_wav_mono(SFX_DIR / "bgm_tense.wav")
    if bgm:
        for i in range(n_samples):
            buf[i] += bgm[i % len(bgm)] * 0.11

    for start_sec, sfx_path, gain, max_dur in events:
        samples = read_wav_mono(sfx_path)
        if not samples:
            continue
        if max_dur is not None:
            samples = samples[: int(max_dur * SAMPLE_RATE)]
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
    shake_xy: tuple[int, int] = (0, 0),
) -> Image.Image:
    """Render Discord chat with grouped consecutive messages and NO red border."""
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_BLACK)
    draw = ImageDraw.Draw(img)

    visible = groups[-2:]
    line_h = 66
    block_heights = [max(145, 58 + len(g["lines"]) * line_h + 22) for g in visible]
    strip_h = min(HEIGHT - 30, sum(block_heights) + 32)
    y0 = (HEIGHT - strip_h) // 2

    sx, sy = shake_xy
    draw.rectangle([0, y0 + sy, WIDTH, y0 + strip_h + sy], fill=BG_STRIP)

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

    return img


def draw_location_scene(location: str, caption: str, avatars_big: dict, actors: list[str], progress: float = 0.0) -> Image.Image:
    bg_path = ASSETS_DIR / LOCATION_BGS.get(location, "classroom_bg.jpg")
    if bg_path.exists():
        base = Image.open(bg_path).convert("RGB").filter(ImageFilter.GaussianBlur(radius=1.0))
        base = ImageEnhance.Brightness(base).enhance(0.78)
        scale = 1.0 + 0.08 * progress
        tw, th = int(WIDTH * scale), int(HEIGHT * scale)
        resized = base.resize((tw, th), Image.Resampling.LANCZOS)
        img = resized.crop(((tw - WIDTH) // 2, (th - HEIGHT) // 2, (tw + WIDTH) // 2, (th + HEIGHT) // 2))
    else:
        img = Image.new("RGB", (WIDTH, HEIGHT), (32, 38, 52))

    draw = ImageDraw.Draw(img)
    n = max(1, min(3, len(actors)))
    xs = [WIDTH // 2] if n == 1 else ([390, 890] if n == 2 else [270, 640, 1010])

    for idx, actor_key in enumerate(actors[:3]):
        cx = xs[idx]
        cy = 340 + int(math.sin(progress * 6.0 + idx * 1.5) * 6)
        av = avatars_big.get(actor_key, avatars_big["toast"])
        draw.ellipse([cx - 102, cy - 102, cx + 102, cy + 102], fill=TEXT_WHITE)
        img.paste(av, (cx - 95, cy - 95), av)
        meta = CHARACTERS.get(actor_key, {"name": actor_key.title(), "color": TEXT_WHITE})
        nw = draw.textlength(meta["name"], font=FONT_TYPING)
        draw.rounded_rectangle([cx - nw / 2 - 16, cy + 112, cx + nw / 2 + 16, cy + 158], radius=12, fill=(20, 22, 28))
        draw.text((cx - nw / 2, cy + 116), meta["name"], font=FONT_TYPING, fill=meta["color"])

    if caption:
        draw.rectangle([70, HEIGHT - 105, WIDTH - 70, HEIGHT - 28], fill=(16, 18, 24), outline=TEXT_WHITE, width=3)
        cw = draw.textlength(caption, font=FONT_CAPTION)
        draw.text(((WIDTH - cw) / 2, HEIGHT - 88), caption, font=FONT_CAPTION, fill=TEXT_WHITE)

    return img


def draw_browser_math_frame(active_tab: int = 1, zoom: float = 1.0, focus_xy: tuple[float, float] = (0.5, 0.5)) -> Image.Image:
    canvas = Image.new("RGB", (WIDTH, HEIGHT), (32, 33, 36))
    d = ImageDraw.Draw(canvas)

    d.rectangle([0, 0, WIDTH, 66], fill=(32, 33, 36))
    t1_bg = (255, 255, 255) if active_tab == 1 else (53, 54, 58)
    t1_fg = (32, 33, 36) if active_tab == 1 else (200, 200, 205)
    t2_bg = (255, 255, 255) if active_tab == 2 else (53, 54, 58)
    t2_fg = (32, 33, 36) if active_tab == 2 else (200, 200, 205)

    d.rounded_rectangle([24, 12, 470, 68], radius=12, fill=t1_bg)
    d.text((48, 26), "Math Quiz - Score: 0/100", font=FONT_BROWSER_TAB, fill=t1_fg)
    d.rounded_rectangle([486, 12, 950, 68], radius=12, fill=t2_bg)
    d.text((510, 26), "mr_woof_bald_edit.png", font=FONT_BROWSER_TAB, fill=t2_fg)

    d.rectangle([0, 66, WIDTH, 118], fill=(241, 243, 244))
    d.rounded_rectangle([36, 74, WIDTH - 36, 110], radius=16, fill=(255, 255, 255))
    url = "https://school-math.edu/quiz/toast-submission" if active_tab == 1 else "file:///C:/Users/Toast/Desktop/mr_woof_bald_edit.png"
    d.text((56, 80), url, font=FONT_BROWSER_TAB, fill=(80, 84, 90))

    d.rectangle([0, 118, WIDTH, HEIGHT], fill=(250, 251, 253))
    if active_tab == 1:
        d.text((80, 150), "STUDENT: TOAST   |   GRADE: 0 / 100 (F)", font=FONT_CAPTION, fill=(215, 38, 56))
        problems = [
            "1)  2 + 2  =  22    [WRONG]",
            "2)  7 x 8  =  78    [WRONG]",
            "3)  15 - 6 =  10    [WRONG]",
            "4)  9 x 9  =  99    [WRONG]",
            "5)  10 / 2 =  102   [WRONG]",
        ]
        py = 235
        for p in problems:
            d.rounded_rectangle([76, py - 10, 920, py + 56], radius=10, fill=(255, 236, 238), outline=(225, 70, 80), width=3)
            d.text((100, py), p, font=FONT_BROWSER_BODY, fill=(175, 25, 40))
            py += 88
    else:
        d.text((80, 160), "SEARCH: how to pass math without studying", font=FONT_CAPTION, fill=(26, 115, 232))
        d.rounded_rectangle([80, 235, 1180, 640], radius=16, fill=(235, 238, 245), outline=(180, 185, 195), width=3)
        d.text((120, 275), "FILE PREVIEW: mr_woof_bald_edit.png", font=FONT_BROWSER_BODY, fill=(215, 38, 56))
        woof_p = ASSETS_DIR / "mr_woof_avatar.jpg"
        if woof_p.exists():
            wim = Image.open(woof_p).convert("RGB").resize((260, 260), Image.Resampling.LANCZOS)
            canvas.paste(wim, (490, 350))

    if zoom > 1.01:
        zw, zh = int(WIDTH / zoom), int(HEIGHT / zoom)
        cx, cy = int(WIDTH * focus_xy[0]), int(HEIGHT * focus_xy[1])
        x1 = max(0, min(WIDTH - zw, cx - zw // 2))
        y1 = max(0, min(HEIGHT - zh, cy - zh // 2))
        canvas = canvas.crop((x1, y1, x1 + zw, y1 + zh)).resize((WIDTH, HEIGHT), Image.Resampling.LANCZOS)
    return canvas


def draw_doggpt_frame(prompt_txt: str, answer_txt: str) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (32, 33, 35))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, WIDTH, 84], fill=(24, 25, 28))
    d.text((52, 22), "DogGPT 4o  -  Homework Helper", font=FONT_CAPTION, fill=(16, 163, 127))

    # User bubble
    d.rounded_rectangle([240, 130, WIDTH - 70, 250], radius=22, fill=(52, 53, 65))
    d.text((280, 148), "Toast:", font=FONT_TYPING, fill=(160, 200, 255))
    d.text((280, 192), strip_non_bmp(prompt_txt), font=FONT_BROWSER_BODY, fill=TEXT_WHITE)

    # DogGPT bubble
    d.rounded_rectangle([70, 300, WIDTH - 140, 560], radius=22, fill=(44, 46, 52), outline=(16, 163, 127), width=3)
    d.text((110, 322), "DogGPT:", font=FONT_TYPING, fill=(16, 163, 127))
    ty = 376
    for line in textwrap.wrap(strip_non_bmp(answer_txt), width=46)[:4]:
        d.text((110, ty), line, font=FONT_BROWSER_BODY, fill=TEXT_WHITE)
        ty += 48
    return img


def draw_bank_app_frame(balance: str, items: list[tuple[str, str]]) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (14, 22, 34))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([210, 42, WIDTH - 210, HEIGHT - 42], radius=34, fill=(22, 34, 52), outline=(65, 95, 135), width=5)
    d.text((270, 74), "ToastBank Mobile", font=FONT_TYPING, fill=(130, 185, 255))
    d.text((270, 125), balance, font=FONT_BIG_NUM, fill=(87, 242, 135) if not balance.startswith("-") else (237, 66, 69))
    d.text((270, 220), "Recent Activity", font=FONT_TYPING, fill=TEXT_MUTED)
    ry = 278
    for label, amt in items[:4]:
        d.rounded_rectangle([265, ry, WIDTH - 265, ry + 78], radius=14, fill=(32, 48, 72))
        d.text((290, ry + 20), label, font=FONT_BROWSER_BODY, fill=TEXT_WHITE)
        aw = d.textlength(amt, font=FONT_BROWSER_BODY)
        d.text((WIDTH - 295 - aw, ry + 20), amt, font=FONT_BROWSER_BODY, fill=(237, 66, 69))
        ry += 94
    return img


def draw_phone_call_frame(caller: str, avatars_big: dict, pulse: float) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (18, 22, 30))
    d = ImageDraw.Draw(img)
    key = caller.strip().lower()
    av = avatars_big.get(key, avatars_big["mamatoast"])
    ring_r = 108 + int(math.sin(pulse * 6) * 10)
    d.ellipse([WIDTH // 2 - ring_r, 175 - ring_r, WIDTH // 2 + ring_r, 175 + ring_r], outline=STATUS_GREEN, width=5)
    img.paste(av, (WIDTH // 2 - 95, 80), av)
    cw = d.textlength(caller, font=FONT_CAPTION)
    d.text(((WIDTH - cw) / 2, 310), caller, font=FONT_CAPTION, fill=TEXT_WHITE)
    sub = "Incoming Video Call..."
    sw = d.textlength(sub, font=FONT_TYPING)
    d.text(((WIDTH - sw) / 2, 368), sub, font=FONT_TYPING, fill=TEXT_MUTED)
    d.ellipse([400, 480, 510, 590], fill=(237, 66, 69))
    d.ellipse([770, 480, 880, 590], fill=(59, 165, 93))
    d.text((415, 608), "Decline", font=FONT_TIME, fill=TEXT_MUTED)
    d.text((785, 608), "Accept", font=FONT_TIME, fill=TEXT_MUTED)
    return img


def draw_photo_album_frame(photo_name: str, caption: str) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (24, 24, 28))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, WIDTH, 74], fill=(38, 38, 44))
    d.text((52, 18), "Photos  >  Embarrassing Memories", font=FONT_TYPING, fill=TEXT_WHITE)
    p = ASSETS_DIR / photo_name
    if p.exists():
        ph = Image.open(p).convert("RGB")
        pw, ph_h = ph.size
        nh = 460
        nw = int(nh * (pw / ph_h))
        ph = ph.resize((nw, nh), Image.Resampling.LANCZOS)
        img.paste(ph, ((WIDTH - nw) // 2, 110))
    if caption:
        cw = d.textlength(caption, font=FONT_CAPTION)
        d.text(((WIDTH - cw) / 2, 608), caption, font=FONT_CAPTION, fill=(255, 225, 130))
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


def extract_video_clip_frames(clip_path: Path, tmp_dir: Path, prefix: str) -> tuple[list[Path], float]:
    out_pat = tmp_dir / f"{prefix}_%04d.jpg"
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(clip_path), "-vf", f"fps={FPS},scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2", str(out_pat)],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    frames = sorted(tmp_dir.glob(f"{prefix}_*.jpg"))
    return frames, 1.0 / FPS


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
    avatars_big = {k: make_circle_avatar(ASSETS_DIR / v["avatar"], 190) for k, v in CHARACTERS.items()}
    groups: list[dict] = []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        # (frame_or_path, dur_sec, sfx_path_or_None, gain, max_sfx_dur)
        segments: list[tuple[Image.Image | Path, float, Path | None, float, float | None]] = []
        hour, minute = 1, 57

        for i, sc in enumerate(scenes):
            sc_type = sc.get("type", "chat").lower()
            raw_speaker = sc.get("speaker", "Toast")
            key = raw_speaker.strip().lower()
            text = sc.get("text", "").strip()

            if "TO BE CONTINUED" in text.upper() or "SUBSCRIBE" in text.upper():
                continue

            if sc_type == "browser_math":
                tab = sc.get("tab", 1)
                hold = float(sc.get("hold", 1.5))
                z0 = sc.get("zoom_from", 1.0)
                z1 = sc.get("zoom_to", 1.45)
                fxy = tuple(sc.get("focus", [0.42, 0.55]))
                sfx_p = resolve_sfx(sc.get("sfx", ""), "vine_boom.wav")
                if hold > 0:
                    segments.append((draw_browser_math_frame(tab, z0, fxy), hold, None, 0.0, None))
                for step in range(10):
                    z = z0 + (z1 - z0) * (step / 9.0)
                    segments.append((draw_browser_math_frame(tab, z, fxy), 0.16, sfx_p if step == 0 else None, 0.85, 1.5))
                continue

            if sc_type == "doggpt":
                sfx_p = resolve_sfx(sc.get("sfx", ""), "success_chime.wav")
                segments.append((draw_doggpt_frame(sc.get("prompt", ""), sc.get("answer", "")), float(sc.get("dur", 3.2)), sfx_p, 0.8, 1.5))
                continue

            if sc_type == "bank_app":
                sfx_p = resolve_sfx(sc.get("sfx", ""), "error_beep.wav")
                segments.append((draw_bank_app_frame(sc.get("balance", "$0.42"), sc.get("items", [])), float(sc.get("dur", 3.0)), sfx_p, 0.85, 1.5))
                continue

            if sc_type == "phone_call":
                caller = sc.get("caller", "MamaToast")
                sfx_p = resolve_sfx(sc.get("sfx", ""), "discord_join.wav")
                for step in range(8):
                    segments.append((draw_phone_call_frame(caller, avatars_big, step * 0.4), 0.25, sfx_p if step % 4 == 0 else None, 0.85, 1.0))
                continue

            if sc_type == "photo_album":
                sfx_p = resolve_sfx(sc.get("sfx", ""), "vine_boom.wav")
                segments.append((draw_photo_album_frame(sc.get("photo", "baby_toast_bath.jpg"), sc.get("caption", "")), float(sc.get("dur", 2.6)), sfx_p, 0.85, 1.5))
                continue

            if sc_type == "meme_video":
                clip_name = sc.get("clip", "raccoon_148.mp4")
                clip_path = MEMES_DIR / clip_name
                if clip_path.exists():
                    c_frames, f_dur = extract_video_clip_frames(clip_path, tmp_dir, f"mv_{i}")
                    c_wav = MEMES_DIR / (Path(clip_name).stem + ".wav")
                    for idx_f, cf in enumerate(c_frames):
                        segments.append((cf, f_dur, c_wav if idx_f == 0 else None, 0.95, 4.0))
                    continue

            if sc_type == "location":
                loc = sc.get("location", "classroom")
                actors = sc.get("actors", ["mr. woof", "toast", "daisy"])
                caption = sc.get("caption", text)
                sfx_p = resolve_sfx(sc.get("sfx", ""), "discord_join.wav")
                for step in range(9):
                    segments.append((draw_location_scene(loc, caption, avatars_big, actors, progress=step / 8.0), 0.24, sfx_p if step == 0 else None, 0.8, 1.5))
                continue

            if sc_type == "sys":
                sfx_p = resolve_sfx(sc.get("sfx", ""), "discord_join.wav")
                segments.append((draw_sys_frame(text), 1.35, sfx_p, 0.85, 1.5))
                continue

            if sc_type == "meme":
                meme_path = ASSETS_DIR / sc.get("meme", "shocked_pug_meme.jpg")
                if meme_path.exists():
                    for step in range(10):
                        segments.append((draw_meme_zoom_frame(meme_path, step / 9.0), 0.14, SFX_DIR / "vine_boom.wav" if step == 0 else None, 0.9, 1.5))
                    continue

            meta = CHARACTERS.get(key, {"name": raw_speaker, "color": TEXT_WHITE, "avatar": "tost_avatar.jpg", "sfx": "msg_pop.wav"})
            same_as_prev = bool(groups) and groups[-1]["key"] == (key if key in avatars else "toast")

            wrapped = textwrap.wrap(text, width=34)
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

            chars = len(text.replace(" ", ""))
            dur = round(max(1.35, min(2.7, chars * 0.072 + (0.30 if not same_as_prev else 0.0))), 2)
            sfx_path = resolve_sfx(sc.get("sfx", ""), meta["sfx"])
            # Never play long typing drones; cap any typing sound to 0.4s
            max_sfx = 0.40 if "typing" in sfx_path.name.lower() else 1.5

            if "boom" in sc.get("sfx", "").lower():
                shake_dur = 0.05
                for s_idx in range(5):
                    ang = s_idx * 2.2
                    ox = int(math.cos(ang) * (10 - s_idx * 2))
                    oy = int(math.sin(ang) * (7 - s_idx * 1.2))
                    segments.append((draw_chat_frame(groups, avatars, shake_xy=(ox, oy)), shake_dur, sfx_path if s_idx == 0 else None, 0.9, max_sfx))
                rem = max(0.75, round(dur - 5 * shake_dur, 2))
                segments.append((draw_chat_frame(groups, avatars), rem, None, 0.0, None))
            else:
                segments.append((draw_chat_frame(groups, avatars), dur, sfx_path, 0.85, max_sfx))

        t_total = sum(d for _, d, _, _, _ in segments)
        scale = min(1.65, 93.0 / t_total) if t_total < 92.0 else 1.0

        concat_lines = []
        audio_events = []
        t_cursor = 0.0

        for idx, (frame_or_path, dur, sfx_path, gain, max_sfx) in enumerate(segments):
            sdur = round(dur * scale, 3)
            if isinstance(frame_or_path, Path):
                img_path = frame_or_path
            else:
                img_path = tmp_dir / f"sc_{idx:04d}.jpg"
                frame_or_path.save(img_path, quality=92)
            concat_lines.append(f"file '{img_path.as_posix()}'")
            concat_lines.append(f"duration {sdur}")
            if sfx_path:
                audio_events.append((t_cursor, sfx_path, gain, max_sfx))
            t_cursor += sdur

        last_entry = segments[-1][0]
        last_img = last_entry if isinstance(last_entry, Path) else (tmp_dir / f"sc_{len(segments) - 1:04d}.jpg")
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

    print(f"Rendered Toast MP4 ({t_cursor:.1f}s) -> {out_mp4}")
    return out_mp4


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Toast the Dog MP4 from package.json")
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    render_package(args.package, args.out)


if __name__ == "__main__":
    main()
