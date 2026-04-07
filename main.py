#!/usr/bin/env python3
"""
Cinematic Website Agent
=======================
4-step pipeline: Brand Analysis → Scene Generation → Website Build → Deploy

Usage:
  python main.py https://example.com
  python main.py https://example.com --skip-video   (use existing output/hero_video.mp4)
  python main.py https://example.com --no-deploy    (build only, no Vercel)
"""

import os
import sys
import argparse
import subprocess
from rich.console import Console
from rich.panel import Panel
from rich.text import Text

console = Console()


def print_step(n: int, title: str):
    console.print(Panel(f"[bold white]Step {n}/4 — {title}[/bold white]", style="bold blue", padding=(0, 2)))


def main():
    parser = argparse.ArgumentParser(description="Cinematic Website Agent")
    parser.add_argument("url", help="Target website URL to analyze")
    parser.add_argument("--skip-video", action="store_true", help="Skip video generation, use existing output/hero_video.mp4")
    parser.add_argument("--no-deploy", action="store_true", help="Build site but skip Vercel deployment")
    args = parser.parse_args()

    os.makedirs("output/site/assets", exist_ok=True)

    console.print(Panel(
        Text.assemble(
            ("Cinematic Website Agent\n", "bold white"),
            (f"Target: {args.url}", "dim"),
        ),
        style="bold magenta",
        padding=(1, 4),
    ))

    # ── Step 1: Brand Analysis ──────────────────────────────────────────────
    print_step(1, "Brand Analysis")
    from agents.brand_analyzer import analyze_brand
    brand = analyze_brand(args.url)

    console.print(f"\n[green]✓ Brand extracted:[/green] {brand['company_name']} | {brand['industry']} | {brand['brand_voice']}")
    console.print(f"[dim]Brand card → output/brand_card.html[/dim]")

    # Approval checkpoint
    _open_file("output/brand_card.html")
    if not _approve("Brand card looks good?"):
        console.print("[yellow]Pipeline cancelled.[/yellow]")
        return

    # ── Step 2: Scene Generation ────────────────────────────────────────────
    print_step(2, "Scene Generation")
    if args.skip_video and os.path.exists("output/hero_video.mp4"):
        video_path = "output/hero_video.mp4"
        console.print("[yellow]Skipping video generation — using existing output/hero_video.mp4[/yellow]")
    else:
        from agents.scene_generator import generate_scene
        video_path = generate_scene(brand, output_dir="output")

    console.print(f"\n[green]✓ Hero video ready:[/green] {video_path}")
    _open_file(video_path)

    if not _approve("Hero video looks good?"):
        console.print("[yellow]Pipeline cancelled.[/yellow]")
        return

    # ── Step 3: Website Build ───────────────────────────────────────────────
    print_step(3, "Website Build")
    from agents.website_builder import build_website
    site_dir = build_website(brand, video_path, output_dir="output")

    console.print(f"\n[green]✓ Site built:[/green] {site_dir}/index.html")

    # ── Step 4: Deployment ──────────────────────────────────────────────────
    if args.no_deploy:
        console.print("\n[yellow]Skipping deployment (--no-deploy). Site is at output/site/index.html[/yellow]")
        return

    print_step(4, "Deployment → Vercel")
    if not _approve("Deploy to Vercel?"):
        console.print("[yellow]Deployment skipped.[/yellow]")
        return

    from agents.deployer import deploy_site
    live_url = deploy_site(site_dir, brand["company_name"])

    console.print(Panel(
        Text.assemble(
            ("Pipeline Complete!\n\n", "bold green"),
            (f"Company: {brand['company_name']}\n", "white"),
            (f"Live URL: {live_url}", "bold cyan"),
        ),
        style="green",
        padding=(1, 4),
    ))


def _approve(prompt: str) -> bool:
    answer = input(f"\n  {prompt} [y/n]: ").strip().lower()
    return answer in ("y", "yes", "")


def _open_file(path: str):
    """Open a file in the default app (macOS)."""
    try:
        subprocess.Popen(["open", path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


if __name__ == "__main__":
    main()
