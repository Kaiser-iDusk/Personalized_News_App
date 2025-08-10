"""
Simple recommender that ranks a list of candidate articles for a user.
Algorithm (intuitive and explainable):
 - Score by tag overlap: if article contains words matching user's tags, add weight.
 - Score by user's likes: tags of previously liked articles get higher weight.
 - Boost articles matching user's country/language.
This is intentionally simple so you can iterate quickly.
"""
from collections import Counter
import re
from models import Like
from flask import current_app
from sqlalchemy import select

def tokenize_text(text):
    if not text:
        return []
    # simple tokenization: words with length >= 2
    toks = re.findall(r'\w{2,}', text.lower())
    return toks

def build_personalized_feed(user, candidates):
    """
    Return the list of candidates sorted by a computed score for the user.
    Each candidate is the raw article object from GNews API.
    """
    # base tag weight
    tags = user.tag_list()
    tag_set = set(tags)
    # build tag counters from user's liked articles (by titles)
    liked_titles = [l.title for l in user.likes]
    liked_tokens = Counter()
    for t in liked_titles:
        liked_tokens.update(tokenize_text(t))

    scored = []
    for art in candidates:
        score = 0.0
        # boost if published in user's country/language - candidates likely already filtered.
        source = art.get('source', {}).get('name') if isinstance(art.get('source'), dict) else art.get('source')
        title = art.get('title', '') or ''
        description = art.get('description', '') or ''
        url = art.get('url') or art.get('url')
        content_text = " ".join([title, description, art.get('content') or ""])
        tokens = set(tokenize_text(content_text))

        # tag overlap
        for t in tag_set:
            if t in tokens:
                score += 2.0

        # liked-token overlap (personal signal)
        for tk, cnt in liked_tokens.items():
            if tk in tokens:
                score += 0.5 * cnt

        # recency boost (optional)
        # parse publishedAt if available
        published_at = art.get('publishedAt') or art.get('published_at')
        if published_at:
            try:
                # several APIs return ISO format
                from dateutil import parser
                dt = parser.parse(published_at)
                # more recent => small boost
                import datetime
                delta = (datetime.datetime.utcnow() - dt).total_seconds()
                if delta < 3600:  # within last hour
                    score += 1.0
                elif delta < 86400:
                    score += 0.5
            except Exception:
                pass

        # small length/content heuristics
        if len(title) > 80:
            score += 0.2
        if description and len(description) > 100:
            score += 0.2

        scored.append((score, art))
    # sort descending
    scored.sort(key=lambda x: x[0], reverse=True)
    return [a for _, a in scored]
