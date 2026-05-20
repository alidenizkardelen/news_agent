#!/usr/bin/env python3
"""
Haber Agent - RSS + NewsAPI kaynaklarından haber toplayıp Claude ile özetler,
Gmail üzerinden günlük özet e-postası gönderir.
"""

import os
import smtplib
import logging
import hashlib
from datetime import datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import feedparser
import requests
import schedule
import time
from deep_translator import GoogleTranslator
from dotenv import load_dotenv

from rss_sources import RSS_FEEDS, NEWSAPI_CATEGORIES, NEWSAPI_KEYWORDS, NO_TRANSLATE_CATEGORIES, CATEGORY_LABELS

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("news_agent.log"),
    ],
)
log = logging.getLogger(__name__)

NEWS_API_KEY = os.getenv("NEWS_API_KEY")
GMAIL_SENDER = os.getenv("GMAIL_SENDER")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
GMAIL_RECIPIENT = os.getenv("GMAIL_RECIPIENT")
MAX_ARTICLES = int(os.getenv("MAX_ARTICLES_PER_CATEGORY", "5"))

RSS_BROWSER_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)


def fetch_rss_articles(category: str) -> list[dict]:
    articles = []
    cutoff = datetime.utcnow() - timedelta(hours=24)

    for url in RSS_FEEDS.get(category, []):
        try:
            raw = requests.get(url, headers={"User-Agent": RSS_BROWSER_UA}, timeout=10)
            raw.raise_for_status()
            feed = feedparser.parse(raw.content)
            for entry in feed.entries[:10]:
                published = entry.get("published_parsed")
                if published:
                    pub_dt = datetime(*published[:6])
                    if pub_dt < cutoff:
                        continue

                title = entry.get("title", "").strip()
                link = entry.get("link", "").strip()
                summary = entry.get("summary", "") or entry.get("description", "")

                if title and link:
                    articles.append({
                        "title": title,
                        "url": link,
                        "summary": summary[:500] if summary else "",
                        "source": feed.feed.get("title", url),
                    })
        except Exception as e:
            log.warning(f"RSS fetch failed for {url}: {e}")

    return articles


def fetch_newsapi_articles(category: str) -> list[dict]:
    if not NEWS_API_KEY:
        return []

    keyword = NEWSAPI_KEYWORDS.get(category)
    try:
        if keyword:
            resp = requests.get(
                "https://newsapi.org/v2/everything",
                params={
                    "q": keyword,
                    "language": "en",
                    "sortBy": "publishedAt",
                    "pageSize": 20,
                    "apiKey": NEWS_API_KEY,
                },
                timeout=10,
            )
        else:
            resp = requests.get(
                "https://newsapi.org/v2/top-headlines",
                params={
                    "category": NEWSAPI_CATEGORIES.get(category, "general"),
                    "language": "en",
                    "pageSize": 20,
                    "apiKey": NEWS_API_KEY,
                },
                timeout=10,
            )
        resp.raise_for_status()
        data = resp.json()

        articles = []
        for item in data.get("articles", []):
            if item.get("title") and "[Removed]" not in item.get("title", ""):
                articles.append({
                    "title": item["title"].strip(),
                    "url": item.get("url", ""),
                    "summary": (item.get("description") or "")[:500],
                    "source": item.get("source", {}).get("name", "NewsAPI"),
                })
        return articles
    except Exception as e:
        log.warning(f"NewsAPI fetch failed for {category}: {e}")
        return []


def deduplicate(articles: list[dict]) -> list[dict]:
    seen = set()
    unique = []
    for a in articles:
        key = hashlib.md5(a["title"].lower().encode()).hexdigest()
        if key not in seen:
            seen.add(key)
            unique.append(a)
    return unique


def collect_articles() -> dict[str, list[dict]]:
    result = {}
    for category in RSS_FEEDS:
        log.info(f"Fetching {category} news...")
        rss = fetch_rss_articles(category)
        api = fetch_newsapi_articles(category)
        combined = deduplicate(rss + api)[:MAX_ARTICLES * 3]
        result[category] = combined[:MAX_ARTICLES]
        log.info(f"  {category}: {len(result[category])} articles")
    return result


