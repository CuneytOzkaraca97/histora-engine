"""Cloud nightly orchestrator for Histora Originals, Penny Professor, and Toast the Dog."""

import argparse
import json
import os
import subprocess
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from elevenlabs_tts import generate_speech
from rules import (
    ISTANBUL_TZ,
    RETENTION_RULES_SUMMARY,
    TOAST_APPROVED_IDEAS,
    get_active_slots,
    get_daily_voice_pack_item,
    get_hook_type,
    lint_title,
)
from youtube_upload import upload_video

ROOT = Path(__file__).resolve().parent.parent
HISTORA_DIR = ROOT / "histora-engine-main" / "histora-3d"
VOICE_PACK_DIR = ROOT / "Hazır Ses Paketleri" / "Yeni Ses Paketi 8 Video (Jason-Adrian take1)"
load_dotenv(ROOT / ".env")


def run_cmd(cmd: list[str], cwd: Path = ROOT) -> None:
    print(f"$ {' '.join(cmd)}")
    subprocess.run(cmd, cwd=str(cwd), check=True)


def call_llm(prompt: str) -> dict:
    """Call Gemini or Anthropic API and parse JSON response."""
    gemini_key = os.environ.get("GEMINI_API_KEY", "").strip()
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()

    if gemini_key:
        import requests
        import time
        models_to_try = ["gemini-flash-lite-latest", "gemini-flash-latest", "gemini-2.5-flash", "gemini-2.0-flash"]
        try:
            m_resp = requests.get(
                f"https://generativelanguage.googleapis.com/v1beta/models?key={gemini_key}",
                timeout=30,
            )
            if m_resp.status_code == 200:
                available = [
                    m["name"].replace("models/", "")
                    for m in m_resp.json().get("models", [])
                    if "generateContent" in m.get("supportedGenerationMethods", [])
                    and "gemini" in m["name"].lower()
                    and not any(x in m["name"].lower() for x in ("tts", "image", "audio", "robotics", "embedding", "veo", "gemma"))
                ]
                if available:
                    flash_first = [m for m in available if "flash" in m.lower()]
                    others = [m for m in available if m not in flash_first]
                    ordered = [m for m in models_to_try if m in available] + [m for m in flash_first + others if m not in models_to_try]
                    models_to_try = ordered[:10]
        except Exception as exc:
            print(f"[LLM] model list error: {exc}")

        last_err = None
        for model_name in models_to_try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={gemini_key}"
            for attempt in range(2):
                try:
                    resp = requests.post(
                        url,
                        json={
                            "contents": [{"parts": [{"text": prompt}]}],
                            "generationConfig": {"responseMimeType": "application/json"},
                        },
                        timeout=60,
                    )
                except requests.RequestException as exc:
                    print(f"[LLM] {model_name} (try {attempt + 1}) -> exception: {exc}")
                    last_err = exc
                    if attempt == 0:
                        time.sleep(2)
                        continue
                    break
                print(f"[LLM] {model_name} (try {attempt + 1}) -> {resp.status_code}")
                if resp.status_code == 200:
                    text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                    return json.loads(text)
                print(f"[LLM] {model_name} body: {resp.text[:250]}")
                last_err = resp
                if resp.status_code in (429, 500, 502, 503, 504) and attempt == 0:
                    time.sleep(3)
                    continue
                break
        if isinstance(last_err, Exception):
            raise last_err
        last_err.raise_for_status()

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


