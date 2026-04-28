import json
import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "news_monitor.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the articles table if it does not already exist."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            headline TEXT NOT NULL,
            url TEXT NOT NULL UNIQUE,
            source TEXT,
            summary TEXT,
            content TEXT,
            sentiment TEXT DEFAULT 'Neutral',
            polarity REAL DEFAULT 0,
            department TEXT DEFAULT 'General',
            tags TEXT DEFAULT '[]',
            published_at TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            alert_sent INTEGER DEFAULT 0
        )
        """
    )
    connection.commit()
    connection.close()


def upsert_articles(articles):
    """Insert new articles and keep existing records up to date."""
    connection = get_connection()
    cursor = connection.cursor()
    saved_count = 0

    for article in articles:
        cursor.execute(
            """
            INSERT INTO articles (
                headline, url, source, summary, content, published_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(url) DO UPDATE SET
                headline = excluded.headline,
                source = excluded.source,
                summary = excluded.summary,
                content = excluded.content,
                published_at = excluded.published_at,
                updated_at = CURRENT_TIMESTAMP
            """,
            (
                article["headline"],
                article["url"],
                article.get("source", "Unknown"),
                article.get("summary", ""),
                article.get("content", ""),
                article.get("published_at", ""),
            ),
        )
        saved_count += 1

    connection.commit()
    connection.close()
    return saved_count


def update_article_analysis(article):
    """Save ML/NLP results back into the database."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        UPDATE articles
        SET
            sentiment = ?,
            polarity = ?,
            department = ?,
            tags = ?,
            summary = ?,
            alert_sent = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (
            article.get("sentiment", "Neutral"),
            article.get("polarity", 0),
            article.get("department", "General"),
            json.dumps(article.get("tags", [])),
            article.get("summary", ""),
            1 if article.get("alert_sent") else 0,
            article["id"],
        ),
    )
    connection.commit()
    connection.close()


def _normalize_rows(rows):
    items = []
    for row in rows:
        article = dict(row)
        try:
            article["tags"] = json.loads(article.get("tags", "[]"))
        except json.JSONDecodeError:
            article["tags"] = []
        items.append(article)
    return items


def fetch_articles():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM articles ORDER BY published_at DESC, created_at DESC")
    rows = cursor.fetchall()
    connection.close()
    return _normalize_rows(rows)


def get_articles_by_filters(sentiment="", department=""):
    connection = get_connection()
    cursor = connection.cursor()

    query = "SELECT * FROM articles WHERE 1=1"
    params = []

    if sentiment:
        query += " AND sentiment = ?"
        params.append(sentiment)

    if department:
        query += " AND department = ?"
        params.append(department)

    query += " ORDER BY published_at DESC, created_at DESC"

    cursor.execute(query, params)
    rows = cursor.fetchall()
    connection.close()
    return _normalize_rows(rows)


def get_article_counts():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("SELECT COUNT(*) AS total FROM articles")
    total = cursor.fetchone()["total"]

    cursor.execute(
        """
        SELECT sentiment, COUNT(*) AS count
        FROM articles
        GROUP BY sentiment
        """
    )
    sentiment_counts = {row["sentiment"]: row["count"] for row in cursor.fetchall()}

    connection.close()
    return {
        "total": total,
        "positive": sentiment_counts.get("Positive", 0),
        "negative": sentiment_counts.get("Negative", 0),
        "neutral": sentiment_counts.get("Neutral", 0),
    }
