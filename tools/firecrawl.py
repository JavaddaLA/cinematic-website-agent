import httpx
from config import FIRECRAWL_API_KEY


def scrape_website(url: str) -> dict:
    """Scrape a website and return its content, HTML, and metadata."""
    response = httpx.post(
        "https://api.firecrawl.dev/v1/scrape",
        headers={"Authorization": f"Bearer {FIRECRAWL_API_KEY}"},
        json={
            "url": url,
            "formats": ["markdown", "html"],
            "includeTags": ["title", "meta", "link", "style", "h1", "h2", "p", "nav", "footer"],
            "onlyMainContent": False,
        },
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()["data"]
    return {
        "markdown": data.get("markdown", ""),
        "html": data.get("html", ""),
        "metadata": data.get("metadata", {}),
        "url": url,
    }
