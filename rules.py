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

TAKE1_PACK_ORDER = ["P1", "P2", "P3", "P4", "P5", "H1", "H2", "H5"]


def get_hook_type(dt: datetime | None = None) -> str:
    now = dt or datetime.now(ISTANBUL_TZ)
    return HOOK_TYPES_MOD3[now.day % 3]


def get_active_slots(dt: datetime | None = None) -> list[str]:
    now = dt or datetime.now(ISTANBUL_TZ)
    if now.day % 2 == 1:
        return ["slot3_histora_short", "slot5_histora_video"]
    return ["finans_short", "finans_concept"]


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
