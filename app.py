"""
Main Flask application for the News app.
Handles routes, auth, and user interaction endpoints.
"""
from datetime import datetime
import os
from flask import Flask, app, render_template, redirect, url_for, request, session, jsonify, flash
from authlib.integrations.flask_client import OAuth
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
from models import db, User, Like
from gnews_client import GNewsClient
from recommender import build_personalized_feed
from collections import Counter
import spacy

from models import db, User, Like

# Load spaCy English NLP model
nlp = spacy.load("en_core_web_sm")

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config['SECRET_KEY'] = os.getenv("SECRET_KEY") or "dev-secret"
    os.makedirs("instance", exist_ok=True)
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///" + os.path.join(BASE_DIR, "instance", "app.db")
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    # OAuth (Google)
    oauth = OAuth(app)
    oauth.register(
        name='google',
        client_id=os.getenv("GOOGLE_CLIENT_ID"),
        client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={'scope': 'openid email profile'},
    )

    gnews = GNewsClient(os.getenv("GNEWS_API_KEY"))

    with app.app_context():
        db.create_all()

    # ---------- public index & search ----------
    @app.route('/')
    def index():
        """
        Public home page: general headlines and a search box.
        """
        q = request.args.get('q')
        if q:
            results = gnews.search(q, max_results=20)
        else:
            # general headlines
            results = gnews.top_headlines(max_results=20)
        if results[0] == 0:
            return redirect(url_for('error_page'))
        return render_template('index.html', articles=results, user=get_current_user())

    # ---------- signup & login ----------
    @app.route('/signup', methods=['GET', 'POST'])
    def signup():
        """
        Signup page: collects email, password (simple), tags (comma separated), location (country code), language.
        NOTE: password storage is intentionally minimal for brevity - in prod use salted hashing (werkzeug.security).
        """
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            tags = request.form.get('tags', '')
            location = request.form.get('location', '')
            language = request.form.get('language', '')
            if User.query.filter_by(email=email).first():
                flash("Email already exists. Please log in.", "warning")
                return redirect(url_for('login'))

            user = User(email=email, password=password, tags=tags, location=location, language=language)
            db.session.add(user)
            db.session.commit()
            session['user_id'] = user.id
            return redirect(url_for('dashboard'))
        return render_template('signup.html')

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        """
        Traditional login (email/password).
        """
        if request.method == 'POST':
            email = request.form.get('email')
            password = request.form.get('password')
            user = User.query.filter_by(email=email, password=password).first()
            if user:
                session['user_id'] = user.id
                return redirect(url_for('dashboard'))
            flash("Invalid credentials", "danger")
        return render_template('login.html')

    # ---------- Google OAuth ----------
    @app.route('/oauth/login')
    def oauth_login():
        session['nonce'] = os.urandom(16).hex()
        redirect_uri = url_for('oauth_callback', _external=True)
        return oauth.google.authorize_redirect(redirect_uri, nonce=session['nonce'])

    @app.route('/oauth/callback')
    def oauth_callback():
        token = oauth.google.authorize_access_token()
        userinfo = oauth.google.parse_id_token(token, nonce=session['nonce'])
        # userinfo contains email, name, picture, sub
        email = userinfo.get('email')
        # find or create
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(email=email, password='', tags='', location='', language='')
            db.session.add(user)
            db.session.commit()
        session['user_id'] = user.id
        return redirect(url_for('dashboard'))

    @app.route('/logout')
    def logout():
        session.pop('user_id', None)
        return redirect(url_for('index'))

    # ---------- dashboard (personalized) ----------
    @app.route('/dashboard')
    def dashboard():
        """
        Personalized home for signed-in user: uses tags, likes, and location/language to fetch & rank news.
        """
        user = get_current_user()
        if not user:
            return redirect(url_for('login'))

        # fetch some candidate articles (country/language prioritized)
        candidates = gnews.top_headlines(country=user.location or None,
                                         lang=user.language or None,
                                         max_results=60)
        if candidates[0] == 0:
            return redirect(url_for('error_page'))
        personalized = build_personalized_feed(user, candidates)
        return render_template('dashboard.html', articles=personalized, user=user)

    # ---------- profile (edit interests) ----------
    @app.route('/profile', methods=['GET', 'POST'])
    def profile():
        current_user = get_current_user()
        if not current_user:
            return redirect(url_for('login'))

        if request.method == "POST":
            # Update profile info
            current_user.tags = request.form.get("tags", "")
            current_user.location = request.form.get("location", "")
            current_user.language = request.form.get("language", "")
            db.session.commit()
            flash("Profile updated.", "success")
            return redirect(url_for("profile"))

        # Fetch user's likes
        liked_articles = Like.query.filter_by(user_id=current_user.id).all()

        # Extract interests from liked article titles using NLP
        interests_counter = Counter()
        for article in liked_articles:
            if article.title:
                doc = nlp(article.title)
                for chunk in doc.noun_chunks:
                    token_text = chunk.text.strip().lower()
                    if len(token_text) > 2 and not token_text.isnumeric():
                        interests_counter[token_text] += 1

        # Get top 5 interests
        top_interests = [tag for tag, _ in interests_counter.most_common(5)]

        return render_template(
            "profile.html",
            user=current_user,
            top_interests=top_interests
        )

    # ---------- like/unlike endpoint ----------
    @app.route('/like', methods=['POST'])
    def like():
        """
        Ajax endpoint: toggle like for a user on an article.
        Payload: { article_id, title, url, source, published_at }
        """
        user = get_current_user()
        if not user:
            return jsonify({'ok': False, 'msg': 'not authenticated'}), 401

        data = request.json or {}
        article_id = data.get('article_id')
        liked = Like.query.filter_by(user_id=user.id, article_id=article_id).first()
        if liked:
            db.session.delete(liked)
            db.session.commit()
            return jsonify({'ok': True, 'liked': False})
        # add like
        published_at_str = data.get("published_at")
        published_at = "1999-01-01T00:00:00Z"
        if published_at_str:
            try:
                # Your timestamp ends with 'Z' -> UTC time
                published_at = datetime.strptime(published_at_str, "%Y-%m-%dT%H:%M:%SZ")
            except ValueError:
                # If format changes, handle or log it
                pass
        new_like = Like(user_id=user.id,
                        article_id=article_id,
                        title=data.get('title', '')[:512],
                        url=data.get('url', '')[:1024],
                        source=data.get('source', '')[:256],
                        published_at=published_at)
        db.session.add(new_like)
        db.session.commit()
        return jsonify({'ok': True, 'liked': True})

    # ---------- search API for client-side (optional) ----------
    @app.route('/api/search')
    def api_search():
        q = request.args.get('q')
        if not q:
            return jsonify([])
        results = gnews.search(q, max_results=30)
        return jsonify(results)
    
    @app.route("/error")
    def error_page():
        return render_template("error.html"), 503


    def get_current_user():
        uid = session.get('user_id')
        if not uid:
            return None
        return User.query.get(uid)

    # attach to app so tests or other modules can import
    app.db = db
    app.gnews = gnews
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
