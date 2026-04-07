import time
import httpx
from config import WAVESPEED_API_KEY

_HEADERS = {"Authorization": f"Bearer {WAVESPEED_API_KEY}"}
_BASE = "https://api.wavespeed.ai"


def generate_image(prompt: str, aspect_ratio: str = "16:9", model: str = "google/nano-banana-pro/text-to-image") -> bytes:
    """Generate an image using Nano Banana Pro via WaveSpeed. Returns raw PNG bytes."""
    # Submit task
    r = httpx.post(
        f"{_BASE}/api/v3/{model}",
        headers=_HEADERS,
        json={"prompt": prompt, "aspect_ratio": aspect_ratio, "resolution": "2k", "output_format": "png"},
        timeout=30,
    )
    r.raise_for_status()
    task_id = r.json()["data"]["id"]

    # Poll until complete
    for _ in range(60):
        time.sleep(5)
        poll = httpx.get(f"{_BASE}/api/v3/predictions/{task_id}/result", headers=_HEADERS, timeout=15)
        poll.raise_for_status()
        data = poll.json()["data"]
        if data["status"] == "completed":
            img_url = data["outputs"][0]
            img_r = httpx.get(img_url, timeout=60)
            img_r.raise_for_status()
            return img_r.content
        if data["status"] == "failed":
            raise RuntimeError(f"Nano Banana image generation failed: {data.get('error')}")
    raise TimeoutError("Image generation timed out")


def save_image(image_bytes: bytes, path: str) -> str:
    """Save image bytes to disk and return the path."""
    with open(path, "wb") as f:
        f.write(image_bytes)
    return path
