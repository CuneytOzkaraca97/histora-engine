"""Render Video 3: Toast's 90-Second Math Test (Revised with Nugget, HackerDog & Mr. Woof, v8 Standard)."""

import os
import struct
import subprocess
import wave
from dataclasses import dataclass, field
from typing import Literal

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1280, 720
FPS = 30
SAMPLE_RATE = 44100

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SFX_DIR = os.path.join(ASSETS_DIR, "sfx")
OUTPUT_PATH = os.path.join(BASE_DIR, "output", "video3_math_test.mp4")

BG_PURE_BLACK = (0, 0, 0)
BG_CHAT = (54, 57, 63)         # #36393f
BG_DARKER = (47, 49, 54)       # #2f3136
BG_INPUT = (64, 68, 75)        # #40444b
TEXT_NORMAL = (220, 221, 222)  # #dcddde
TEXT_MUTED = (142, 146, 151)   # #8e9297
TEXT_WHITE = (255, 255, 255)
STATUS_GREEN = (59, 165, 93)   # #3ba55d
COLOR_TOAST = (255, 255, 255)
COLOR_NUGGET = (87, 242, 135)  # #57f287
COLOR_HACKER = (237, 66, 69)   # #ed4245
COLOR_WOOF = (250, 166, 26)    # #faa61a (strict teacher amber)
COLOR_RED = (237, 66, 69)
COLOR_BLUE = (88, 101, 242)


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = (
        ["segoeuib.ttf", "arialbd.ttf", "calibrib.ttf"]
        if bold
        else ["segoeui.ttf", "arial.ttf", "calibri.ttf"]
    )
    for name in candidates:
        p = os.path.join("C:\\Windows\\Fonts", name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


FONT_NAME = load_font(54, bold=True)
FONT_TIME = load_font(34, bold=False)
FONT_MSG = load_font(76, bold=False)
FONT_TYPING = load_font(40, bold=False)
FONT_TIMER = load_font(38, bold=True)
FONT_WORD_FOCUS = load_font(74, bold=True)
FONT_UI_TITLE = load_font(44, bold=True)
FONT_UI_BODY = load_font(34, bold=True)
FONT_GRADE = load_font(120, bold=True)
FONT_EMOJI_44 = ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", 68)
FONT_EMOJI_BIG = ImageFont.truetype("C:/Windows/Fonts/seguiemj.ttf", 104)


def is_emoji_char(ch: str) -> bool:
    cp = ord(ch)
    return cp >= 0x1F300 or cp in (0x2764, 0xFE0F)


def is_emoji_only(text: str) -> bool:
    stripped = text.strip()
    return bool(stripped) and all(is_emoji_char(c) or c.isspace() for c in stripped)


def draw_text_emoji(
    draw: ImageDraw.ImageDraw,
    xy: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
    emoji_font: ImageFont.FreeTypeFont = FONT_EMOJI_44,
) -> float:
    x, y = xy
    buf = ""
    total_w = 0.0
    for ch in text:
        if is_emoji_char(ch):
            if buf:
                draw.text((x + total_w, y), buf, font=font, fill=fill)
                total_w += draw.textlength(buf, font=font)
                buf = ""
            if ord(ch) != 0xFE0F:
                draw.text((x + total_w, y + 4), ch, font=emoji_font, embedded_color=True)
                total_w += draw.textlength(ch, font=emoji_font) + 4
        else:
            buf += ch
    if buf:
        draw.text((x + total_w, y), buf, font=font, fill=fill)
        total_w += draw.textlength(buf, font=font)
    return total_w


def measure_text_emoji(
    text: str,
    font: ImageFont.FreeTypeFont,
    emoji_font: ImageFont.FreeTypeFont = FONT_EMOJI_44,
) -> float:
    dummy = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w = 0.0
    for ch in text:
        if is_emoji_char(ch):
            if ord(ch) != 0xFE0F:
                w += dummy.textlength(ch, font=emoji_font) + 4
        else:
            w += dummy.textlength(ch, font=font)
    return w


def make_circle_avatar(path: str, size: int = 144) -> Image.Image:
    img = Image.open(path).convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size, size), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


AVATARS_144 = {
    "Toast": make_circle_avatar(os.path.join(ASSETS_DIR, "tost_avatar.jpg"), 172),
    "Nugget": make_circle_avatar(os.path.join(ASSETS_DIR, "nugget_avatar.jpg"), 172),
    "HackerDog": make_circle_avatar(os.path.join(ASSETS_DIR, "hacker_avatar.jpg"), 172),
    "Mr. Woof": make_circle_avatar(os.path.join(ASSETS_DIR, "mr_woof_avatar.jpg"), 172),
}

