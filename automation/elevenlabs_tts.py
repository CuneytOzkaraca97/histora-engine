"""ElevenLabs TTS generator enforcing channel voice rules and NO WHISPERING policy."""

import argparse
import os
import re
from pathlib import Path
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

BANNED_VOICES = {"8Ln42OXYupYsag45MAUy"}  # Jay Wayne - never use

CHANNEL_VOICES = {
    "histora": ("Adrian", "eQ3CIG9xw3bKocVQVkg2"),
    "penny": ("Jason", "FmtiHEcHpocK7YiZwa46"),
}

DEFAULT_MODEL = "eleven_v4"


def sanitize_script(text: str) -> str:
    """Enforce NO WHISPERING rule: replace [whispers] with [cautiously] and clean spacing."""
    cleaned = re.sub(r"\[whispers?\]", "[cautiously]", text, flags=re.IGNORECASE)
    cleaned = re.sub(r"\[whispering\]", "[cautiously]", cleaned, flags=re.IGNORECASE)
    return cleaned.strip()


def generate_speech(
    text: str,
    out_path: Path,
    channel: str | None = None,
    voice_id: str | None = None,
    model_id: str = DEFAULT_MODEL,
) -> Path:
    api_key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY is not set in environment or .env")

    if not voice_id:
        if not channel or channel not in CHANNEL_VOICES:
            raise ValueError(f"Provide --voice-id or --channel in {list(CHANNEL_VOICES)}")
        voice_name, voice_id = CHANNEL_VOICES[channel]
    else:
        voice_name = voice_id

    if voice_id in BANNED_VOICES:
        raise ValueError(f"Voice ID {voice_id} is banned by channel rules.")

    clean_text = sanitize_script(text)
    char_count = len(clean_text)

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }
    payload = {
        "text": clean_text,
        "model_id": model_id,
        "voice_settings": {
            "stability": 0.45,
            "similarity_boost": 0.78,
            "style": 0.35,
            "use_speaker_boost": True,
        },
    }

    resp = requests.post(url, headers=headers, json=payload, timeout=120)
    if resp.status_code != 200:
        raise RuntimeError(f"ElevenLabs API error {resp.status_code}: {resp.text[:400]}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(resp.content)
    print(f"Generated TTS ({voice_name}, {model_id}, {char_count} chars) -> {out_path}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate ElevenLabs TTS MP3 (1 take).")
    parser.add_argument("--channel", choices=list(CHANNEL_VOICES))
    parser.add_argument("--voice-id", default=None)
    parser.add_argument("--script", type=Path, required=True, help="Path to script.txt")
    parser.add_argument("--out", type=Path, required=True, help="Output MP3 path")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    args = parser.parse_args()

    text = args.script.read_text(encoding="utf-8")
    generate_speech(
        text=text,
        out_path=args.out,
        channel=args.channel,
        voice_id=args.voice_id,
        model_id=args.model,
    )


if __name__ == "__main__":
    main()
