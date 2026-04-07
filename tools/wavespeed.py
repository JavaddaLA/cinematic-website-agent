import base64
import time
import httpx
from config import WAVESPEED_API_KEY

BASE = "https://api.wavespeed.ai/api/v3"
HEADERS = {"Authorization": f"Bearer {WAVESPEED_API_KEY}"}


def image_to_video(image_path: str, prompt: str, duration: int = 5) -> str:
    """
    Submit an image-to-video task using Kling v3 Pro via WaveSpeed.
    Returns the prediction ID.
    """
    with open(image_path, "rb") as f:
        image_b64 = base64.b64encode(f.read()).decode()

    response = httpx.post(
        f"{BASE}/kwaivgi/kling-v3.0-pro/image-to-video",
        headers=HEADERS,
        json={
            "image": f"data:image/png;base64,{image_b64}",
            "prompt": prompt,
            "duration": duration,
            "cfg_scale": 0.5,
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["data"]["id"]


def poll_video(task_id: str, timeout: int = 300) -> str:
    """Poll until the video is ready. Returns the video URL."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = httpx.get(f"{BASE}/predictions/{task_id}/result", headers=HEADERS, timeout=15)
        r.raise_for_status()
        data = r.json()["data"]
        status = data["status"]
        if status == "completed":
            return data["outputs"][0]
        if status == "failed":
            raise RuntimeError(f"WaveSpeed task failed: {data.get('error', 'unknown')}")
        time.sleep(10)
    raise TimeoutError(f"Video generation timed out after {timeout}s")


def download_video(url: str, path: str) -> str:
    """Download a video from a URL to disk."""
    with httpx.stream("GET", url, timeout=120) as r:
        r.raise_for_status()
        with open(path, "wb") as f:
            for chunk in r.iter_bytes(chunk_size=8192):
                f.write(chunk)
    return path
