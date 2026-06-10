import requests
from bs4 import BeautifulSoup

def scrape_landing_page(url: str) -> dict:
    """
    Fetches the landing page and extracts:
    - Full text content
    - Structured elements (meta, headings, schema, etc.)
    """
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(response.content, "html.parser")

        # --- Structured Extraction ---

        # Meta title
        title_tag = soup.find("title")
        meta_title = title_tag.get_text(strip=True) if title_tag else ""

        # Meta description
        meta_desc_tag = soup.find("meta", attrs={"name": "description"})
        meta_description = meta_desc_tag["content"] if meta_desc_tag else ""

        # H1 tags
        h1_tags = [h.get_text(strip=True) for h in soup.find_all("h1")]

        # H2 tags
        h2_tags = [h.get_text(strip=True) for h in soup.find_all("h2")]

        # H3 tags
        h3_tags = [h.get_text(strip=True) for h in soup.find_all("h3")]

        # Images without alt text
        all_images = soup.find_all("img")
        images_without_alt = [
            img.get("src", "") for img in all_images
            if not img.get("alt")
        ]

        # Schema markup
        schema_tags = soup.find_all("script", attrs={"type": "application/ld+json"})
        has_schema = len(schema_tags) > 0

        # Mobile viewport
        viewport_tag = soup.find("meta", attrs={"name": "viewport"})
        has_viewport = viewport_tag is not None

        # Internal links
        all_links = soup.find_all("a", href=True)
        internal_links = [
            a["href"] for a in all_links
            if a["href"].startswith("/") or url in a["href"]
        ]

        # Clean page text for LLM
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        page_text = soup.get_text(separator="\n", strip=True)

        return {
            "url": url,
            "meta_title": meta_title,
            "meta_description": meta_description,
            "h1_tags": h1_tags,
            "h2_tags": h2_tags,
            "h3_tags": h3_tags,
            "images_without_alt": images_without_alt,
            "total_images": len(all_images),
            "has_schema": has_schema,
            "has_viewport": has_viewport,
            "internal_links_count": len(internal_links),
            "page_text": page_text,
            "status": "success"
        }

    except Exception as e:
        return {
            "url": url,
            "status": "failed",
            "error": str(e)
        }