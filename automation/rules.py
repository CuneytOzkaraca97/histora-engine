"""Centralized channel rules, schedule slot selection, and title/hook validators."""

from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

try:
    ISTANBUL_TZ = ZoneInfo("Europe/Istanbul")
except ZoneInfoNotFoundError:
    ISTANBUL_TZ = timezone(timedelta(hours=3))

HOOK_TYPES_MOD3 = {
    1: "curiosity_gap",
    2: "myth_bust",
    0: "number_shock",
}

FINANCE_CONCEPTS = [
    "Taxes", "Banks", "Interest", "Inflation", "Recessions",
    "Credit Scores", "Currency", "Investing", "Value", "Time",
]

TAKE1_PACK = [
    {"code": "P1", "channel": "penny", "file": "P1_Penny_Jason_take1.mp3"},
    {"code": "P2", "channel": "penny", "file": "P2_Rule72_Jason_take1.mp3"},
    {"code": "P3", "channel": "penny", "file": "P3_999_Jason_take1.mp3"},
    {"code": "P4", "channel": "penny", "file": "P4_Decoy_Jason_take1.mp3"},
    {"code": "P5", "channel": "penny", "file": "P5_1923_Jason_take1.mp3"},
    {"code": "H1", "channel": "histora", "file": "H1_Cleopatra_Adrian_take1.mp3"},
    {"code": "H2", "channel": "histora", "file": "H2_Oxford_Adrian_take1.mp3"},
    {"code": "H5", "channel": "histora", "file": "H5_Mammoth_Adrian_take1.mp3"},
]

TOAST_APPROVED_IDEAS = [
    "Don't Share Your Screen in Class",
    "I Left My Mic Unmuted in Voice Chat",
    "The Free Discord Nitro Trap",
    "Wrong Channel at 2 AM",
    "Toast Gets Admin For 60 Seconds",
    "Toast Asks Discord For Crush Advice in Class (Plot Twist)",
]

RETENTION_RULES_SUMMARY = """
Mandatory Retention & Strategy Rules (channel_strategy.md):
- Target Shorts duration: 32-48s (max 53s).
- 0-3s Hook: NO slow intros ('Did you know', 'In 1859', 'Today we will...'). Start with immediate shock/contrast/personal stake.
- 3-13s Bridge: Open a second curiosity micro-hook right after 3s ('But here is the crazy part...'). Visual change every 1.5-2.5s.
- Save the main answer for the last 6-8s.
- NEVER say 'Thanks for watching' or 'Subscribe'. End with a seamless loop back to frame 0 + a 1-sentence debate/comment prompt.
- NO WHISPERING: never use [whispers], use [cautiously] + '...' instead.
""".strip()


def get_hook_type(dt: datetime | None = None) -> str:
    now = dt or datetime.now(ISTANBUL_TZ)
    return HOOK_TYPES_MOD3[now.day % 3]


def get_active_slots(dt: datetime | None = None) -> list[str]:
    now = dt or datetime.now(ISTANBUL_TZ)
    if now.day % 2 == 1:
        return ["slot3_histora_short", "slot5_histora_video", "toast_beluga"]
    return ["finans_short", "finans_concept", "toast_beluga"]


def get_daily_voice_pack_item(dt: datetime | None = None) -> dict:
    now = dt or datetime.now(ISTANBUL_TZ)
    idx = (now.timetuple().tm_yday - 1) % len(TAKE1_PACK)
    return TAKE1_PACK[idx]


def lint_title(title: str, is_horizontal: bool = False) -> tuple[bool, list[str]]:
    """Validate TITLE RULES v2: <= 60 chars (core), 2-3 hashtags, CAPS keyword, no #shorts on 16:9."""
    issues: list[str] = []
    hashtags = [w for w in title.split() if w.startswith("#")]
    core_title = " ".join(w for w in title.split() if not w.startswith("#"))

    if len(core_title) > 60:
        issues.append(f"Core title too long ({len(core_title)} > 60 chars)")
    if not (2 <= len(hashtags) <= 3):
        issues.append(f"Expected 2-3 hashtags, got {len(hashtags)}")
    if is_horizontal and any(h.lower() == "#shorts" for h in hashtags):
        issues.append("Horizontal Slot 5 video must not include #shorts")
    if not any(w.isupper() and len(w) >= 2 and w.isalpha() for w in core_title.split()):
        issues.append("Title should contain at least one ALL-CAPS keyword matching the thumbnail")

    return (len(issues) == 0, issues)
