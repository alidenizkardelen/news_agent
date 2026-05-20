RSS_FEEDS = {
    "technology": [
        "https://techcrunch.com/feed/",
        "https://www.theverge.com/rss/index.xml",
        "https://feeds.wired.com/wired/index",
        "https://feeds.arstechnica.com/arstechnica/index",
        "https://www.technologyreview.com/feed/",
    ],
    "world": [
        "https://feeds.bbci.co.uk/news/world/rss.xml",
        "https://apnews.com/hub/world-news?format=rss",
        "https://www.aljazeera.com/xml/rss/all.xml",
        "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
    ],
    "finance": [
        "https://feeds.bloomberg.com/markets/news.rss",
        "https://search.cnbc.com/rs/search/combinedcms/view.xml?partnerId=wrss01&id=10000664",
        "https://www.ft.com/?format=rss",
        "https://feeds.marketwatch.com/marketwatch/topstories/",
    ],
    "guitar": [
        "https://www.reddit.com/r/fingerstyle/.rss",
        "https://www.reddit.com/r/guitarlessons/.rss",
        "https://www.premierguitar.com/rss",
        "https://acousticguitar.com/feed/",
        "https://acousticmusicscene.com/feed",
    ],
    "turkey": [
        "https://www.trthaber.com/sondakika.rss",
        "https://www.hurriyet.com.tr/rss/anasayfa",
        "https://www.sabah.com.tr/rss/anasayfa.xml",
        "https://www.ntv.com.tr/son-dakika.rss",
    ],
}

NEWSAPI_CATEGORIES = {
    "technology": "technology",
    "world": "general",
    "finance": "business",
}

# Kategori başına keyword araması (NewsAPI /v2/everything endpoint'i kullanır)
NEWSAPI_KEYWORDS = {
    "guitar": "fingerstyle guitar",
    "turkey": "Türkiye",
}

# Bu kategoriler zaten hedef dilde olduğu için çeviri yapılmaz
NO_TRANSLATE_CATEGORIES = {"turkey"}

CATEGORY_LABELS = {
    "technology": "Teknoloji",
    "world": "Dünya & Siyaset",
    "finance": "Finans & Ekonomi",
    "guitar": "Gitar & Fingerstyle",
    "turkey": "Türkiye",
}
