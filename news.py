"""Fetching articles and finding related coverage, with no paid APIs.

- fetch_article_content: the original BeautifulSoup + newspaper3k scraping.
- find_related_articles: Google News RSS search first, then Bing News RSS,
  then the GDELT DOC 2.0 API. All are free and need no key.

Network results are cached with st.cache_data so repeat runs are fast and
the public services are not hit again for the same article.
"""

import re
import time
import urllib.parse

import feedparser
import newspaper
import requests
import streamlit as st
from bs4 import BeautifulSoup

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'}
TIMEOUT = 20
CACHE_SECONDS = 6 * 60 * 60

GOOGLE_NEWS_RSS = "https://news.google.com/rss/search"
BING_NEWS_RSS = "https://www.bing.com/news/search"
GDELT_DOC_API = "https://api.gdeltproject.org/api/v2/doc/doc"
GDELT_MIN_INTERVAL = 5.5  # GDELT allows one request every 5 seconds.
GDELT_TIME_BUDGET = 20  # Seconds; GDELT is a last resort, so never wait long.

MIN_RELATED = 3
MAX_RELATED = 6

# Two-part public suffixes, so bbc.co.uk counts as "bbc.co.uk", not "co.uk".
_SECOND_LEVEL = {"co", "com", "org", "net", "gov", "ac", "edu", "ne", "or"}


def outlet_of(url):
    """The outlet's registered domain, e.g. edition.cnn.com -> cnn.com."""
    host = urllib.parse.urlparse(url).netloc.lower().split(":")[0]
    if host.startswith("www."):
        host = host[4:]
    parts = host.split(".")
    if len(parts) >= 3 and parts[-2] in _SECOND_LEVEL and len(parts[-1]) == 2:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


@st.cache_data(show_spinner=False, ttl=CACHE_SECONDS, max_entries=200)
def fetch_article_content(url):
    # Attempt with BeautifulSoup
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')
        content = soup.find('article')

        if content is None:
            for tag in ['main', 'div']:
                content = soup.find(tag)
                if content:
                    break

        if content is not None:
            text = content.get_text(separator='\n', strip=True)
            return text
    except requests.exceptions.RequestException as e:
        # print statements for error
        print(
            f"BeautifulSoup method failed for {url}. Error: {e}. Attempting newspaper3k...", flush=True)

    # If BeautifulSoup method didn't work, fallback to newspaper3k
    try:
        article = newspaper.Article(url=url, language='en')
        article.download()
        article.parse()
        return str(article.text)
    except Exception as e:
        # If newspaper3k also fails, then print an error message
        print(
            f"Could not fetch article content from {url} using both BeautifulSoup and newspaper3k. Error: {e}.", flush=True)
        return None


@st.cache_data(show_spinner=False, ttl=CACHE_SECONDS, max_entries=200)
def fetch_headline(url):
    """Returns (headline or None, error message or None)."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    except requests.exceptions.RequestException as e:
        return None, f"Error fetching article: {e}"

    if not response.ok:
        return None, f"Error fetching article: Status code {response.status_code}"

    soup = BeautifulSoup(response.content, 'html.parser')
    headline = soup.find('h1')

    # If the headline isn't found in <h1>, try the Open Graph title.
    if not headline:
        og_title = soup.find('meta', property='og:title')
        if og_title and og_title.get('content'):
            return og_title.get('content'), None

    return (headline.get_text().strip() if headline else None), None


# ---------------------------------------------------------------- related ---

def _clean_keywords(keywords):
    cleaned = []
    for k in keywords:
        k = re.sub(r"[^\w\s'&.-]", " ", str(k)).strip(" .-'")
        k = re.sub(r"\s+", " ", k)
        if len(k) >= 3 and k.lower() not in {c.lower() for c in cleaned}:
            cleaned.append(k)
    return cleaned


def _resolve_url(link):
    """Follow plain HTTP redirects. Returns None if we stay on Google News."""
    if outlet_of(link) != "google.com":
        return link
    try:
        r = requests.get(link, headers=HEADERS, timeout=TIMEOUT,
                         allow_redirects=True)
        if outlet_of(r.url) != "google.com":
            return r.url
    except requests.exceptions.RequestException:
        pass
    return None


@st.cache_data(show_spinner=False, ttl=CACHE_SECONDS, max_entries=200)
def google_news_search(query):
    """Google News RSS search. Returns a list of article dicts.

    Each dict has url (None when the Google link could not be resolved to the
    publisher's page), title and outlet (the publisher's domain).
    """
    params = {"q": query, "hl": "en-US", "gl": "US", "ceid": "US:en"}
    response = requests.get(GOOGLE_NEWS_RSS, params=params, headers=HEADERS,
                            timeout=TIMEOUT)
    response.raise_for_status()
    feed = feedparser.parse(response.content)

    results = []
    links_resolve = True
    for entry in feed.entries[:30]:
        source = entry.get("source") or {}
        outlet = outlet_of(source.get("href", "")) if source.get("href") else None
        url = None
        if links_resolve:
            url = _resolve_url(entry.link)
            # Google News links are usually encoded redirects that need
            # JavaScript. If the first one doesn't resolve, skip the rest.
            if url is None:
                links_resolve = False
        title = re.sub(r"\s+-\s+[^-]+$", "", entry.get("title", "")).strip()
        results.append({"url": url, "title": title,
                        "outlet": outlet or (outlet_of(url) if url else None),
                        "source": "Google News"})
    return results


@st.cache_data(show_spinner=False, ttl=CACHE_SECONDS, max_entries=200)
def bing_news_search(query):
    """Bing News RSS search. Its links carry the publisher's URL."""
    response = requests.get(BING_NEWS_RSS, params={"q": query, "format": "rss"},
                            headers=HEADERS, timeout=TIMEOUT)
    response.raise_for_status()
    feed = feedparser.parse(response.content)
    results = []
    for entry in feed.entries:
        link = entry.get("link", "")
        params = urllib.parse.parse_qs(urllib.parse.urlparse(link).query)
        url = params.get("url", [link])[0]
        if outlet_of(url) in ("bing.com", "msn.com"):
            continue  # Bing/MSN pages are copies, not the original outlet.
        results.append({"url": url, "title": entry.get("title", ""),
                        "outlet": outlet_of(url), "source": "Bing News"})
    return results


