import os
import re

from textblob import TextBlob

try:
    from twilio.rest import Client
except ImportError:
    Client = None


DEPARTMENT_KEYWORDS = {
    "Health": ["health", "hospital", "medicine", "medical", "disease", "ministry of health"],
    "Education": ["education", "school", "college", "student", "teacher", "university"],
    "Finance": ["finance", "budget", "tax", "bank", "economy", "inflation", "treasury"],
    "Agriculture": ["agriculture", "farmer", "crop", "farming", "food supply"],
    "Infrastructure": ["road", "rail", "bridge", "airport", "infrastructure", "transport"],
    "Energy": ["energy", "power", "electricity", "oil", "gas", "renewable"],
    "Law": ["court", "police", "law", "justice", "crime", "legal"],
}


TAG_KEYWORDS = {
    "budget": ["budget", "spending", "funding"],
    "policy": ["policy", "reform", "bill", "act"],
    "public-service": ["public", "citizen", "service", "scheme"],
    "healthcare": ["hospital", "vaccine", "healthcare", "clinic"],
    "education-reform": ["curriculum", "exam", "school", "university"],
    "economy": ["economy", "inflation", "market", "bank"],
}


def clean_text(text):
    """Prepare text for sentiment analysis."""
    text = text or ""
    text = text.lower()
    text = re.sub(r"http\S+", " ", text)
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def detect_department(text):
    """Find the best matching department using keyword rules."""
    cleaned = clean_text(text)
    scores = {}

    for department, keywords in DEPARTMENT_KEYWORDS.items():
        scores[department] = sum(1 for keyword in keywords if keyword in cleaned)

    best_department = max(scores, key=scores.get)
    return best_department if scores[best_department] > 0 else "General"


def detect_tags(text):
    """Assign simple tags based on keyword matches."""
    cleaned = clean_text(text)
    tags = []

    for tag, keywords in TAG_KEYWORDS.items():
        if any(keyword in cleaned for keyword in keywords):
            tags.append(tag)

    return tags


def summarize_text(text, max_sentences=2):
    """Generate a short beginner-friendly summary."""
    raw_text = (text or "").strip()
    if not raw_text:
        return "Summary not available."

    sentences = [item.strip() for item in raw_text.split(".") if item.strip()]
    summary = ". ".join(sentences[:max_sentences]).strip()
    return (summary + ".") if summary else raw_text[:180]


def classify_sentiment(polarity):
    if polarity > 0.1:
        return "Positive"
    if polarity < -0.1:
        return "Negative"
    return "Neutral"


def build_alert_message(article):
    """Create a short SMS-friendly alert message."""
    return (
        f"Negative government news detected. Department: {article['department']}. "
        f"Headline: {article['headline'][:110]}"
    )


def send_negative_alert(article):
    """
    Send an SMS alert with Twilio.
    Falls back to console logging when credentials are missing.
    """
    alert_message = build_alert_message(article)

    account_sid = os.getenv("TWILIO_ACCOUNT_SID", "").strip()
    auth_token = os.getenv("TWILIO_AUTH_TOKEN", "").strip()
    from_phone = os.getenv("TWILIO_FROM_PHONE", "").strip()
    to_phone = os.getenv("ALERT_TO_PHONE", "").strip()

    if not all([account_sid, auth_token, from_phone, to_phone]):
        print(
            "[SMS ALERT SIMULATION] Missing Twilio environment variables. "
            f"Message: {alert_message}"
        )
        return False

    if Client is None:
        print(
            "[SMS ALERT SIMULATION] Twilio package is not installed. "
            f"Message: {alert_message}"
        )
        return False

    try:
        client = Client(account_sid, auth_token)
        message = client.messages.create(
            body=alert_message,
            from_=from_phone,
            to=to_phone,
        )
        print(f"[SMS ALERT SENT] SID: {message.sid}")
        return True
    except Exception as error:
        print(f"[SMS ALERT FAILED] {error}")
        return False


def analyze_article(article):
    """Run cleaning, department mapping, sentiment, tags, and summary."""
    text_to_analyze = " ".join(
        [
            article.get("headline", ""),
            article.get("summary", ""),
            article.get("content", ""),
        ]
    )

    cleaned = clean_text(text_to_analyze)
    polarity = TextBlob(cleaned).sentiment.polarity if cleaned else 0
    sentiment = classify_sentiment(polarity)
    department = detect_department(cleaned)
    tags = detect_tags(cleaned)
    summary = summarize_text(article.get("content") or article.get("summary") or article.get("headline"))

    article["polarity"] = round(polarity, 3)
    article["sentiment"] = sentiment
    article["department"] = department
    article["tags"] = tags
    article["summary"] = summary
    article["alert_sent"] = False

    if sentiment == "Negative":
        article["alert_sent"] = send_negative_alert(article)

    return article


def analyze_batch(articles):
    return [analyze_article(dict(article)) for article in articles]
