"""
Step 4 — Deployer Agent
Deploys the built site to Vercel and returns the live URL.
"""

import re
from tools.vercel import deploy


def deploy_site(site_dir: str, company_name: str) -> str:
    """Deploy site to Vercel. Returns the live URL."""
    project_name = _slugify(company_name)
    print(f"\n[Deployer] Deploying '{project_name}' to Vercel ...")

    url = deploy(site_dir, project_name)

    print(f"\n{'═' * 60}")
    print(f"  DEPLOYMENT COMPLETE")
    print(f"  Live URL: {url}")
    print(f"{'═' * 60}\n")
    return url


def _slugify(name: str) -> str:
    slug = name.lower().strip()
    slug = re.sub(r"[^a-z0-9]+", "-", slug)
    slug = slug.strip("-")
    return f"cinematic-{slug}"