def generate_story_with_llm(slot: str, hook_type: str, topic: str | None = None) -> dict:
    if slot == "toast_beluga":
        idea = topic or TOAST_APPROVED_IDEAS[datetime.now(ISTANBUL_TZ).day % len(TOAST_APPROVED_IDEAS)]
        prompt = (
            f"Create a fast-paced Beluga-style Discord comedy video package for 'Toast the Dog' on topic: '{idea}'. "
            "Rules: 1) NO 'TO BE CONTINUED' and NO 'Subscribe' anywhere. "
            "2) Short punchy messages (3-8 words each), rapid back-and-forth between Toast, HackerDog, Nugget, MamaToast, Mr. Woof, Bella. "
            "3) Mix 'location' scenes ({type:'location', location:'classroom'|'bedroom'|'living_room', actors:[...], caption:'...'}), "
            "'sys' scenes, 'meme' scenes ({type:'meme', meme:'shocked_pug_meme.jpg'|'laughing_shiba_meme.jpg'|'toast_meme.jpg'|'baby_toast_bath.jpg'}), "
            "and 'chat' scenes. Use real SFX: toast_pop.wav, hacker_pop.wav, nugget_pop.wav, msg_pop.wav, woof_pop.wav, vine_boom.wav, discord_join.wav, error_beep.wav, success_chime.wav. "
            "Return valid JSON with keys: key, channel ('toast'), title, description, tags (list), scenes (list)."
        )
        return call_llm(prompt)

    prompt = (
        f"Generate a complete YouTube automation package for slot='{slot}', hook_type='{hook_type}'"
        + (f", topic='{topic}'" if topic else "")
        + f".\n{RETENTION_RULES_SUMMARY}\n"
        "Follow kanal-komutlari-ve-kararlari.md (TITLE RULES v2, HOOK PLAN v2, LOOP RULE for Shorts). "
        "Note on Ataturk if relevant: blond hair, thick eyebrows, period uniform, NO blue tint around eyes. "
        "Return valid JSON with keys: key, channel (histora|penny), title, description, tags (list), script, "
        "is_horizontal (bool), thumb_badge, thumb_l1, thumb_l2, thumb_gold, thumb_punch."
    )
    return call_llm(prompt)


def run_map_2d_test(upload: bool = False, privacy: str = "private", dry_run: bool = False) -> None:
    """Run the 2D conquest map test pipeline and optionally upload to Histora Originals."""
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

    if upload:
        upload_video(
            channel_key="histora",
            video_path=out_mp4,
            title="Kanije 1601: CROSSING the Border #history #shorts",
            description="2D map conquest automation test.",
            tags=["history shorts", "animated history", "cartoon history", "histora originals"],
            privacy=privacy,
            dry_run=dry_run,
        )


def run_voice_pack_daily(upload: bool = False, privacy: str = "private", dry_run: bool = False) -> None:
    """Use one of the 8 pre-recorded take-1 MP3 files (zero ElevenLabs credit spent)."""
    item = get_daily_voice_pack_item()
    mp3_path = VOICE_PACK_DIR / item["file"]
    if not mp3_path.exists():
        raise FileNotFoundError(f"Pre-recorded MP3 not found: {mp3_path}")
    print(f"Selected daily voice pack item: {item['code']} ({item['channel']}) -> {mp3_path.name}")
    if dry_run:
        print(f"[DRY RUN] Would align & render {item['code']} using {mp3_path.name}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Nightly YouTube cloud automation runner.")
    parser.add_argument(
        "--slot",
        default="auto",
        help="auto | slot3_histora_short | slot5_histora_video | finans_short | finans_concept | toast_beluga | voice_pack_daily | map_2d_test",
    )
    parser.add_argument("--topic", default=None)
    parser.add_argument("--privacy", default=os.environ.get("YT_PRIVACY", "private"))
    parser.add_argument("--upload", action="store_true", help="Upload output to YouTube")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    now = datetime.now(ISTANBUL_TZ)
    hook_type = get_hook_type(now)

    if args.slot == "map_2d_test":
        run_map_2d_test(upload=args.upload, privacy=args.privacy, dry_run=args.dry_run)
        return

    if args.slot == "voice_pack_daily":
        run_voice_pack_daily(upload=args.upload, privacy=args.privacy, dry_run=args.dry_run)
        return

    slots = get_active_slots(now) if args.slot == "auto" else [args.slot]
    print(f"Running slots for {now.isoformat()} (hook={hook_type}): {slots}")

    for slot in slots:
        pkg = generate_story_with_llm(slot, hook_type, args.topic)
        if slot == "toast_beluga":
            out_dir = ROOT / "work" / f"toast_{pkg['key']}"
            out_dir.mkdir(parents=True, exist_ok=True)
            pkg_path = out_dir / "package.json"
            pkg_path.write_text(json.dumps(pkg, indent=2, ensure_ascii=False), encoding="utf-8")
            out_mp4 = ROOT / "out" / f"toast_{pkg['key']}.mp4"
            if not args.dry_run:
                run_cmd(["python", "automation/toast/render_from_package.py", "--package", str(pkg_path), "--out", str(out_mp4)])
                if args.upload:
                    upload_video(
                        channel_key="toast",
                        video_path=out_mp4,
                        title=pkg["title"],
                        description=pkg["description"],
                        tags=pkg.get("tags", []),
                        privacy=args.privacy,
                        dry_run=args.dry_run,
                    )
            else:
                print(f"[DRY RUN] Prepared Toast package -> {pkg_path} | Title: {pkg['title']}")
            continue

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
            if args.upload:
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