def translate_text(text: str) -> str:
    if not text or not text.strip():
        return text
    try:
        return GoogleTranslator(source="auto", target="tr").translate(text[:4999])
    except Exception as e:
        log.warning(f"Translation failed, using original: {e}")
        return text


def build_summary_html(articles_by_category: dict[str, list[dict]]) -> str:
    sections = []
    for category, articles in articles_by_category.items():
        if not articles:
            continue
        label = CATEGORY_LABELS.get(category, category)
        should_translate = category not in NO_TRANSLATE_CATEGORIES
        items_html = ""
        for a in articles[:MAX_ARTICLES]:
            title = translate_text(a["title"]) if should_translate else a["title"]
            title_html = (
                f'<a href="{a["url"]}">{title}</a>'
                if a.get("url")
                else title
            )
            raw_desc = a.get("summary", "").strip()
            description = translate_text(raw_desc) if should_translate else raw_desc
            source_html = f'<small>{a["source"]}</small>' if a.get("source") else ""
            items_html += (
                f"<li>"
                f"<strong>{title_html}</strong>"
                f'{"<br>" + description if description else ""}'
                f'{"<br>" + source_html if source_html else ""}'
                f"</li>\n"
            )
        sections.append(f"<h2>{label}</h2>\n<ul>\n{items_html}</ul>")

    return "\n\n".join(sections)


def build_email_html(summary_html: str) -> str:
    date_str = datetime.now().strftime("%d %B %Y, %A")
    return f"""<!DOCTYPE html>
<html lang="tr">
<head>
  <meta charset="UTF-8">
  <style>
    body {{ font-family: Georgia, serif; max-width: 700px; margin: 0 auto; padding: 20px; color: #222; }}
    h1 {{ background: #1a1a2e; color: white; padding: 16px 24px; border-radius: 8px; font-size: 22px; }}
    h2 {{ color: #1a1a2e; border-bottom: 2px solid #1a1a2e; padding-bottom: 6px; margin-top: 32px; }}
    ul {{ padding-left: 20px; line-height: 1.8; }}
    li {{ margin-bottom: 12px; }}
    a {{ color: #0066cc; text-decoration: none; }}
    .footer {{ margin-top: 40px; font-size: 12px; color: #888; border-top: 1px solid #ddd; padding-top: 12px; }}
  </style>
</head>
<body>
  <h1>📰 Günlük Haber Özeti — {date_str}</h1>
  {summary_html}
  <div class="footer">
    Bu e-posta Claude Haber Agent tarafından otomatik oluşturulmuştur.<br>
    Kaynaklar: NewsAPI, BBC, TechCrunch, Reuters ve diğerleri.
  </div>
</body>
</html>"""


def send_email(html_content: str):
    subject = f"Günlük Haber Özeti — {datetime.now().strftime('%d %B %Y')}"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = GMAIL_SENDER
    msg["To"] = GMAIL_RECIPIENT
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    log.info(f"Sending email to {GMAIL_RECIPIENT}...")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_SENDER, GMAIL_APP_PASSWORD)
        server.sendmail(GMAIL_SENDER, GMAIL_RECIPIENT, msg.as_string())
    log.info("Email sent successfully.")


def run_agent():
    log.info("=== Haber Agent başlatıldı ===")
    try:
        articles = collect_articles()
        summary_html = build_summary_html(articles)
        email_html = build_email_html(summary_html)
        send_email(email_html)
    except Exception as e:
        log.error(f"Agent çalışırken hata oluştu: {e}", exc_info=True)
    log.info("=== Haber Agent tamamlandı ===")


def main():
    send_hour = os.getenv("SEND_HOUR", "08")
    send_minute = os.getenv("SEND_MINUTE", "00")
    send_time = f"{send_hour}:{send_minute}"

    log.info(f"Haber Agent planlandı: her gün {send_time}'de çalışacak.")

    # İlk çalıştırmada hemen bir kez çalıştır (test için kaldırabilirsiniz)
    run_agent()

    schedule.every().day.at(send_time).do(run_agent)

    while True:
        schedule.run_pending()
        time.sleep(30)


if __name__ == "__main__":
    main()
