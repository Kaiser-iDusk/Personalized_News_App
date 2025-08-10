"""
SQLAlchemy models for users and likes, with interest extraction support.
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import re
import collections

db = SQLAlchemy()

class User(db.Model):
    """
    User model holds email/password and preference metadata:
    tags: comma-separated user interests (e.g. "ai,python,movies")
    location: ISO country code (e.g. "us", "in")
    language: two-letter language code (e.g. "en", "hi")
    """
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(256), unique=True, nullable=False)
    password = db.Column(db.String(256), nullable=True)
    tags = db.Column(db.String(1024), default="")
    location = db.Column(db.String(16), default="")
    language = db.Column(db.String(8), default="")

    likes = db.relationship("Like", backref="user", lazy="dynamic")

    def tag_list(self):
        """Return list of normalized tags the user provided manually."""
        return [t.strip().lower() for t in (self.tags or "").split(',') if t.strip()]

    def top_interests_from_likes(self, limit=5):
        """
        Analyze liked articles using simple NLP and return top interest keywords.
        This method combines title & description tokens, filters stopwords, 
        and ranks by frequency.
        """
        from collections import Counter
        import nltk

        # Ensure stopwords are available
        try:
            stopwords = set(nltk.corpus.stopwords.words("english"))
        except LookupError:
            nltk.download("stopwords")
            stopwords = set(nltk.corpus.stopwords.words("english"))

        # Tokenize liked article titles/descriptions
        all_tokens = []
        for like in self.likes:
            text = f"{like.title or ''} {like.description or ''}"
            tokens = re.findall(r"[a-zA-Z]{3,}", text.lower())  # only words ≥3 letters
            tokens = [t for t in tokens if t not in stopwords]
            all_tokens.extend(tokens)

        counter = Counter(all_tokens)
        return [word for word, _ in counter.most_common(limit)]


class Like(db.Model):
    """
    Like model for articles liked by users.
    article_id: stable identifier for the article (hash of URL or the URL)
    """
    __tablename__ = "likes"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    article_id = db.Column(db.String(1024), nullable=False, index=True)
    title = db.Column(db.String(512))
    description = db.Column(db.Text)  # New: store description for better NLP
    url = db.Column(db.String(1024))
    source = db.Column(db.String(256))
    published_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
