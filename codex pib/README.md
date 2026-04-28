# Government News 360 Feedback System

This project is a beginner-friendly AI-driven feedback dashboard built with Python, Flask, SQLite, web scraping, and sentiment analysis.

## Features

- Scrapes government-related news using `requests` and `BeautifulSoup`
- Stores articles in SQLite
- Runs sentiment analysis with `TextBlob`
- Categorizes news into departments such as Health, Education, and Finance
- Adds keyword tags and short summaries
- Triggers alerts for negative news
- Supports SMS alerts with Twilio for negative news
- Shows everything in a clean dashboard with filters

## Project Structure

- `app.py` - Flask routes and app startup
- `scraper.py` - news scraping logic
- `sentiment.py` - text cleaning, sentiment analysis, tagging, and department mapping
- `database.py` - SQLite helper functions
- `templates/dashboard.html` - dashboard page
- `static/style.css` - styling
- `static/app.js` - refresh and analysis actions

## How To Run

1. Create a virtual environment:

```bash
python -m venv venv
```

2. Activate it:

```bash
venv\Scripts\activate
```

3. Install packages:

```bash
pip install -r requirements.txt
```

4. Create a `.env` file in the project folder and add your Twilio values:

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_real_auth_token
TWILIO_FROM_PHONE=+1234567890
ALERT_TO_PHONE=+919876543210
```

5. Start the Flask app:

```bash
python app.py
```

6. Open the dashboard:

```text
http://127.0.0.1:5000/dashboard
```

## SMS Alert Setup

Create a `.env` file before starting the app:

```env
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_real_auth_token
TWILIO_FROM_PHONE=+1234567890
ALERT_TO_PHONE=+919876543210
```

The app now loads `.env` automatically. If these values are missing, it will safely fall back to SMS simulation in the console.

## Main Routes

- `/scrape` - fetch and store latest news
- `/analyze` - run sentiment analysis on stored articles
- `/dashboard` - view the dashboard
- `/api/news` - return article data in JSON format

## Step-By-Step Flow

1. The scraper loads news feeds and article pages.
2. The app stores the articles in SQLite.
3. The sentiment module cleans text and predicts sentiment.
4. The system assigns a department and tags.
5. Negative articles trigger an SMS alert through Twilio, or a console simulation if Twilio is not configured.
6. The dashboard shows the final results with filters.
