import json
import os
from openai import OpenAI


def _extract_json(text: str) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    return json.loads(cleaned)


def generate_video_package(topic_seed: str, style_skill: str) -> dict:
    api_key = os.environ.get("NVIDIA_API_KEY") or os.environ.get("NIM_API_KEY")
    if not api_key:
        raise RuntimeError("NVIDIA_API_KEY is missing in environment variables.")

    base_url = os.environ.get("NVIDIA_BASE_URL", "[https://integrate.api.nvidia.com/v1](https://integrate.api.nvidia.com/v1)")
    model = os.environ.get("NEMOTRON_MODEL", "nvidia/nemotron-3-super-120b-a12b")

    client = OpenAI(
        base_url=base_url,
        api_key=api_key,
    )

    prompt = f"""
You are a multi-agent YouTube Shorts production system.
Topic seed: {topic_seed}
Style skill / rules: {style_skill}

Perform these steps and return ONLY valid JSON:
1. Research & Strategy Agent: Choose 1 high-retention Short angle.
2. Hook Agent: Write a 1-2 second hook (under 10 words).
3. Script Agent: Write a 30-45 second script split into 4 scenes with short on-screen caption and narration.
4. Metadata Agent: Create a YouTube Short title (<= 85 chars), description, and 5 tags.

Return strictly this JSON structure:
{{
  "selected_angle": "string",
  "hook": "string",
  "scenes": [
    {{"caption": "string", "narration": "string"}}
  ],
  "title": "string",
  "description": "string",
  "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"]
}}
"""

    response = client.chat.completions.create(
        model=model,
        max_tokens=1500,
        temperature=0.7,
        messages=[{"role": "user", "content": prompt}],
    )

    content = response.choices[0].message.content or ""
    data = _extract_json(content)

    if not isinstance(data.get("scenes"), list) or not data["scenes"]:
        data["scenes"] = [
            {
                "caption": data.get("hook", "Quick Tip"),
                "narration": data.get("selected_angle", topic_seed),
            }
        ]

    data.setdefault("title", "AI Automation Short")
    data.setdefault("description", "")
    data.setdefault("tags", ["shorts", "ai", "automation"])
    return data
