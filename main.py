import json
import os
from pathlib import Path
from pipeline.agents import generate_video_package
from pipeline.notifier import send_approval_email
from pipeline.renderer import render_short_video
from pipeline.uploader import upload_to_youtube


def main() -> None:
    topic_seed = os.environ.get("TOPIC_SEED", "Practical AI tools and automation tips")
    style_skill = os.environ.get(
        "STYLE_SKILL",
        "Clear, fast-paced, practical, no fluff, high curiosity.",
    )
    auto_upload = os.environ.get("AUTO_UPLOAD", "false").strip().lower() == "true"
    privacy_status = os.environ.get("YT_PRIVACY_STATUS", "private").strip().lower()

    package = generate_video_package(topic_seed=topic_seed, style_skill=style_skill)

    Path("output").mkdir(parents=True, exist_ok=True)
    Path("output/package.json").write_text(json.dumps(package, indent=2, ensure_ascii=False), encoding="utf-8")

    video_path = render_short_video(package=package, output_path="output/short.mp4")

    uploaded_id = None
    if auto_upload:
        uploaded_id = upload_to_youtube(
            video_path=video_path,
            package=package,
            privacy_status=privacy_status,
        )
        print(f"Uploaded to YouTube. Video ID: {uploaded_id}")
    else:
        print("AUTO_UPLOAD is false; skipping YouTube upload.")

    send_approval_email(package=package, video_path=video_path, uploaded_id=uploaded_id)
    print(f"Pipeline finished. Video saved at: {video_path}")


if __name__ == "__main__":
    main()
