from __future__ import annotations

import logging
import requests
try:
    import defusedxml.ElementTree as ET
except ImportError:
    import xml.etree.ElementTree as ET  # type: ignore[no-redef]
from textblob import TextBlob
from typing import Dict, Any

logger = logging.getLogger(__name__)


def _ensure_textblob_corpora() -> None:
    """
    Ensure NLTK corpora required by TextBlob (noun_phrases, tokenize)
    are present. Safe no-op if already downloaded. Runs once at import.
    Required for Streamlit Community Cloud where corpora are not
    pre-installed.
    """
    try:
        import nltk  # noqa: F401
    except ImportError:
        return  # nltk missing — TextBlob will fail gracefully elsewhere

    import nltk
    required = [
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("taggers/averaged_perceptron_tagger", "averaged_perceptron_tagger"),
        ("taggers/averaged_perceptron_tagger_eng", "averaged_perceptron_tagger_eng"),
        ("corpora/brown", "brown"),
        ("corpora/conll2000", "conll2000"),
    ]
    for probe, package in required:
        try:
            nltk.data.find(probe)
        except LookupError:
            try:
                nltk.download(package, quiet=True)
            except Exception as exc:  # noqa: BLE001 — don't block app startup
                logger.debug("NLTK download of %s skipped: %s", package, exc)


_ensure_textblob_corpora()

_STOPWORDS = {
    "the", "a", "an", "is", "will", "be", "to", "of", "in", "on",
    "at", "for", "by", "and", "or", "but", "if", "when", "with",
    "are", "was", "were", "has", "have", "had", "do", "does", "did",
    "that", "this", "it", "its", "as", "from",
}

class NewsSentimentAnalyzer:
    """Fetches news via Google News RSS and analyzes sentiment"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": "ZerveHack/1.0 (hackathon)"})

    def _extract_keywords(self, question: str) -> str:
        """Extract top-3 keyword candidates from a question string.

        Uses TextBlob noun_phrases when available, otherwise falls back to
        simple stopword filtering.
        """
        try:
            blob = TextBlob(question)
            phrases = blob.noun_phrases
            if phrases:
                return " ".join(list(phrases)[:3])
        except Exception:
            pass

        words = question.split()
        candidates = [
            w.strip("?,.'\"")
            for w in words
            if w.lower().strip("?,.'\"") not in _STOPWORDS and len(w) > 2
        ]
        return " ".join(candidates[:3])

    def get_news_sentiment(self, query: str, limit: int = 15) -> Dict[str, Any]:
        """
        Fetches news related to a query, performs sentiment analysis,
        and extracts volume and sentiment polarity.
        """
        params = {
            "q": query,
            "hl": "en-US",
            "gl": "US",
            "ceid": "US:en",
        }
        try:
            response = self.session.get(
                "https://news.google.com/rss/search",
                params=params,
                timeout=10,
            )
        except requests.RequestException as e:
            logger.error("Failed to fetch news feed: %s", e)
            return {
                "query": query,
                "avg_sentiment_polarity": 0.0,
                "mention_volume": 0,
                "sample_headlines": [],
                "is_valid": False,
            }

        if response.status_code != 200:
            logger.warning("News feed returned HTTP %s for query: %s", response.status_code, query)
            return {
                "query": query,
                "avg_sentiment_polarity": 0.0,
                "mention_volume": 0,
                "sample_headlines": [],
                "is_valid": False,
            }

        root = ET.fromstring(response.content)
        items = root.findall('.//item')

        sentiments = []
        titles = []
        for item in items[:limit]:
            title_el = item.find('title')
            if title_el is None or not title_el.text:
                continue
            title = title_el.text
            blob = TextBlob(title)
            sentiments.append(blob.sentiment.polarity)
            titles.append(title)

        avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0.0
        mention_volume = len(items)
        is_valid = any(s != 0.0 for s in sentiments)

        return {
            "query": query,
            "avg_sentiment_polarity": avg_sentiment,
            "mention_volume": mention_volume,
            "sample_headlines": titles[:3],
            "is_valid": is_valid,
        }

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    analyzer = NewsSentimentAnalyzer()
    logger.info("Testing News Sentiment Analyzer...")
    res = analyzer.get_news_sentiment("economy inflation")
    print(f"Query: {res['query']}")
    print(f"Sentiment: {res['avg_sentiment_polarity']:.2f}")
    print(f"Volume: {res['mention_volume']}")
    print(f"Valid: {res['is_valid']}")
    print("Samples:", res['sample_headlines'])
