"""Upload a video (and optional thumbnail) to YouTube using stored OAuth refresh tokens."""

import argparse
import json
import os
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

ROOT = Path(__file__).resolve().parent.parent
TOKENS_DIR = ROOT / "tokens"


def load_credentials(channel_key: str) -> Credentials:
    env_var = f"YT_TOKEN_{channel_key.upper()}"
    raw_env = os.environ.get(env_var)
    if raw_env:
        data = json.loads(raw_env)
    else:
        token_path = TOKENS_DIR / f"{channel_key}_token.json"
        if not token_path.exists():
            raise FileNotFoundError(
                f"No token found for '{channel_key}'. Run youtube_auth.py --channel {channel_key} first."
            )
        data = json.loads(token_path.read_text(encoding="utf-8"))

    creds = Credentials(
        token=data.get("token"),
        refresh_token=data["refresh_token"],
        token_uri=data["token_uri"],
        client_id=data["client_id"],
        client_secret=data["client_secret"],
        scopes=data.get("scopes"),
    )
    if not creds.valid:
        creds.refresh(Request())
    return creds


def upload_video(
    channel_key: str,
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    category_id: str = "27",
    privacy: str = "private",
    thumbnail_path: Path | None = None,
    dry_run: bool = False,
) -> str | None:
    if not video_path.exists():
        raise FileNotFoundError(f"Video file not found: {video_path}")
    if thumbnail_path and not thumbnail_path.exists():
        raise FileNotFoundError(f"Thumbnail file not found: {thumbnail_path}")

    body = {
        "snippet": {
            "title": title[:100],
            "description": description,
            "tags": tags,
            "categoryId": category_id,
        },
        "status": {
            "privacyStatus": privacy,
            "selfDeclaredMadeForKids": False,
        },
    }

    if dry_run:
        print("[DRY RUN] Would upload:", json.dumps({"channel": channel_key, "video": str(video_path), "body": body}, indent=2, ensure_ascii=False))
        return None

    creds = load_credentials(channel_key)
    youtube = build("youtube", "v3", credentials=creds)

    media = MediaFileUpload(str(video_path), chunksize=8 * 1024 * 1024, resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Upload progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"Uploaded video ID: {video_id} -> https://youtu.be/{video_id}")

    if thumbnail_path:
        youtube.thumbnails().set(
            videoId=video_id,
            media_body=MediaFileUpload(str(thumbnail_path)),
        ).execute()
        print(f"Thumbnail set from: {thumbnail_path}")

    return video_id


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload a video to a YouTube channel.")
    parser.add_argument("--channel", required=True, choices=["histora", "penny", "toast"])
    parser.add_argument("--video", required=True, type=Path)
    parser.add_argument("--title", required=True)
    parser.add_argument("--description", default="")
    parser.add_argument("--tags", default="", help="Comma-separated tags")
    parser.add_argument("--category", default="27", help="YouTube categoryId (27=Education)")
    parser.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    parser.add_argument("--thumbnail", type=Path, default=None)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    upload_video(
        channel_key=args.channel,
        video_path=args.video,
        title=args.title,
        description=args.description,
        tags=tags,
        category_id=args.category,
        privacy=args.privacy,
        thumbnail_path=args.thumbnail,
        dry_run=args.dry_run,
    )


if __name__ == "__main__":
    main()
