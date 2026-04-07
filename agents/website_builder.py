"""
Step 3 — Website Builder Agent
Builds a complete cinematic HTML website using brand data, the hero video,
and the Cinematic Modules Pack.
"""

import os
import json
import shutil
import anthropic
import config  # ensures .env loaded

client = anthropic.Anthropic()
MODULES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "modules")


def build_website(brand: dict, video_path: str, output_dir: str = "output") -> str:
    """
    Build the full website. Returns path to the built site directory.
    """
    site_dir = os.path.join(output_dir, "site")
    os.makedirs(site_dir, exist_ok=True)

    # Copy video into site assets
    assets_dir = os.path.join(site_dir, "assets")
    os.makedirs(assets_dir, exist_ok=True)
    shutil.copy(video_path, os.path.join(assets_dir, "hero.mp4"))

    # Load module registry
    registry = _load_registry()

    # Ask Claude to select and arrange modules
    layout = _plan_layout(brand, registry)

    # Build the HTML
    html = _assemble_html(brand, layout, registry)

    # Let user review and optionally tweak
    html = _review_loop(html, brand, registry)

    # Write files
    index_path = os.path.join(site_dir, "index.html")
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"\n[Website Builder] Site written → {index_path}")
    return site_dir


def _load_registry() -> dict:
    registry_path = os.path.join(MODULES_DIR, "registry.json")
    with open(registry_path) as f:
        return json.load(f)


def _plan_layout(brand: dict, registry: dict) -> list[str]:
    """Ask Claude to pick 6-10 modules that fit this brand best."""
    print("\n[Website Builder] Planning page layout ...")
    module_list = "\n".join(
        f"- {m['id']}: {m['description']}" for m in registry["modules"]
    )
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1024,
        system="You are an expert web designer specializing in cinematic, luxury websites.",
        messages=[{
            "role": "user",
            "content": f"""Choose 7-9 modules for this brand's website page layout.

Brand: {brand['company_name']} | {brand['industry']} | {brand['brand_voice']}
Tagline: {brand['tagline']}

Available modules:
{module_list}

Rules:
- scroll-video-hero MUST be first
- sticky-nav MUST be included
- Choose modules that make sense for this brand's industry and voice
- End with a CTA and footer-style section

Return a JSON array of module IDs in page order:
["scroll-video-hero", "sticky-nav", ...]""",
        }]
    )
    raw = response.content[0].text.strip()
    if raw.startswith("```"):
        raw = raw.split("```", 2)[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.rsplit("```", 1)[0].strip()
    return json.loads(raw)


def _assemble_html(brand: dict, layout: list[str], registry: dict) -> str:
    """Load module HTML snippets, inject brand tokens, assemble full page."""
    print(f"\n[Website Builder] Assembling {len(layout)} modules ...")
    colors = brand["colors"]
    typo = brand["typography"]

    # Collect module snippets
    snippets = []
    for mod_id in layout:
        mod_path = os.path.join(MODULES_DIR, mod_id, "module.html")
        if os.path.exists(mod_path):
            with open(mod_path, encoding="utf-8") as f:
                snippet = f.read()
            # Inject brand tokens
            snippet = _inject_tokens(snippet, brand)
            snippets.append(f"\n<!-- MODULE: {mod_id} -->\n{snippet}")
        else:
            print(f"  [warn] Module not found: {mod_id}, skipping")

    # Ask Claude to generate brand-specific copy for the assembled modules
    print("[Website Builder] Generating brand copy with Claude ...")
    assembled = "\n".join(snippets)
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=8192,
        system="""You are a master web developer and copywriter.
Customize the provided HTML template with brand-specific copy and colors.
Return ONLY the complete, valid HTML — no explanation, no markdown fences.""",
        messages=[{
            "role": "user",
            "content": f"""Customize this website template for the brand below.

BRAND DATA:
{json.dumps(brand, indent=2)}

TEMPLATE:
{_full_page_wrapper(assembled, brand)}

Instructions:
1. Replace all [PLACEHOLDER] text with brand-appropriate copy
2. Make the hero headline and subtext match the brand voice exactly
3. Fill in services/features sections with 3-4 relevant offerings
4. Add 2-3 testimonials that feel authentic for this industry
5. Ensure the CTA copy is compelling and action-oriented
6. Keep ALL CSS, JavaScript, and structure intact
7. Return the complete HTML document""",
        }]
    )
    return response.content[0].text


