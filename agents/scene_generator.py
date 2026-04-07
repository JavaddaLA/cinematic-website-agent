"""
Step 2 — Scene Generator Agent
Proposes 3 cinematic concepts → user picks one → generates image with Imagen →
animates with Kling via WaveSpeed → returns local video path.
"""

import os
import json
import anthropic
import config
from tools.imagen import generate_image, save_image
from tools.wavespeed import image_to_video, poll_video, download_video

client = anthropic.Anthropic()

def _strip_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = text.split("```", 2)[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.rsplit("```", 1)[0].strip()
    return text


def generate_scene(brand: dict, output_dir: str = "output") -> str:
    """
    Full scene generation pipeline.
    Returns path to the downloaded cinematic video file.
    """
    concepts = _propose_concepts(brand)
    chosen = _pick_concept(concepts)
    image_path = _generate_image(chosen, brand, output_dir)
    video_path = _animate_image(image_path, chosen, brand, output_dir)
    return video_path


def _propose_concepts(brand: dict) -> list[dict]:
    """Ask Claude to propose 3 distinct cinematic visual concepts."""
    print("\n[Scene Generator] Generating cinematic concept proposals ...")
    colors = brand["colors"]
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=2048,
        system="You are a world-class cinematographer and visual director for luxury brand films.",
        messages=[{
            "role": "user",
            "content": f"""Create 3 distinct cinematic hero video concepts for this brand.

Brand: {brand['company_name']}
Industry: {brand['industry']}
Voice: {brand['brand_voice']}
Keywords: {', '.join(brand['keywords'])}
Primary color: {colors['primary']}
Tagline: {brand['tagline']}

For each concept provide:
- A photorealistic Imagen image prompt (detailed, cinematic, 8K quality)
- A Kling animation prompt (camera movement + what animates)
- A concept name (2-4 words)
- A brief description (1 sentence)

Return JSON array:
[
  {{
    "name": "Concept name",
    "description": "One sentence",
    "image_prompt": "Detailed photorealistic prompt for Imagen...",
    "animation_prompt": "Slow cinematic zoom in, golden hour light shifts, particles float upward..."
  }},
  ...
]

Make the concepts feel high-end, cinematic, and brand-appropriate. Think Apple, Nike, Rolls-Royce level production."""
        }]
    )
    return json.loads(_strip_fences(response.content[0].text))


def _pick_concept(concepts: list[dict]) -> dict:
    """Display concepts and let the user pick one via CLI."""
    print("\n" + "═" * 60)
    print("  CINEMATIC CONCEPTS — Choose your hero scene")
    print("═" * 60)
    for i, c in enumerate(concepts, 1):
        print(f"\n  [{i}] {c['name']}")
        print(f"      {c['description']}")
        print(f"      Image: {c['image_prompt'][:80]}...")
        print(f"      Motion: {c['animation_prompt'][:80]}...")
    print("\n" + "═" * 60)

    while True:
        choice = input("\nPick a concept [1/2/3] or type a custom prompt: ").strip()
        if choice in ("1", "2", "3"):
            selected = concepts[int(choice) - 1]
            print(f"\n✓ Selected: {selected['name']}")
            return selected
        elif choice:
            # Custom prompt
            return {
                "name": "Custom",
                "description": "User-defined concept",
                "image_prompt": choice,
                "animation_prompt": "Slow cinematic push in, subtle atmospheric movement",
            }


def _generate_image(concept: dict, brand: dict, output_dir: str) -> str:
    """Generate the hero image with Google Imagen."""
    print(f"\n[Scene Generator] Generating image with Imagen — {concept['name']} ...")
    image_bytes = generate_image(concept["image_prompt"], aspect_ratio="16:9")
    path = os.path.join(output_dir, "hero_image.png")
    save_image(image_bytes, path)
    print(f"[Scene Generator] Image saved → {path}")
    return path


def _animate_image(image_path: str, concept: dict, brand: dict, output_dir: str) -> str:
    """Submit image to WaveSpeed/Kling for video animation."""
    print(f"\n[Scene Generator] Submitting to Kling for animation ...")
    task_id = image_to_video(image_path, concept["animation_prompt"], duration=5)
    print(f"[Scene Generator] Task ID: {task_id} — polling for completion ...")
    video_url = poll_video(task_id, timeout=300)
    video_path = os.path.join(output_dir, "hero_video.mp4")
    download_video(video_url, video_path)
    print(f"[Scene Generator] Video downloaded → {video_path}")
    return video_path
