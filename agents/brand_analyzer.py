"""
Step 1 — Brand Analyzer Agent
Scrapes a target website, extracts brand DNA, generates an HTML brand card.
"""

import json
import anthropic
import config  # ensures .env is loaded via absolute path
from tools.firecrawl import scrape_website

client = anthropic.Anthropic()


def analyze_brand(url: str) -> dict:
    """
    Scrape a URL, extract brand data, return structured brand dict.
    Also writes an HTML brand card to output/brand_card.html.
    """
    print(f"\n[Brand Analyzer] Scraping {url} ...")
    scraped = scrape_website(url)

    print("[Brand Analyzer] Analyzing brand with Claude ...")
    response = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=4096,
        system="""You are a world-class brand strategist and visual designer.
Extract brand identity from website content and return a structured JSON object.
Be precise — pull exact hex colors from CSS/HTML when visible.""",
        messages=[{
            "role": "user",
            "content": f"""Analyze this website and extract its complete brand identity.

URL: {url}

CONTENT:
{scraped['markdown'][:6000]}

HTML SNIPPET (for color/font extraction):
{scraped['html'][:4000]}

Return a single JSON object with this exact structure:
{{
  "company_name": "...",
  "industry": "...",
  "tagline": "...",
  "description": "One paragraph describing what they do and their brand voice",
  "colors": {{
    "primary": "#hex",
    "secondary": "#hex",
    "accent": "#hex",
    "background": "#hex",
    "text": "#hex"
  }},
  "typography": {{
    "heading_font": "font name or 'sans-serif'",
    "body_font": "font name or 'sans-serif'",
    "style": "modern|classic|bold|minimal|playful"
  }},
  "brand_voice": "luxury|tech|creative|corporate|energetic|minimal",
  "keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5"],
  "hero_headline": "A powerful 5-8 word headline for their hero section",
  "hero_subtext": "One compelling supporting sentence (max 15 words)"
}}

Return ONLY valid JSON, no markdown, no explanation."""
        }]
    )

    raw = response.content[0].text.strip()
    # Strip markdown code fences if present
    if raw.startswith("```"):
        raw = raw.split("```", 2)[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.rsplit("```", 1)[0].strip()
    brand = json.loads(raw)
    brand["source_url"] = url

    # Generate HTML brand card
    card_html = _generate_brand_card(brand)
    card_path = "output/brand_card.html"
    with open(card_path, "w") as f:
        f.write(card_html)

    print(f"[Brand Analyzer] Brand card saved → {card_path}")
    return brand


def _generate_brand_card(brand: dict) -> str:
    colors = brand["colors"]
    typo = brand["typography"]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Brand Card — {brand['company_name']}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap" rel="stylesheet">
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{ background: #0a0a0a; font-family: 'Inter', sans-serif; display: flex; align-items: center; justify-content: center; min-height: 100vh; padding: 40px; }}
  .card {{ background: #111; border: 1px solid #222; border-radius: 24px; padding: 48px; max-width: 800px; width: 100%; }}
  .header {{ display: flex; align-items: center; gap: 20px; margin-bottom: 40px; }}
  .color-dot {{ width: 48px; height: 48px; border-radius: 50%; background: {colors['primary']}; }}
  .company {{ font-size: 28px; font-weight: 700; color: #fff; }}
  .industry {{ font-size: 14px; color: #666; margin-top: 4px; text-transform: uppercase; letter-spacing: 2px; }}
  .tagline {{ font-size: 20px; color: {colors['primary']}; margin-bottom: 16px; font-weight: 300; font-style: italic; }}
  .description {{ color: #999; line-height: 1.7; margin-bottom: 40px; }}
  .section {{ margin-bottom: 32px; }}
  .section-label {{ font-size: 11px; text-transform: uppercase; letter-spacing: 3px; color: #444; margin-bottom: 16px; }}
  .swatches {{ display: flex; gap: 12px; flex-wrap: wrap; }}
  .swatch {{ display: flex; flex-direction: column; align-items: center; gap: 8px; }}
  .swatch-box {{ width: 64px; height: 64px; border-radius: 12px; border: 1px solid #222; }}
  .swatch-hex {{ font-size: 11px; color: #555; font-family: monospace; }}
  .fonts {{ display: flex; gap: 32px; }}
  .font-item {{ }}
  .font-name {{ font-size: 18px; color: #fff; }}
  .font-label {{ font-size: 11px; color: #444; text-transform: uppercase; letter-spacing: 2px; margin-top: 4px; }}
  .keywords {{ display: flex; gap: 10px; flex-wrap: wrap; }}
  .keyword {{ background: #1a1a1a; border: 1px solid #2a2a2a; border-radius: 100px; padding: 6px 16px; font-size: 13px; color: #888; }}
  .hero-box {{ background: {colors['background'] if colors['background'] != '#ffffff' else '#1a1a1a'}; border-radius: 16px; padding: 40px; margin-top: 8px; }}
  .hero-headline {{ font-size: 32px; font-weight: 700; color: {colors['text'] if colors['text'] != '#000000' else '#fff'}; line-height: 1.2; margin-bottom: 12px; }}
  .hero-sub {{ color: #888; font-size: 16px; }}
  .badge {{ display: inline-block; background: {colors['primary']}22; border: 1px solid {colors['primary']}44; border-radius: 100px; padding: 4px 14px; font-size: 12px; color: {colors['primary']}; }}
  .badges {{ display: flex; gap: 10px; margin-bottom: 32px; }}
</style>
</head>
<body>
<div class="card">
  <div class="header">
    <div class="color-dot"></div>
    <div>
      <div class="company">{brand['company_name']}</div>
      <div class="industry">{brand['industry']}</div>
    </div>
  </div>
  <div class="tagline">"{brand['tagline']}"</div>
  <p class="description">{brand['description']}</p>
  <div class="badges">
    <span class="badge">{brand['brand_voice']}</span>
    <span class="badge">{typo['style']}</span>
  </div>
  <div class="section">
    <div class="section-label">Color Palette</div>
    <div class="swatches">
      {''.join(f'<div class="swatch"><div class="swatch-box" style="background:{hex}"></div><div class="swatch-hex">{label}<br>{hex}</div></div>' for label, hex in colors.items())}
    </div>
  </div>
  <div class="section">
    <div class="section-label">Typography</div>
    <div class="fonts">
      <div class="font-item"><div class="font-name">{typo['heading_font']}</div><div class="font-label">Heading</div></div>
      <div class="font-item"><div class="font-name">{typo['body_font']}</div><div class="font-label">Body</div></div>
    </div>
  </div>
  <div class="section">
    <div class="section-label">Brand Keywords</div>
    <div class="keywords">
      {''.join(f'<span class="keyword">{kw}</span>' for kw in brand['keywords'])}
    </div>
  </div>
  <div class="section">
    <div class="section-label">Hero Copy</div>
    <div class="hero-box">
      <div class="hero-headline">{brand['hero_headline']}</div>
      <div class="hero-sub">{brand['hero_subtext']}</div>
    </div>
  </div>
</div>
</body>
</html>"""
