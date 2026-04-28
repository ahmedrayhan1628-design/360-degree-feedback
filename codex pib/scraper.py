from datetime import datetime, timezone
from urllib.parse import quote_plus

import requests
from bs4 import BeautifulSoup


RSS_SOURCES = [
    {
        "label": "Google News - Government",
        "url": "https://news.google.com/rss/search?q="
        + quote_plus("government policy india OR government policy world"),
    },
    {
        "label": "Google News - Health Policy",
        "url": "https://news.google.com/rss/search?q="
        + quote_plus("government health ministry policy"),
    },
    {
        "label": "Google News - Education Policy",
        "url": "https://news.google.com/rss/search?q="
        + quote_plus("government education ministry policy"),
    },
    {
        "label": "Google News - Finance Ministry",
        "url": "https://news.google.com/rss/search?q="
        + quote_plus("government finance ministry budget"),
    },
]

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    )
}


def clean_html(raw_html):
    """Remove HTML tags and return clean text."""
    if not raw_html:
        return ""

    soup = BeautifulSoup(raw_html, "html.parser")
    return " ".join(soup.get_text(" ", strip=True).split())


def extract_article_text(article_url):
    """
    Fetch article text from the original web page.
    This keeps the scraper simple and beginner-friendly.
    """
    try:
        response = requests.get(article_url, headers=HEADERS, timeout=10)
        response.raise_for_status()
    except requests.RequestException:
        return ""

    soup = BeautifulSoup(response.text, "html.parser")

    paragraph_text = [
        paragraph.get_text(" ", strip=True)
        for paragraph in soup.find_all("p")
        if paragraph.get_text(strip=True)
    ]

    return " ".join(paragraph_text[:10])


def build_summary(text):
    """Create a small summary from the first two sentences."""
    if not text:
        return "Summary not available."

    sentences = [sentence.strip() for sentence in text.split(".") if sentence.strip()]
    if not sentences:
        return text[:180]

    return ". ".join(sentences[:2]) + "."


def parse_rss_feed(feed_url, source_label):
    articles = []

    try:
        response = requests.get(feed_url, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except requests.RequestException as error:
        print(f"[SCRAPER] Could not fetch {source_label}: {error}")
        return articles

    soup = BeautifulSoup(response.content, "xml")
    items = soup.find_all("item")

    for item in items[:12]:
        headline = item.title.get_text(strip=True) if item.title else "No headline"
        url = item.link.get_text(strip=True) if item.link else ""
        published_at = item.pubDate.get_text(strip=True) if item.pubDate else ""
        description = clean_html(item.description.get_text()) if item.description else ""
        source = source_label

        content = extract_article_text(url) if url else ""
        combined_text = content or description or headline

        articles.append(
            {
                "headline": headline,
                "url": url,
                "source": source,
                "summary": build_summary(combined_text),
                "content": combined_text,
                "published_at": published_at
                or datetime.now(timezone.utc).isoformat(),
            }
        )

    return articles


def scrape_government_news():
    """Collect government-related news from multiple news feeds."""
    all_articles = []

    for source in RSS_SOURCES:
        all_articles.extend(parse_rss_feed(source["url"], source["label"]))

    # Remove duplicates while keeping order.
    seen_urls = set()
    unique_articles = []

    for article in all_articles:
        if article["url"] and article["url"] not in seen_urls:
            seen_urls.add(article["url"])
            unique_articles.append(article)

    if unique_articles:
        return unique_articles

    # Offline fallback keeps the app demo-friendly when a site blocks scraping.
    now = datetime.now(timezone.utc).isoformat()
    return [
        {
            "headline": "Government announces new public health outreach program",
            "url": "https://example.com/health-outreach",
            "source": "Demo Data",
            "summary": "A new health program aims to improve access to care in rural areas.",
            "content": (
                "The government announced a public health outreach program focused on "
                "rural clinics, vaccination drives, and improved access to medicine."
            ),
            "published_at": now,
        },
        {
            "headline": "Education ministry reviews school funding model",
            "url": "https://example.com/education-funding",
            "source": "Demo Data",
            "summary": "Officials are reviewing how school funding is distributed.",
            "content": (
                "The education ministry started a review of school funding, teacher "
                "support, and digital classroom investment in public schools."
            ),
            "published_at": now,
        },
        {
            "headline": "Finance department faces criticism over delayed support package",
            "url": "https://example.com/finance-delay",
            "source": "Demo Data",
            "summary": "The delayed financial support package has triggered criticism.",
            "content": (
                "The finance department is facing criticism after a support package was "
                "delayed, raising concern among small businesses and state agencies."
            ),
            "published_at": now,
        },
    ]
