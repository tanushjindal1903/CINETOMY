# =========================================================
# TMDB Metadata Enrichment — Cinetomy Project (Google Colab)
# =========================================================
# Fetches genre, overview, poster/banner images, and streaming
# availability (India + US) for every movie in your dataset.
#
# Paste each # CELL block into its own Colab cell, in order.
# =========================================================

# CELL 1 — Install requests (usually already available, but just in case)
!pip install requests -q


# CELL 2 — Set your TMDB API key
# Paste the key you copied from themoviedb.org (Settings -> API)
TMDB_API_KEY = "PASTE_YOUR_KEY_HERE"


# CELL 3 — Upload your dataset
from google.colab import files
uploaded = files.upload()  # choose cinetomy_augmented_dataset.csv

import pandas as pd
df = pd.read_csv("cinetomy_augmented_dataset.csv")
print(df.shape)
titles = df["movie_title"].tolist()
print(f"Movies to enrich: {len(titles)}")


# CELL 4 — Enrichment function (search + details + watch providers in one call)
import requests
import time

BASE_URL = "https://api.themoviedb.org/3"
IMG_BASE = "https://image.tmdb.org/t/p"

def fetch_movie_metadata(title, api_key, max_retries=3):
    result = {
        "movie_title": title,
        "tmdb_id": None,
        "genres": "",
        "overview": "",
        "release_year": "",
        "poster_url": "",
        "backdrop_url": "",
        "streaming_IN": "",
        "streaming_US": "",
        "match_found": False,
    }

    for attempt in range(max_retries):
        try:
            search_resp = requests.get(
                f"{BASE_URL}/search/movie",
                params={"api_key": api_key, "query": title},
                timeout=10,
            )
            if search_resp.status_code == 429:
                time.sleep(2)
                continue
            search_resp.raise_for_status()
            search_data = search_resp.json()
            break
        except requests.exceptions.RequestException:
            time.sleep(1)
            search_data = {"results": []}
    else:
        return result

    if not search_data.get("results"):
        return result

    movie_id = search_data["results"][0]["id"]
    result["tmdb_id"] = movie_id
    result["match_found"] = True

    try:
        details_resp = requests.get(
            f"{BASE_URL}/movie/{movie_id}",
            params={"api_key": api_key, "append_to_response": "watch/providers"},
            timeout=10,
        )
        details_resp.raise_for_status()
        details = details_resp.json()
    except requests.exceptions.RequestException:
        return result

    result["genres"] = ", ".join(g["name"] for g in details.get("genres", []))
    result["overview"] = details.get("overview", "")
    release_date = details.get("release_date", "")
    result["release_year"] = release_date[:4] if release_date else ""

    if details.get("poster_path"):
        result["poster_url"] = f"{IMG_BASE}/w500{details['poster_path']}"
    if details.get("backdrop_path"):
        result["backdrop_url"] = f"{IMG_BASE}/w1280{details['backdrop_path']}"

    providers = details.get("watch/providers", {}).get("results", {})
    for region, key in [("IN", "streaming_IN"), ("US", "streaming_US")]:
        region_data = providers.get(region, {})
        flatrate = region_data.get("flatrate", [])
        result[key] = ", ".join(p["provider_name"] for p in flatrate)

    return result


# CELL 5 — Run enrichment for every movie (takes a while for 2,500+ movies — grab a coffee)
import pandas as pd

records = []
for i, title in enumerate(titles):
    records.append(fetch_movie_metadata(title, TMDB_API_KEY))
    if i % 50 == 0:
        print(f"Processed {i}/{len(titles)}")
    time.sleep(0.05)  # be polite to the API

metadata_df = pd.DataFrame(records)
print(metadata_df.shape)
print("Matched:", metadata_df["match_found"].sum(), "/", len(metadata_df))


# CELL 6 — Save and download
metadata_df.to_csv("cinetomy_movie_metadata.csv", index=False)

from google.colab import files
files.download("cinetomy_movie_metadata.csv")