AVATARS_104 = {
    "Toast": make_circle_avatar(os.path.join(ASSETS_DIR, "tost_avatar.jpg"), 104),
    "Nugget": make_circle_avatar(os.path.join(ASSETS_DIR, "nugget_avatar.jpg"), 104),
    "HackerDog": make_circle_avatar(os.path.join(ASSETS_DIR, "hacker_avatar.jpg"), 104),
    "Mr. Woof": make_circle_avatar(os.path.join(ASSETS_DIR, "mr_woof_avatar.jpg"), 104),
}

SPEAKER_COLORS = {
    "Toast": COLOR_TOAST,
    "Nugget": COLOR_NUGGET,
    "HackerDog": COLOR_HACKER,
    "Mr. Woof": COLOR_WOOF,
}

TOAST_PORTRAIT_260 = make_circle_avatar(os.path.join(ASSETS_DIR, "tost_avatar.jpg"), 260)
WOOF_PORTRAIT_240 = make_circle_avatar(os.path.join(ASSETS_DIR, "mr_woof_avatar.jpg"), 240)

DROPDOWN_DOGS = [
    ("Barkley", make_circle_avatar(os.path.join(ASSETS_DIR, "toast_meme.jpg"), 64), (114, 137, 218)),
    ("GoodBoy99", make_circle_avatar(os.path.join(ASSETS_DIR, "nugget_avatar.jpg"), 64), (87, 242, 135)),
    ("Biscuit", make_circle_avatar(os.path.join(ASSETS_DIR, "baby_toast_bath.jpg"), 64), (254, 231, 92)),
    ("Rex", make_circle_avatar(os.path.join(ASSETS_DIR, "hacker_avatar.jpg"), 64), (237, 66, 69)),
    ("Puddles", make_circle_avatar(os.path.join(ASSETS_DIR, "mama_toast_avatar.jpg"), 64), (235, 69, 158)),
    ("Waffles", make_circle_avatar(os.path.join(ASSETS_DIR, "laughing_shiba_meme.jpg"), 64), (87, 242, 135)),
    ("SirBarks", make_circle_avatar(os.path.join(ASSETS_DIR, "shocked_pug_meme.jpg"), 64), (255, 255, 255)),
    ("Luna", make_circle_avatar(os.path.join(ASSETS_DIR, "tost_avatar.jpg"), 64), (153, 170, 181)),
    ("Coco", make_circle_avatar(os.path.join(ASSETS_DIR, "toast_meme.jpg"), 64), (254, 231, 92)),
    ("Chonk", make_circle_avatar(os.path.join(ASSETS_DIR, "nugget_avatar.jpg"), 64), (87, 242, 135)),
    ("Pickles", make_circle_avatar(os.path.join(ASSETS_DIR, "baby_toast_bath.jpg"), 64), (114, 137, 218)),
    ("Mr. Woof", make_circle_avatar(os.path.join(ASSETS_DIR, "mr_woof_avatar.jpg"), 64), COLOR_WOOF),
]


def read_wav_mono(path: str) -> list[float]:
    with wave.open(path, "rb") as wf:
        raw = wf.readframes(wf.getnframes())
    count = len(raw) // 2
    ints = struct.unpack(f"<{count}h", raw)
    return [x / 32768.0 for x in ints]


SFX_CACHE = {
    name: read_wav_mono(os.path.join(SFX_DIR, fname))
    for name, fname in {
        "pop": "msg_pop.wav",
        "toast_pop": "toast_pop.wav",
        "nugget_pop": "nugget_pop.wav",
        "hacker_pop": "hacker_pop.wav",
        "woof_pop": "woof_pop.wav",
        "discord_join": "discord_join.wav",
        "boom": "vine_boom.wav",
        "error": "error_beep.wav",
        "chime": "success_chime.wav",
        "bgm_tense": "bgm_tense.wav",
        "bgm_wholesome": "bgm_wholesome.wav",
        "typing_agg": "typing_aggressive.wav",
        "typing_norm": "typing_normal.wav",
    }.items()
}


@dataclass
class ChatMessage:
    speaker: str
    lines: list[str]
    timestamp: str = "1:58 PM"


@dataclass
class Scene:
    kind: Literal[
        "strip",
        "system",
        "members_dropdown",
        "typing",
        "classroom",
        "under_desk",
        "test_paper",
        "cliffhanger",
    ]
    duration: float
    msgs: list[ChatMessage] = field(default_factory=list)
    typing_who: str = ""
    typing_aggressive: bool = False
    sfx_events: list[tuple[float, str, float]] = field(default_factory=list)
    zoom: str = "none"
    bgm_mode: str = "tense"
    extra: dict = field(default_factory=dict)
    show_timer: bool = True
    keep_exact_dur: bool = False


