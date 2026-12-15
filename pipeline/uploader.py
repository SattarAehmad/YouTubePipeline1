import json
import os
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["[https://www.googleapis.com/auth/youtube.upload](https://www.googleapis.com/auth/youtube.upload)"]


def upload_to_youtube(video_path: str, package: dict, privacy_status: str = "private") -> str:
    token_json = os.environ.get("YOUTUBE_TOKEN_JSON")
    if not token_json:
        raise RuntimeError("YOUTUBE_TOKEN_JSON is missing in environment variables.")

    creds = Credentials.from_authorized_user_info(json.loads(token_json), SCOPES)
    youtube = build("youtube", "v3", credentials=creds)

    base_title = package.get("title", "AI Short").strip()
    if "#shorts" not in base_title.lower():
        title = f"{base_title} #shorts"[:100]
    else:
        title = base_title[:100]

    body = {
        "snippet": {
            "title": title,
            "description": package.get("description", "")[:5000],
            "tags": package.get("tags", [])[:15],
            "categoryId": "28",
        },
        "status": {
            "privacyStatus": privacy_status if privacy_status in {"private", "unlisted", "public"} else "private",
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(video_path, mimetype="video/mp4", resumable=True)
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        _, response = request.next_chunk()

    return response["id"]
