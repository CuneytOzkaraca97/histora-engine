"""One-time OAuth 2.0 helper to authorize a YouTube channel and store its refresh token."""

import argparse
import glob
import json
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/youtube.readonly",
]

ROOT = Path(__file__).resolve().parent.parent
TOKENS_DIR = ROOT / "tokens"


def find_client_secret() -> Path:
    matches = sorted(ROOT.glob("client_secret_*.json"))
    if not matches:
        raise FileNotFoundError(f"No client_secret_*.json found in {ROOT}")
    return matches[0]


def authorize_channel(channel_key: str) -> Path:
    TOKENS_DIR.mkdir(parents=True, exist_ok=True)
    secret_path = find_client_secret()

    flow = InstalledAppFlow.from_client_secrets_file(str(secret_path), SCOPES)
    print("Tarayici acilmazsa asagidaki linki kopyalayip tarayiciniza yapistirin:", flush=True)
    creds = flow.run_local_server(
        port=8085,
        access_type="offline",
        prompt="consent",
        open_browser=True,
    )

    youtube = build("youtube", "v3", credentials=creds)
    resp = youtube.channels().list(part="snippet", mine=True).execute()
    items = resp.get("items", [])
    channel_title = items[0]["snippet"]["title"] if items else "Unknown"
    channel_id = items[0]["id"] if items else "Unknown"

    token_data = {
        "channel_key": channel_key,
        "channel_title": channel_title,
        "channel_id": channel_id,
        "token": creds.token,
        "refresh_token": creds.refresh_token,
        "token_uri": creds.token_uri,
        "client_id": creds.client_id,
        "client_secret": creds.client_secret,
        "scopes": list(creds.scopes or SCOPES),
    }

    out_path = TOKENS_DIR / f"{channel_key}_token.json"
    out_path.write_text(json.dumps(token_data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Authorized '{channel_key}' -> YouTube channel: {channel_title} ({channel_id})")
    print(f"Saved token to: {out_path}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Authorize a YouTube channel via OAuth 2.0.")
    parser.add_argument(
        "--channel",
        required=True,
        choices=["histora", "penny", "toast"],
        help="Target channel key (histora, penny, toast).",
    )
    args = parser.parse_args()
    authorize_channel(args.channel)


if __name__ == "__main__":
    main()
