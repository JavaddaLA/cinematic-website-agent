import json
import os
import httpx
from config import VERCEL_TOKEN

BASE = "https://api.vercel.com"
HEADERS = {"Authorization": f"Bearer {VERCEL_TOKEN}"}


def deploy(project_dir: str, project_name: str) -> str:
    """
    Deploy a directory to Vercel. Returns the live URL.
    Reads all files from project_dir and creates a new deployment.
    """
    files = []
    for root, _, filenames in os.walk(project_dir):
        for fname in filenames:
            fpath = os.path.join(root, fname)
            rel = os.path.relpath(fpath, project_dir)
            with open(fpath, "rb") as f:
                content = f.read()
            # Vercel expects base64-encoded file content
            files.append({
                "file": rel.replace("\\", "/"),
                "data": content.decode("utf-8") if _is_text(fname) else content.hex(),
                "encoding": "utf-8" if _is_text(fname) else "base64",
            })

    payload = {
        "name": project_name,
        "files": files,
        "projectSettings": {"framework": None},
        "target": "production",
    }

    r = httpx.post(f"{BASE}/v13/deployments", headers=HEADERS, json=payload, timeout=60)
    r.raise_for_status()
    data = r.json()
    deployment_id = data["id"]

    # Poll for ready state
    import time
    for _ in range(30):
        time.sleep(5)
        r2 = httpx.get(f"{BASE}/v13/deployments/{deployment_id}", headers=HEADERS, timeout=15)
        r2.raise_for_status()
        d2 = r2.json()
        if d2.get("readyState") == "READY":
            return f"https://{d2['url']}"
        if d2.get("readyState") == "ERROR":
            raise RuntimeError("Vercel deployment failed")

    raise TimeoutError("Vercel deployment timed out")


def _is_text(filename: str) -> bool:
    return filename.endswith((".html", ".css", ".js", ".json", ".txt", ".md", ".svg"))