def _inject_tokens(snippet: str, brand: dict) -> str:
    """Replace CSS variable placeholders with brand values."""
    colors = brand["colors"]
    replacements = {
        "{{PRIMARY}}": colors["primary"],
        "{{SECONDARY}}": colors["secondary"],
        "{{ACCENT}}": colors["accent"],
        "{{BG}}": colors["background"],
        "{{TEXT}}": colors["text"],
        "{{COMPANY}}": brand["company_name"],
        "{{TAGLINE}}": brand["tagline"],
        "{{HEADLINE}}": brand["hero_headline"],
        "{{SUBTEXT}}": brand["hero_subtext"],
    }
    for token, value in replacements.items():
        snippet = snippet.replace(token, value)
    return snippet


def _full_page_wrapper(body_content: str, brand: dict) -> str:
    colors = brand["colors"]
    typo = brand["typography"]
    google_fonts = f"https://fonts.googleapis.com/css2?family={typo['heading_font'].replace(' ', '+')}:wght@300;400;600;700;900&family={typo['body_font'].replace(' ', '+')}:wght@300;400;500&display=swap"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{brand['company_name']} — {brand['tagline']}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="{google_fonts}" rel="stylesheet">
<style>
:root {{
  --primary: {colors['primary']};
  --secondary: {colors['secondary']};
  --accent: {colors['accent']};
  --bg: {colors['background']};
  --text: {colors['text']};
  --font-heading: '{typo['heading_font']}', sans-serif;
  --font-body: '{typo['body_font']}', sans-serif;
}}
*, *::before, *::after {{ margin: 0; padding: 0; box-sizing: border-box; }}
html {{ scroll-behavior: smooth; }}
body {{
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-body);
  overflow-x: hidden;
}}
</style>
</head>
<body>
{body_content}
</body>
</html>"""


def _review_loop(html: str, brand: dict, registry: dict) -> str:
    """CLI loop: user can request revisions or approve."""
    print("\n" + "═" * 60)
    print("  WEBSITE BUILDER — Review & Refine")
    print("═" * 60)
    print("\n  The site has been assembled. Open output/site/index.html to preview.")

    while True:
        print("\n  [A] Approve and continue to deployment")
        print("  [R] Request a revision (describe what to change)")
        print("  [M] Swap a module")
        choice = input("\n  Your choice: ").strip().upper()

        if choice == "A":
            print("\n✓ Website approved.")
            return html
        elif choice == "R":
            revision = input("  Describe the change: ").strip()
            html = _apply_revision(html, revision, brand)
            # Rewrite file so user can preview
            with open("output/site/index.html", "w", encoding="utf-8") as f:
                f.write(html)
            print("  ✓ Revision applied. Refresh your browser to see changes.")
        elif choice == "M":
            module_list = "\n".join(f"  - {m['id']}: {m['description']}" for m in registry["modules"])
            print(f"\n  Available modules:\n{module_list}")
            swap = input("  Enter module ID to add: ").strip()
            mod_path = os.path.join(MODULES_DIR, swap, "module.html")
            if os.path.exists(mod_path):
                with open(mod_path) as f:
                    snippet = _inject_tokens(f.read(), brand)
                # Insert before </body>
                html = html.replace("</body>", f"\n<!-- MODULE: {swap} -->\n{snippet}\n</body>")
                with open("output/site/index.html", "w", encoding="utf-8") as f:
                    f.write(html)
                print(f"  ✓ Module '{swap}' added.")
            else:
                print(f"  Module '{swap}' not found.")


def _apply_revision(html: str, revision: str, brand: dict) -> str:
    """Apply a natural language revision to the HTML."""
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=8192,
        system="You are an expert web developer. Apply the requested change to the HTML and return the complete updated document. Return ONLY HTML, no explanation.",
        messages=[{
            "role": "user",
            "content": f"Change requested: {revision}\n\nHTML:\n{html}",
        }]
    )
    return response.content[0].text