def build_script() -> list[Scene]:
    s: list[Scene] = []
    cur_bgm = "tense"

    def char_sfx(speaker: str) -> str:
        if speaker == "Toast":
            return "toast_pop"
        if speaker == "Nugget":
            return "nugget_pop"
        if speaker == "HackerDog":
            return "hacker_pop"
        if speaker == "Mr. Woof":
            return "woof_pop"
        return "pop"

    def say(
        speaker: str,
        lines: list[str],
        ts: str,
        dur_each: float = 0.68,
        last_dur: float = 1.25,
        sfx_first: str = "",
        zoom_last: str = "none",
    ):
        base_sfx = sfx_first or char_sfx(speaker)
        for i in range(len(lines)):
            is_last = i == len(lines) - 1
            d = last_dur if is_last else dur_each
            msg = ChatMessage(speaker, lines[: i + 1], timestamp=ts)
            ev = [(0.0, base_sfx if i == 0 else char_sfx(speaker), 1.2)]
            s.append(Scene("strip", d, msgs=[msg], sfx_events=ev, zoom=(zoom_last if is_last else "none"), bgm_mode=cur_bgm))

    def sys(actor: str, action: str, dur: float = 1.3, sfx: str = "discord_join"):
        s.append(Scene("system", dur, sfx_events=[(0.05, sfx, 1.15)], bgm_mode=cur_bgm, extra={"actor": actor, "action": action}))

    def typing(who: str, dur: float = 1.0, aggressive: bool = False):
        sfx_name = "typing_agg" if aggressive else "typing_norm"
        s.append(Scene("typing", dur, typing_who=who, typing_aggressive=aggressive, sfx_events=[(0.0, sfx_name, 0.85)], bgm_mode=cur_bgm))

    # --- 0:00 | Discord Hook First -> Classroom -> Back to Question ---
    say("Toast", ["NUGGET", "QUICK", "what is 7 x 8"], "1:57 PM", dur_each=0.45, last_dur=1.0, sfx_first="boom", zoom_last="snap")
    say("Nugget", ["huh??", "for what"], "1:57 PM", dur_each=0.48, last_dur=1.0)
    say("Toast", ["I'm in the math test."], "1:58 PM", last_dur=1.2, sfx_first="boom", zoom_last="in")

    s.append(Scene("classroom", 1.7, sfx_events=[(0.0, "boom", 1.15)], zoom="in", bgm_mode=cur_bgm, extra={"board": "7 x 8 = ?", "caption": "90 seconds. Mr. Woof is watching.", "show_teacher": True, "toast_present": True}, keep_exact_dur=True))

    # --- Asking Nugget ---
    say("Toast", ["NUGGET", "what is 7 x 8"], "1:58 PM", dur_each=0.5, last_dur=1.1, zoom_last="snap")
    say("Nugget", ["easy", "its a lot"], "1:58 PM", dur_each=0.5, last_dur=1.1)
    say("Toast", ["i need a NUMBER"], "1:58 PM", last_dur=1.1, zoom_last="snap")
    say("Nugget", ["ok", "7"], "1:58 PM", dur_each=0.45, last_dur=1.0)
    say("Toast", ["thats from", "the question"], "1:59 PM", dur_each=0.5, last_dur=1.1)
    say("Nugget", ["so its", "half right"], "1:59 PM", dur_each=0.5, last_dur=1.1)
    say("Toast", ["if i fail", "mom takes my phone"], "1:59 PM", dur_each=0.55, last_dur=1.2)
    say("Nugget", ["wait", "then who do i text"], "1:59 PM", dur_each=0.55, last_dur=1.15)

    s.append(Scene("under_desk", 1.85, sfx_events=[(0.0, "pop", 1.0)], zoom="in", bgm_mode=cur_bgm))

    # --- Adding HackerDog ---
    sys("HackerDog", "was added by Nugget", dur=1.35)
    say("Nugget", ["my genius friend", "he hacks NASA"], "2:00 PM", dur_each=0.55, last_dur=1.15)
    say("HackerDog", ["hi", "whats a x"], "2:00 PM", dur_each=0.5, last_dur=1.15)
    say("Toast", ["NUGGET"], "2:00 PM", last_dur=0.95, zoom_last="snap")
    say("HackerDog", ["is it a kiss", "7 kiss 8"], "2:00 PM", dur_each=0.55, last_dur=1.2)
    say("Toast", ["why are u my friends"], "2:01 PM", last_dur=1.25)

    s.append(Scene("classroom", 1.8, sfx_events=[(0.0, "boom", 1.15)], zoom="in", bgm_mode=cur_bgm, extra={"board": "NO PHONES.", "caption": "Mr. Woof is suspicious...", "show_teacher": True, "toast_present": True}))

    # --- Adding The Whole Class -> Cursor hovers 31 members -> Dropdown Scroll -> Mr. Woof! ---
    say("Toast", ["new plan", "adding", "THE WHOLE CLASS"], "2:01 PM", dur_each=0.48, last_dur=1.15, zoom_last="snap")
    s.append(Scene("members_dropdown", 3.25, sfx_events=[(0.05, "pop", 1.0), (0.60, "pop", 1.1), (2.15, "boom", 1.3)], bgm_mode=cur_bgm, keep_exact_dur=True))
    say("Nugget", ["bro", "you added everyone"], "2:01 PM", dur_each=0.5, last_dur=1.1)
    say("Toast", ["MORE BRAINS"], "2:02 PM", last_dur=1.0)

    say("Toast", ["welcome everyone!!", "quick question", "what is 7 x 8"], "2:02 PM", dur_each=0.5, last_dur=1.15)
    say("Nugget", ["toast", "toast look at the name"], "2:02 PM", dur_each=0.5, last_dur=1.15)
    say("Toast", ["not now nugget", "the new guy is typing"], "2:02 PM", dur_each=0.55, last_dur=1.2)

    typing("Mr. Woof", 1.15, aggressive=False)
    say("Mr. Woof", ["Yes."], "2:03 PM", last_dur=1.1, sfx_first="boom")
    say("Toast", ["yes u know??", "TELL ME"], "2:03 PM", dur_each=0.5, last_dur=1.1, zoom_last="snap")

    cur_bgm = "wholesome"
    say("Mr. Woof", ["56."], "2:03 PM", last_dur=1.25, sfx_first="chime")
    say("Toast", ["ur a LEGEND", "dont tell Mr. Woof", "❤️"], "2:03 PM", dur_each=0.5, last_dur=1.1, sfx_first="chime")

    cur_bgm = "tense"
    say("Mr. Woof", ["I won't have to."], "2:04 PM", last_dur=1.45, sfx_first="boom", zoom_last="in")
    say("Nugget", ["goodbye toast", "can i have ur chair"], "2:04 PM", dur_each=0.6, last_dur=1.25)
    say("Toast", ["why", "what chair", "who is Mr. Woof?!"], "2:04 PM", dur_each=0.48, last_dur=1.2, zoom_last="snap")
    say("Mr. Woof", ["Look up, Toast."], "2:05 PM", last_dur=1.4, sfx_first="boom", zoom_last="in")

    # --- Time's Up & Test Paper ---
    s.append(Scene("classroom", 1.5, sfx_events=[(0.0, "boom", 1.2)], zoom="in", bgm_mode="none", extra={"board": "7 x 8 = ?", "caption": "00:02...", "show_teacher": True, "toast_present": True}))
    s.append(Scene("classroom", 1.6, sfx_events=[(0.0, "error", 1.2)], bgm_mode="none", extra={"board": "TIME'S UP.", "caption": "Pencils down.", "show_teacher": False, "toast_present": False}))
    s.append(Scene("test_paper", 2.6, sfx_events=[(0.05, "boom", 1.25)], zoom="in", bgm_mode="none"))

    s.append(Scene("cliffhanger", 4.5, sfx_events=[(0.0, "boom", 1.1)], bgm_mode="none", show_timer=False))
    return s


