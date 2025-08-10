"""
Small wrapper around GNews API (server-side calls using requests).
This keeps network code centralized and easy to mock in tests.
"""
import os
import requests
from urllib.parse import urlencode
from datetime import datetime

API_KEY = os.getenv("GNEWS_API_KEY")
BASE = "https://gnews.io/api/v4"

class GNewsClient:
    def __init__(self, api_key):
        self.api_key = api_key or API_KEY

    def _get(self, path, params):
        params = params.copy() if params else {}
        params['token'] = self.api_key
        url = f"{BASE}/{path}?{urlencode(params)}"
        try:
            r = requests.get(url, timeout=8)
            r.raise_for_status()
            data = r.json()
            # GNews returns 'articles' list
            return data.get('articles', [])
        except requests.RequestException as e:
            print(f"Error fetching GNews API: {e}")
            return [0]

    def top_headlines(self, country=None, lang=None, max_results=20):
        params = {'max': max_results}
        if country:
            params['country'] = country
        if lang:
            params['lang'] = lang
        return self._get('top-headlines', params)

    def search(self, q, max_results=20):
        params = {'q': q, 'max': max_results}
        return self._get('search', params)
