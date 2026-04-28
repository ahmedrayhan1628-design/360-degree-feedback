from flask import Flask, jsonify, redirect, render_template, request, url_for
from dotenv import load_dotenv

from database import (
    fetch_articles,
    get_article_counts,
    get_articles_by_filters,
    init_db,
    update_article_analysis,
    upsert_articles,
)
from scraper import scrape_government_news
from sentiment import analyze_article, analyze_batch


app = Flask(__name__)

load_dotenv()


def ensure_database():
    """Create tables before the first request is handled."""
    init_db()


@app.before_request
def before_request():
    ensure_database()


@app.route("/")
def home():
    return redirect(url_for("dashboard"))


@app.route("/scrape", methods=["GET", "POST"])
def scrape_news():
    """Fetch the latest news and store it in SQLite."""
    articles = scrape_government_news()
    saved_count = upsert_articles(articles)

    # Analyze immediately after scraping so the dashboard stays fresh.
    analyzed_articles = analyze_batch(fetch_articles())
    for article in analyzed_articles:
        update_article_analysis(article)

    response = {
        "message": "News scraped and analyzed successfully.",
        "saved_count": saved_count,
        "total_articles": len(analyzed_articles),
    }

    if request.accept_mimetypes.best == "application/json" or request.path.startswith("/api"):
        return jsonify(response)

    return redirect(url_for("dashboard"))


@app.route("/analyze", methods=["GET", "POST"])
def analyze_news():
    """Analyze sentiment for all stored articles."""
    articles = fetch_articles()
    analyzed_articles = analyze_batch(articles)

    negative_count = 0
    for article in analyzed_articles:
        update_article_analysis(article)
        if article["sentiment"] == "Negative":
            negative_count += 1

    return jsonify(
        {
            "message": "Sentiment analysis completed.",
            "analyzed_count": len(analyzed_articles),
            "negative_alerts": negative_count,
        }
    )


@app.route("/dashboard")
def dashboard():
    sentiment_filter = request.args.get("sentiment", "").strip()
    department_filter = request.args.get("department", "").strip()

    articles = get_articles_by_filters(sentiment_filter, department_filter)
    counts = get_article_counts()

    departments = sorted(
        {
            article["department"]
            for article in fetch_articles()
            if article.get("department") and article["department"] != "General"
        }
    )

    return render_template(
        "dashboard.html",
        articles=articles,
        counts=counts,
        selected_sentiment=sentiment_filter,
        selected_department=department_filter,
        departments=departments,
    )


@app.route("/api/news")
def api_news():
    sentiment_filter = request.args.get("sentiment", "").strip()
    department_filter = request.args.get("department", "").strip()
    articles = get_articles_by_filters(sentiment_filter, department_filter)
    return jsonify(articles)


@app.route("/api/reanalyze/<int:article_id>", methods=["POST"])
def reanalyze_article(article_id):
    for article in fetch_articles():
        if article["id"] == article_id:
            analyzed = analyze_article(article)
            update_article_analysis(analyzed)
            return jsonify(
                {"message": "Article analyzed again successfully.", "article": analyzed}
            )

    return jsonify({"message": "Article not found."}), 404


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
