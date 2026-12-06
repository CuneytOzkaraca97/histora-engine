"""Cloud nightly orchestrator for Histora Originals, Penny Professor, and Toast the Dog."""

import argparse
import json
import os
import subprocess
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from elevenlabs_tts import generate_speech
from rules import ISTANBUL_TZ, get_active_slots, get_hook_type, lint_title
from youtube_upload import upload_video

ROOT = Path(__file__).resolve().parent.parent
HISTORA_DIR = ROOT / "histora-engine-main" / "histora-3d"
load_dotenv(ROOT / ".env")


def run_cmd(cmd: list[str], cwd: Path = ROOT) -> None:
    print(f"$ {' '.join(cmd)}")
    subprocess.run(cmd, cwd=str(cwd), check=True)


def generate_story_with_llm(slot: str, hook_type: str, topic: str | None = None) -> dict:
    """Call Gemini or Anthropic API to produce script, metadata, and scene config."""
    gemini_key = os.environ.get("GEMINI_API_KEY")
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY")

    prompt = (
        f"Generate a complete YouTube automation package for slot='{slot}', hook_type='{hook_type}'"
        + (f", topic='{topic}'" if topic else "")
        + ". Follow kanal-komutlari-ve-kararlari.md rules strictly (TITLE RULES v2, HOOK PLAN v2, "
        "NO WHISPERING, LOOP RULE for Shorts). Return valid JSON with keys: "
        "key, channel (histora|penny|toast), title, description, tags (list), script, "
        "is_horizontal (bool), thumb_badge, thumb_l1, thumb_l2, thumb_gold, thumb_punch."
    )

    if gemini_key:
        import requests
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={gemini_key}"
        resp = requests.post(
            url,
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"responseMimeType": "application/json"},
            },
            timeout=90,
        )
        resp.raise_for_status()
        text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(text)

    if anthropic_key:
        import requests
        resp = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": anthropic_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 4096,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=90,
        )
        resp.raise_for_status()
        text = resp.json()["content"][0]["text"]
        return json.loads(text)

    raise RuntimeError("Set GEMINI_API_KEY or ANTHROPIC_API_KEY in environment / GitHub Secrets.")


def run_map_2d_test(dry_run: bool = True) -> None:
    """Run the 2D conquest map test pipeline."""
    out_frames = ROOT / "work" / "map_2d_test"
    out_mp4 = ROOT / "out" / "map_2d_test.mp4"
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    run_cmd(["node", "automation/map_2d/render_map.mjs", "automation/map_2d/sample_conquest.json", str(out_frames)])
    run_cmd([
        "ffmpeg", "-y", "-framerate", "30",
        "-i", str(out_frames / "f%04d.jpg"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
        str(out_mp4),
    ])
    print(f"2D map test video ready: {out_mp4}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Nightly YouTube cloud automation runner.")
    parser.add_argument("--slot", default="auto", help="auto | slot3_histora_short | slot5_histora_video | finans_short | finans_concept | map_2d_test")
    parser.add_argument("--topic", default=None)
    parser.add_argument("--privacy", default=os.environ.get("YT_PRIVACY", "private"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    now = datetime.now(ISTANBUL_TZ)
    hook_type = get_hook_type(now)

    if args.slot == "map_2d_test":
        run_map_2d_test(dry_run=args.dry_run)
        return

    slots = get_active_slots(now) if args.slot == "auto" else [args.slot]
    print(f"Running slots for {now.isoformat()} (hook={hook_type}): {slots}")

    for slot in slots:
        pkg = generate_story_with_llm(slot, hook_type, args.topic)
        ok, issues = lint_title(pkg["title"], is_horizontal=pkg.get("is_horizontal", False))
        if not ok:
            print(f"[WARN] Title lint issues for {slot}: {issues}")

        story_dir = HISTORA_DIR / "web" / "stories" / pkg["key"]
        story_dir.mkdir(parents=True, exist_ok=True)
        script_path = story_dir / "script.txt"
        script_path.write_text(pkg["script"], encoding="utf-8")

        voice_path = story_dir / "voice.mp3"
        if not args.dry_run:
            generate_speech(text=pkg["script"], out_path=voice_path, channel=pkg["channel"])
            run_cmd(["python3", "tools/align.py", f"web/stories/{pkg['key']}/script.txt", f"web/stories/{pkg['key']}/voice.mp3", f"web/stories/{pkg['key']}/words.json"], cwd=HISTORA_DIR)
            run_cmd(["node", "tools/render.mjs", pkg["key"], f"work/fr_{pkg['key']}", "0-900"], cwd=HISTORA_DIR)
            run_cmd(["python3", "tools/audio.py", pkg["key"]], cwd=HISTORA_DIR)
            run_cmd(["bash", "tools/finish.sh", pkg["key"], pkg["title"]], cwd=HISTORA_DIR)

            mp4_path = HISTORA_DIR / "out" / f"{pkg['key']}.mp4"
            upload_video(
                channel_key=pkg["channel"],
                video_path=mp4_path,
                title=pkg["title"],
                description=pkg["description"],
                tags=pkg.get("tags", []),
                privacy=args.privacy,
                dry_run=args.dry_run,
            )
        else:
            print(f"[DRY RUN] Prepared {slot} -> {story_dir} | Title: {pkg['title']}")


if __name__ == "__main__":
    main()
