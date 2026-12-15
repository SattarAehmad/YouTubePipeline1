import shutil
import subprocess
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def _load_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/system/fonts/Roboto-Bold.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                pass
    return ImageFont.load_default()


def render_short_video(package: dict, output_path: str = "output/short.mp4") -> str:
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg is not installed or not found in PATH.")

    out_file = Path(output_path)
    frames_dir = out_file.parent / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)
    out_file.parent.mkdir(parents=True, exist_ok=True)

    width, height = 1080, 1920
    slides = [
        {
            "label": "HOOK",
            "caption": package.get("hook", ""),
            "narration": package.get("selected_angle", ""),
        }
    ]
    for idx, scene in enumerate(package.get("scenes", []), start=1):
        slides.append(
            {
                "label": f"SCENE {idx}",
                "caption": scene.get("caption", ""),
                "narration": scene.get("narration", ""),
            }
        )

    title_font = _load_font(64)
    body_font = _load_font(42)
    small_font = _load_font(32)

    concat_lines = []
    for idx, slide in enumerate(slides):
        img = Image.new("RGB", (width, height), color=(14, 18, 32))
        draw = ImageDraw.Draw(img)

        draw.rectangle([(0, 0), (width, 18)], fill=(56, 189, 248))

        label_text = slide["label"]
        caption_wrapped = textwrap.fill(str(slide["caption"]), width=26)
        narration_wrapped = textwrap.fill(str(slide["narration"]), width=38)

        draw.text((80, 320), label_text, fill=(56, 189, 248), font=small_font)
        draw.multiline_text((80, 410), caption_wrapped, fill=(255, 255, 255), font=title_font, spacing=18)
        draw.multiline_text((80, 950), narration_wrapped, fill=(203, 213, 225), font=body_font, spacing=14)

        frame_path = frames_dir / f"frame_{idx:02d}.png"
        img.save(frame_path)

        concat_lines.append(f"file '{frame_path.resolve()}'\n")
        concat_lines.append("duration 5\n")

    last_frame = frames_dir / f"frame_{len(slides) - 1:02d}.png"
    concat_lines.append(f"file '{last_frame.resolve()}'\n")

    concat_file = frames_dir / "inputs.txt"
    concat_file.write_text("".join(concat_lines), encoding="utf-8")

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        str(concat_file),
        "-vf",
        "scale=1080:1920,format=yuv420p",
        "-r",
        "30",
        str(out_file),
    ]
    subprocess.run(cmd, check=True)
    return str(out_file)
