# AI Article Finder

A Scrapy-based web scraper that monitors AP News for AI-related articles and delivers them to your inbox.

## What It Does

- Scrapes the AP News technology section for articles
- Filters out any articles that don't pertain to AI
- Exports results to a CSV file
- Sends an email notification for each qualifying article

## Project Structure

```
ai-article-finder/
├── ai_article_scraper/
│   ├── spiders/
│   │   └── ap_news.py       # AP News spider
│   ├── items.py             # Data models
│   ├── pipelines.py         # CSV output and email pipelines
│   ├── middlewares.py
│   └── settings.py          # Scrapy and SMTP configuration
├── tests/
│   └── test_spiders.py      # Pytest test suite
├── .env                     # Local credentials (not committed)
├── main.py
├── pyproject.toml
└── scrapy.cfg
```

## Setup

**1. Clone the repo and install dependencies:**

```bash
uv sync
uv pip install -e .
```

**2. Create a `.env` file in the project root:**

```
RECIPIENT_EMAIL=you@example.com
EMAIL_PASSWORD=your_password_here
```

**3. Configure SMTP settings in `settings.py`** with your mail provider's host and port.

## Running the Spider

```bash
uv run scrapy crawl ap_news
```

## Running Tests

```bash
uv run pytest
```

## Requirements

- Python 3.13+
- A `.env` file with valid email credentials (see Setup)
