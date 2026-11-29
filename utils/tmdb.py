import requests
from requests.adapters import HTTPAdapter, Retry
import streamlit as st

API_KEY = st.secrets["TMDB_API_KEY"]
BASE_URL = "https://api.themoviedb.org/3"

# ---------------------------------------------------------
# One shared session, reused across calls, with automatic
# retries on connection resets / rate limiting / 5xx errors.
# ---------------------------------------------------------
_session = requests.Session()
_session.headers.update({"User-Agent": "Cinetomy/1.0"})

_retries = Retry(
    total=3,
    backoff_factor=0.5,               # 0.5s, 1s, 2s between retries
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
)
_session.mount("https://", HTTPAdapter(max_retries=_retries))

REQUEST_TIMEOUT = 8  # seconds


def _get(url, params):
    """Safe GET wrapper: never raises, returns {} on any failure."""
    try:
        resp = _session.get(url, params=params, timeout=REQUEST_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException:
        return {}


def _pick_trailer_key(videos_json):
    """Given a /movie/{id}/videos response, return the best YouTube trailer key or None."""
    videos = videos_json.get("results", [])

    youtube_trailers = [
        v for v in videos
        if v.get("site") == "YouTube" and v.get("type") == "Trailer"
    ]
    if not youtube_trailers:
        return None

    official = [v for v in youtube_trailers if v.get("official")]
    chosen = official[0] if official else youtube_trailers[0]
    return chosen.get("key")


@st.cache_data(show_spinner=False)
def get_trailer(movie_title, tmdb_id=None):
    """
    Returns a YouTube trailer URL for the given movie, or None if
    no trailer is found or the request fails.

    Pass tmdb_id when you already have it (e.g. from
    cinetomy_movie_metadata.csv) to skip the search call entirely —
    faster and avoids mismatches on ambiguous titles.
    """

    resolved_id = tmdb_id

    # Only search by title if we don't already know the TMDB id
    if not resolved_id:
        search_json = _get(
            f"{BASE_URL}/search/movie",
            params={"api_key": API_KEY, "query": movie_title},
        )
        results = search_json.get("results", [])
        if not results:
            return None
        resolved_id = results[0]["id"]

    videos_json = _get(
        f"{BASE_URL}/movie/{int(resolved_id)}/videos",
        params={"api_key": API_KEY},
    )
    key = _pick_trailer_key(videos_json)

    if not key:
        return None

    return f"https://www.youtube.com/watch?v={key}"