_last_gdelt_call = [0.0]


def _gdelt_request(query, deadline):
    """One GDELT DOC 2.0 call, spaced and retried for its 5-second limit."""
    params = {"query": f"{query} sourcelang:english", "mode": "ArtList",
              "format": "json", "maxrecords": "75", "sort": "HybridRel",
              "timespan": "3months"}
    for attempt in range(3):
        wait = GDELT_MIN_INTERVAL - (time.time() - _last_gdelt_call[0])
        if time.time() + max(wait, 0) > deadline:
            break
        if wait > 0:
            time.sleep(wait)
        _last_gdelt_call[0] = time.time()
        response = requests.get(GDELT_DOC_API, params=params,
                                headers=HEADERS, timeout=30)
        if response.status_code == 429:
            continue  # The spacing at the top of the loop waits for us.
        response.raise_for_status()
        text = response.text.strip()
        if not text.startswith("{"):
            # GDELT answers bad queries with a plain-text message.
            print(f"GDELT message for {query!r}: {text[:200]}", flush=True)
            return []
        return [{"url": a["url"], "title": a.get("title", ""),
                 "outlet": outlet_of(a["url"]), "source": "GDELT"}
                for a in response.json().get("articles", [])]
    raise requests.exceptions.RetryError("GDELT rate limit: try again shortly")


def _gdelt_term(keyword):
    return f'"{keyword}"' if " " in keyword else keyword


@st.cache_data(show_spinner=False, ttl=CACHE_SECONDS, max_entries=200)
def gdelt_search(keywords):
    """GDELT search: all keywords first, then any of them if that's too narrow."""
    keywords = list(keywords)[:6]
    strict = " ".join(_gdelt_term(k) for k in keywords[:4])
    loose = "(" + " OR ".join(_gdelt_term(k) for k in keywords) + ")"
    attempts = [strict] + ([loose] if len(keywords) > 1 else [])

    deadline = time.time() + GDELT_TIME_BUDGET
    found = []
    for query in attempts:
        found.extend(_gdelt_request(query, deadline))
        if len({a["outlet"] for a in found}) > MAX_RELATED:
            break
    return found


def _same_title(a, b):
    norm = lambda t: re.sub(r"\W+", " ", (t or "").lower()).strip()
    return bool(a) and bool(b) and norm(a) == norm(b)


def find_related_articles(keywords, input_url, input_headline=None):
    """Find 3-6 articles on the same story from outlets other than input_url's.

    Returns (articles, notes): articles is a list of dicts with url, title,
    outlet and source; notes is a list of short messages about fallbacks.
    """
    keywords = _clean_keywords(keywords)
    notes = []
    if not keywords:
        return [], ["No usable keywords to search with."]

    input_outlet = outlet_of(input_url)
    seen_outlets = {input_outlet}
    seen_urls = {input_url}
    related = []

    def add(candidates):
        for a in candidates:
            if len(related) >= MAX_RELATED:
                return
            if not a.get("url") or a["url"] in seen_urls:
                continue
            if not a.get("outlet") or a["outlet"] in seen_outlets:
                continue
            # Same headline on another site is a syndicated copy, not
            # different coverage.
            if _same_title(a.get("title"), input_headline):
                continue
            seen_urls.add(a["url"])
            seen_outlets.add(a["outlet"])
            related.append(a)

    # 1) Google News RSS
    gnews = []
    try:
        gnews = google_news_search(" ".join(keywords))
        add(gnews)
        if gnews and not any(a["url"] for a in gnews):
            notes.append("Google News found coverage, but its links could not "
                         "be opened directly, so PRISM used other free news "
                         "searches for the article links.")
    except Exception as e:
        notes.append(f"Google News search failed ({e}).")

    # 2) Bing News RSS
    if len(related) < MIN_RELATED:
        try:
            add(bing_news_search(" ".join(keywords)))
        except Exception as e:
            notes.append(f"Bing News search failed ({e}).")

    # 3) GDELT, the last resort (strict rate limit).
    if len(related) < MIN_RELATED:
        try:
            add(gdelt_search(tuple(keywords)))
        except Exception as e:
            notes.append(f"GDELT search failed ({e}).")

    return related, notes