def apply_zoom(img: Image.Image, mode: str, progress: float) -> Image.Image:
    if mode == "none":
        return img
    scale = 1.0 + 0.08 * progress if mode == "in" else 1.05 - 0.05 * min(1.0, progress * 3.0)
    nw, nh = int(WIDTH * scale), int(HEIGHT * scale)
    resized = img.resize((nw, nh), Image.Resampling.BILINEAR)
    left = (nw - WIDTH) // 2
    top = (nh - HEIGHT) // 2
    return resized.crop((left, top, left + WIDTH, top + HEIGHT))


def draw_green_dot(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int = 11, bg=BG_CHAT):
    draw.ellipse((cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4), fill=bg)
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=STATUS_GREEN)


def draw_countdown_badge(draw: ImageDraw.ImageDraw, remaining_s: int):
    mins, secs = divmod(max(0, remaining_s), 60)
    txt = f"{mins:02d}:{secs:02d}"
    bg = (220, 48, 48) if remaining_s <= 35 else (28, 30, 34)
    draw.rounded_rectangle((WIDTH - 175, 22, WIDTH - 25, 84), radius=14, fill=bg, outline=(255, 255, 255), width=2)
    b = draw.textbbox((0, 0), txt, font=FONT_TIMER)
    tw = b[2] - b[0]
    draw.text((WIDTH - 100 - tw // 2, 31), txt, font=FONT_TIMER, fill=TEXT_WHITE)


def wrap_lines(text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split(" ")
    out, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if measure_text_emoji(test, font) <= max_w:
            cur = test
        else:
            if cur:
                out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out or [""]


def render_strip_frame(scene: Scene, t: float, rem_s: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_PURE_BLACK)
    draw = ImageDraw.Draw(img)

    m = scene.msgs[0]
    x_av, x_tx = 36, 232
    max_w = WIDTH - x_tx - 36

    rendered_lines: list[tuple[str, bool]] = []
    for ln in m.lines:
        if is_emoji_only(ln):
            rendered_lines.append((ln.strip(), True))
        else:
            for wl in wrap_lines(ln, FONT_MSG, max_w):
                rendered_lines.append((wl, False))

    # Safety clamp so oversized bursts never clip off 720p bottom
    if len(rendered_lines) > 5:
        rendered_lines = rendered_lines[-5:]

    content_h = 74 + sum(112 if big_em else 92 for _, big_em in rendered_lines)
    strip_h = min(HEIGHT - 40, max(280, content_h + 76))
    strip_top = (HEIGHT - strip_h) // 2
    strip_bot = strip_top + strip_h

    draw.rectangle((0, strip_top, WIDTH, strip_bot), fill=BG_CHAT)

    av_y = strip_top + 38
    av = AVATARS_144[m.speaker]
    name_col = SPEAKER_COLORS[m.speaker]

    img.paste(av, (x_av, av_y), av)
    draw_green_dot(draw, x_av + 144, av_y + 144, r=16, bg=BG_CHAT)

    draw.text((x_tx, av_y), m.speaker, font=FONT_NAME, fill=name_col)
    nw = draw.textlength(m.speaker, font=FONT_NAME)
    draw.text((x_tx + nw + 22, av_y + 16), m.timestamp, font=FONT_TIME, fill=TEXT_MUTED)

    ly = av_y + 74
    for wl, big_em in rendered_lines:
        if big_em:
            draw_text_emoji(draw, (x_tx, ly), wl, FONT_MSG, TEXT_NORMAL, FONT_EMOJI_BIG)
            ly += 112
        else:
            draw_text_emoji(draw, (x_tx, ly), wl, FONT_MSG, TEXT_NORMAL, FONT_EMOJI_44)
            ly += 92

    img = apply_zoom(img, scene.zoom, min(1.0, t / scene.duration))
    if scene.show_timer:
        draw_countdown_badge(ImageDraw.Draw(img), rem_s)
    return img


def render_system_frame(scene: Scene, t: float, rem_s: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_PURE_BLACK)
    draw = ImageDraw.Draw(img)
    actor = scene.extra["actor"]
    action = scene.extra["action"]

    strip_top, strip_bot = HEIGHT // 2 - 105, HEIGHT // 2 + 105
    draw.rectangle((0, strip_top, WIDTH, strip_bot), fill=BG_CHAT)

    av = AVATARS_104.get(actor, AVATARS_104["Toast"])
    img.paste(av, (75, HEIGHT // 2 - 52), av)
    draw.text((210, HEIGHT // 2 - 42), actor, font=FONT_NAME, fill=SPEAKER_COLORS.get(actor, TEXT_WHITE))
    draw.text((210, HEIGHT // 2 + 18), action, font=FONT_TYPING, fill=TEXT_MUTED)

    img = apply_zoom(img, scene.zoom, min(1.0, t / scene.duration))
    if scene.show_timer:
        draw_countdown_badge(ImageDraw.Draw(img), rem_s)
    return img


def render_typing_frame(scene: Scene, t: float, rem_s: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_PURE_BLACK)
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 230, WIDTH, 490), fill=BG_CHAT)
    box_y = HEIGHT // 2 - 46
    shake_x = int(4 * ((int(t * 24) % 3) - 1)) if scene.typing_aggressive else 0
    draw.rounded_rectangle((110 + shake_x, box_y, WIDTH - 110 + shake_x, box_y + 92), radius=16, fill=BG_INPUT)
    dots = "." * (int(t * 5) % 4)
    draw.text((145 + shake_x, box_y + 26), f"{scene.typing_who} is typing{dots}", font=FONT_TYPING, fill=TEXT_MUTED)
    if scene.show_timer:
        draw_countdown_badge(draw, rem_s)
    return img


def render_classroom_frame(scene: Scene, t: float, rem_s: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (218, 198, 165))
    draw = ImageDraw.Draw(img)

    # Chalkboard
    draw.rounded_rectangle((55, 45, 620, 320), radius=12, fill=(32, 74, 52), outline=(115, 76, 42), width=12)
    draw.text((95, 85), "MATH TEST", font=FONT_UI_TITLE, fill=TEXT_WHITE)
    draw.text((95, 165), scene.extra["board"], font=FONT_WORD_FOCUS, fill=(255, 235, 140))

    # Desk
    draw.rectangle((0, 500, WIDTH, HEIGHT), fill=(158, 114, 68))
    draw.rectangle((0, 488, WIDTH, 505), fill=(120, 82, 46))

    if scene.extra.get("toast_present", True):
        img.paste(TOAST_PORTRAIT_260, (370, 240), TOAST_PORTRAIT_260)
        # Paper on desk
        draw.polygon([(400, 525), (610, 525), (630, 595), (380, 595)], fill=TEXT_WHITE, outline=(190, 190, 190))

    if scene.extra.get("show_teacher", False):
        img.paste(WOOF_PORTRAIT_240, (945, 220), WOOF_PORTRAIT_240)
        draw.ellipse((942, 217, 1188, 463), outline=COLOR_WOOF, width=5)

    # Bottom caption pill
    cap = scene.extra.get("caption", "")
    if cap:
        cw = int(draw.textlength(cap, font=FONT_UI_BODY))
        cx = (WIDTH - cw) // 2
        draw.rounded_rectangle((cx - 28, 628, cx + cw + 28, 692), radius=14, fill=(24, 26, 30))
        draw.text((cx, 640), cap, font=FONT_UI_BODY, fill=TEXT_WHITE)

    img = apply_zoom(img, scene.zoom, min(1.0, t / scene.duration))
    if scene.show_timer:
        draw_countdown_badge(ImageDraw.Draw(img), rem_s)
    return img


def render_under_desk_frame(scene: Scene, t: float, rem_s: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (82, 56, 34))
    draw = ImageDraw.Draw(img)
    draw.rectangle((0, 0, WIDTH, 140), fill=(165, 122, 74))

    cap = "under the desk"
    cw = int(draw.textlength(cap, font=FONT_UI_BODY))
    draw.rounded_rectangle((WIDTH // 2 - cw // 2 - 24, 38, WIDTH // 2 + cw // 2 + 24, 102), radius=14, fill=(20, 22, 25))
    draw.text((WIDTH // 2 - cw // 2, 50), cap, font=FONT_UI_BODY, fill=TEXT_WHITE)

    img.paste(TOAST_PORTRAIT_260, (250, 270), TOAST_PORTRAIT_260)

    # Glowing phone screen
    draw.rounded_rectangle((740, 215, 975, 595), radius=28, fill=(22, 24, 28), outline=(70, 75, 85), width=4)
    draw.rounded_rectangle((758, 248, 957, 562), radius=18, fill=(138, 194, 246))
    draw.text((795, 368), "7 x 8??", font=FONT_UI_TITLE, fill=(20, 25, 35))

    img = apply_zoom(img, scene.zoom, min(1.0, t / scene.duration))
    if scene.show_timer:
        draw_countdown_badge(ImageDraw.Draw(img), rem_s)
    return img


def render_test_paper_frame(scene: Scene, t: float, rem_s: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (158, 114, 68))
    draw = ImageDraw.Draw(img)

    px1, py1, px2, py2 = 270, 50, 1010, 670
    draw.rounded_rectangle((px1, py1, px2, py2), radius=12, fill=TEXT_WHITE, outline=(210, 210, 210), width=3)

    draw.text((330, 110), "Name:", font=FONT_UI_TITLE, fill=(35, 35, 40))
    draw.line((480, 165, 880, 165), fill=(40, 40, 40), width=4)
    draw.text((525, 105), "56", font=FONT_UI_TITLE, fill=COLOR_BLUE)

    draw.text((330, 275), "7 x 8 =", font=FONT_UI_TITLE, fill=(35, 35, 40))
    draw.line((505, 330, 880, 330), fill=(40, 40, 40), width=4)
    draw.text((545, 270), "Toast", font=FONT_UI_TITLE, fill=COLOR_BLUE)

    if t > 0.45:
        draw.text((740, 430), "F", font=FONT_GRADE, fill=COLOR_RED)

    img = apply_zoom(img, scene.zoom, min(1.0, t / scene.duration))
    if scene.show_timer:
        draw_countdown_badge(ImageDraw.Draw(img), rem_s)
    return img


def render_cliffhanger_frame(scene: Scene, t: float, rem_s: int) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_PURE_BLACK)
    draw = ImageDraw.Draw(img)
    text = "TO BE CONTINUED..."
    b = draw.textbbox((0, 0), text, font=FONT_WORD_FOCUS)
    tw, th = b[2] - b[0], b[3] - b[1]
    draw.text(((WIDTH - tw) // 2, (HEIGHT - th) // 2 - 45), text, font=FONT_WORD_FOCUS, fill=COLOR_RED)
    sub = "Subscribe for Part 2"
    sub_font = load_font(46, bold=True)
    b2 = draw.textbbox((0, 0), sub, font=sub_font)
    draw.text(((WIDTH - (b2[2] - b2[0])) // 2, (HEIGHT - th) // 2 + 75), sub, font=sub_font, fill=TEXT_WHITE)
    return apply_zoom(img, "in", min(1.0, t / scene.duration))


def render_members_dropdown_frame(scene: Scene, t: float, rem_s: int) -> Image.Image:
    """Toast added 31 members -> cursor clicks '31 members' -> 1.5s scroll through dog list -> zoom on Mr. Woof."""
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_PURE_BLACK)
    draw = ImageDraw.Draw(img)

    # Top system strip
    strip_top = 80 if t >= 0.55 else HEIGHT // 2 - 105
    strip_bot = strip_top + 170
    draw.rectangle((0, strip_top, WIDTH, strip_bot), fill=BG_CHAT)

    av = AVATARS_104["Toast"]
    img.paste(av, (75, strip_top + 33), av)
    draw.text((210, strip_top + 32), "Toast", font=FONT_NAME, fill=COLOR_TOAST)
    pre = "added "
    link = "31 members"
    post = " to the group"
    x0 = 210
    y0 = strip_top + 96
    draw.text((x0, y0), pre, font=FONT_TYPING, fill=TEXT_MUTED)
    w_pre = draw.textlength(pre, font=FONT_TYPING)
    draw.text((x0 + w_pre, y0), link, font=FONT_TYPING, fill=(0, 175, 244))
    w_link = draw.textlength(link, font=FONT_TYPING)
    draw.line((x0 + w_pre, y0 + 42, x0 + w_pre + w_link, y0 + 42), fill=(0, 175, 244), width=3)
    draw.text((x0 + w_pre + w_link, y0), post, font=FONT_TYPING, fill=TEXT_MUTED)

    # Cursor animation (0.0 -> 0.55s moves to '31 members')
    if t < 0.75:
        p = min(1.0, t / 0.50)
        cx = int(950 + (x0 + w_pre + w_link * 0.5 - 950) * p)
        cy = int(560 + (y0 + 24 - 560) * p)
        pts = [(cx, cy), (cx, cy + 34), (cx + 10, cy + 26), (cx + 22, cy + 32)]
        draw.polygon(pts, fill=TEXT_WHITE, outline=(0, 0, 0))

    # Dropdown menu opens at t >= 0.60s
    if t >= 0.60:
        dd_x1, dd_y1, dd_x2, dd_y2 = 280, strip_bot + 14, 780, strip_bot + 420
        draw.rounded_rectangle((dd_x1, dd_y1, dd_x2, dd_y2), radius=16, fill=BG_DARKER, outline=(85, 90, 100), width=3)

        # Scroll from 0.60s to 2.10s (1.5s duration)
        row_h = 84
        visible_h = dd_y2 - dd_y1 - 24
        max_scroll = max(0, len(DROPDOWN_DOGS) * row_h - visible_h)
        scroll_p = min(1.0, max(0.0, (t - 0.60) / 1.50))
        scroll_y = int(max_scroll * scroll_p)

        # Render clipped rows into a sub-image
        list_img = Image.new("RGBA", (dd_x2 - dd_x1 - 16, visible_h), (*BG_DARKER, 255))
        ldraw = ImageDraw.Draw(list_img)
        for idx, (name, dog_av, col) in enumerate(DROPDOWN_DOGS):
            ry = idx * row_h - scroll_y
            if ry + row_h < 0 or ry > visible_h:
                continue
            is_woof = name == "Mr. Woof"
            if is_woof and t >= 2.10:
                ldraw.rounded_rectangle((8, ry + 4, list_img.width - 8, ry + row_h - 4), radius=12, fill=(92, 40, 42), outline=COLOR_RED, width=4)
            list_img.paste(dog_av, (20, ry + 10), dog_av)
            ldraw.text((104, ry + 18), name, font=FONT_UI_BODY, fill=col)

        img.paste(list_img.convert("RGB"), (dd_x1 + 8, dd_y1 + 12))

    # Zoom onto Mr. Woof at the end (t >= 2.10s)
    if t >= 2.10:
        zp = min(1.0, (t - 2.10) / 1.15)
        scale = 1.0 + 0.32 * zp
        nw, nh = int(WIDTH * scale), int(HEIGHT * scale)
        resized = img.resize((nw, nh), Image.Resampling.BILINEAR)
        # Focus slightly lower-center where Mr. Woof is
        left = int((nw - WIDTH) * 0.42)
        top = int((nh - HEIGHT) * 0.78)
        img = resized.crop((left, top, left + WIDTH, top + HEIGHT))

    if scene.show_timer:
        draw_countdown_badge(ImageDraw.Draw(img), rem_s)
    return img


RENDERERS = {
    "strip": render_strip_frame,
    "system": render_system_frame,
    "members_dropdown": render_members_dropdown_frame,
    "typing": render_typing_frame,
    "classroom": render_classroom_frame,
    "under_desk": render_under_desk_frame,
    "test_paper": render_test_paper_frame,
    "cliffhanger": render_cliffhanger_frame,
}


def build_soundtrack(scenes: list[Scene], total_dur: float, out_wav: str) -> None:
    total_samples = int(total_dur * SAMPLE_RATE) + SAMPLE_RATE
    mix = [0.0] * total_samples

    tense = SFX_CACHE["bgm_tense"]
    wholesome = SFX_CACHE["bgm_wholesome"]

    cur_t = 0.0
    for sc in scenes:
        start_idx = int(cur_t * SAMPLE_RATE)
        n_samp = int(sc.duration * SAMPLE_RATE)

        if sc.bgm_mode == "tense":
            for j in range(n_samp):
                if start_idx + j < total_samples:
                    mix[start_idx + j] += tense[(start_idx + j) % len(tense)] * 0.30
        elif sc.bgm_mode == "wholesome":
            for j in range(n_samp):
                if start_idx + j < total_samples:
                    mix[start_idx + j] += wholesome[(start_idx + j) % len(wholesome)] * 0.35

        for offset, sfx_name, gain in sc.sfx_events:
            ev_start = int((cur_t + offset) * SAMPLE_RATE)
            clip = SFX_CACHE[sfx_name]
            limit = n_samp if sfx_name.startswith("typing_") else len(clip)
            for j in range(min(len(clip), limit)):
                if ev_start + j < total_samples:
                    mix[ev_start + j] += clip[j] * gain
        cur_t += sc.duration

    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        buf = bytearray()
        for s in mix:
            clamped = max(-0.98, min(0.98, s))
            buf.extend(struct.pack("<h", int(clamped * 32767)))
        wf.writeframes(bytes(buf))


def main() -> None:
    scenes = build_script()
    for idx, sc in enumerate(scenes):
        if not sc.keep_exact_dur:
            sc.duration = round(sc.duration / 0.75, 2)
        if sc.kind == "strip":
            new_line = sc.msgs[0].lines[-1]
            chars = len(new_line.replace(" ", ""))
            is_last = not (
                idx + 1 < len(scenes)
                and scenes[idx + 1].kind == "strip"
                and len(scenes[idx + 1].msgs[0].lines) == len(sc.msgs[0].lines) + 1
            )
            smart_dur = max(1.35, chars * 0.115 + (0.65 if is_last else 0.0))
            sc.duration = round(max(sc.duration, smart_dur), 2)
    total_dur = sum(sc.duration for sc in scenes)
    test_dur = sum(sc.duration for sc in scenes[:-1])
    print(f"Total scenes: {len(scenes)}, total duration: {total_dur:.1f}s (test portion: {test_dur:.1f}s)")

    soundtrack_wav = os.path.join(BASE_DIR, "output", "soundtrack_v3_math.wav")
    build_soundtrack(scenes, total_dur, soundtrack_wav)

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS),
        "-i", "-",
        "-i", soundtrack_wav,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        OUTPUT_PATH,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    elapsed = 0.0
    for sc in scenes:
        n_frames = max(1, int(round(sc.duration * FPS)))
        renderer = RENDERERS[sc.kind]
        for f in range(n_frames):
            t_in_sc = f / FPS
            global_t = elapsed + t_in_sc
            rem_s = max(0, int(round(90.0 * (1.0 - min(1.0, global_t / max(1.0, test_dur - 3.0))))))
            frame = renderer(sc, t_in_sc, rem_s)
            proc.stdin.write(frame.tobytes())
        elapsed += sc.duration

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg exited with code {ret}")
    print("Video 3 rendered successfully:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
