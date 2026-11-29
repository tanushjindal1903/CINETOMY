import streamlit as st
import pandas as pd
import numpy as np
import joblib
import random
import time
import base64
import re
from components.cards import render_movie_card
from utils.tmdb import get_trailer
from streamlit_searchbox import st_searchbox

def get_base64_image(image_path):
    with open(image_path, "rb") as img:
        return base64.b64encode(img.read()).decode()

st.set_page_config(
    page_title="Cinetomy",
    page_icon="🎬",
    layout="wide"
)
# ============================================================
# Page setup
# ============================================================

# ============================================================
# Welcome Screen (shows only once per session)
# ============================================================

if "welcome_done" not in st.session_state:

    bg_image = get_base64_image("assets/welcome_background.png")

    placeholder = st.empty()

    # --------------------------------------------------------
    # Stage 1: Background only
    # --------------------------------------------------------

    placeholder.markdown(f"""
    <style>

    .intro-screen {{
        display:flex;
        justify-content:center;
        align-items:center;

        width:100vw;
        height:100vh;

        position:fixed;
        top:0;
        left:0;

        z-index:9999;

        background-image:url("data:image/png;base64,{bg_image}");
        background-size:cover;
        background-position:center;
        background-repeat:no-repeat;
    }}

    </style>

    <div class="intro-screen"></div>

    """, unsafe_allow_html=True)

    # Show cinematic background first
    time.sleep(1)

    # --------------------------------------------------------
    # Stage 2: Welcome popup
    # --------------------------------------------------------

    placeholder.markdown(f"""
    <style>

    .intro-screen {{
        display:flex;
        justify-content:center;
        align-items:center;

        width:100vw;
        height:100vh;

        position:fixed;
        top:0;
        left:0;

        z-index:9999;

        background-image:url("data:image/png;base64,{bg_image}");
        background-size:cover;
        background-position:center;
        background-repeat:no-repeat;
    }}

    .intro-text {{
        text-align:center;
        font-family:'Playfair Display', serif;

        display:flex;
        flex-direction:column;
        justify-content:center;
        align-items:center;

        width:100%;

        animation:introPop 0.45s ease-out forwards;
    }}

    .intro-small {{
        color:#E0D7C4;
        font-size:34px;
        letter-spacing:8px;
        margin-bottom:10px;
        text-shadow:0 0 4px rgba(0,0,0,0.6);
    }}

    .intro-large {{
        color:#D4A64A;
        font-size:110px;
        font-weight:700;
        letter-spacing:10px;

        text-shadow:
            0 0 8px rgba(212,166,74,0.15);
    }}

    @keyframes introPop {{

        0% {{
            opacity:0;
            transform:scale(0.65);
        }}

        70% {{
            opacity:1;
            transform:scale(1.05);
        }}

        100% {{
            opacity:1;
            transform:scale(1);
        }}
    }}

    </style>

    <div class="intro-screen">
        <div class="intro-text">
            <div class="intro-small">WELCOME TO</div>
            <div class="intro-large">CINETOMY</div>
        </div>
    </div>

    """, unsafe_allow_html=True)

    # Keep visible just long enough to read
    time.sleep(0.8)

    placeholder.empty()

    st.session_state.welcome_done = True

    st.rerun()
# ============================================================
# Load CSS
# ============================================================

def load_css():
    with open("styles/theme.css", "r", encoding="utf-8") as css_file:
        st.markdown(
            f"<style>{css_file.read()}</style>",
            unsafe_allow_html=True
        )

load_css()

# ============================================================
# Curated cinema trivia — static, rotates once per session
# ============================================================
TRIVIA = [
    "The word 'Bollywood' comes from blending Bombay (now Mumbai) and Hollywood.",
    "India produces more feature films annually than any other country in the world.",
    "Toy Story (1995) was the first feature film made entirely with computer animation.",
    "The Lumière brothers held one of the first public film screenings in Paris in 1895.",
    "Alfred Hitchcock was nominated for Best Director five times but never won competitively.",
    "The 180-degree rule is a basic film editing guideline used to keep spatial geography consistent for the viewer.",
    "Charlie Chaplin composed the musical scores for several of his own films.",
    "The Oscars statuette's official name is the 'Academy Award of Merit.'",
]

if "trivia_pick" not in st.session_state:
    st.session_state.trivia_pick = random.choice(TRIVIA)

# ============================================================
# Load model + data once, cache so it's fast on every rerun
# ============================================================
@st.cache_resource
def load_model():
    model = joblib.load("model/cinetomy_final_model.pkl")
    feature_cols = joblib.load("model/cinetomy_feature_columns.pkl")
    return model, feature_cols

@st.cache_data
def load_data():
    return pd.read_csv("data/cinetomy_final_model_ready_dataset.csv")

model, feature_cols = load_model()
df = load_data()

# ============================================================
# Load TMDB metadata (genres, posters, banners, streaming) and merge
# ============================================================
@st.cache_data
def load_metadata():
    try:
        return pd.read_csv("data/cinetomy_movie_metadata.csv")
    except FileNotFoundError:
        return None

metadata_df = load_metadata()
if metadata_df is not None:
    df = df.merge(metadata_df, on="movie_title", how="left")
    for col in ["genres", "overview", "streaming_IN", "streaming_US", "poster_url", "backdrop_url"]:
        if col in df.columns:
            df[col] = df[col].fillna("")
else:
    # Metadata file not present yet — app still works, just without genre/poster/streaming info
    df["genres"] = ""
    df["overview"] = ""
    df["streaming_IN"] = ""
    df["streaming_US"] = ""
    df["poster_url"] = ""
    df["backdrop_url"] = ""

ALL_GENRES = sorted({
    g.strip() for genre_str in df["genres"] if genre_str
    for g in genre_str.split(",") if g.strip()
})
# ============================================================
# Search Function
# ============================================================

def search_movies(searchterm: str):

    if not searchterm:
        return []

    searchterm = searchterm.lower().strip()

    titles = df["movie_title"].dropna().unique()

    ranked = []

    for title in titles:

        lower = title.lower()

        # Highest priority: starts with search term
        if lower.startswith(searchterm):
            priority = 0

        # Second priority: any word starts with search term
        elif any(word.startswith(searchterm) for word in lower.split()):
            priority = 1

        # Third priority: contains search term
        elif searchterm in lower:
            priority = 2

        else:
            continue

        ranked.append((priority, len(title), title))

    ranked.sort()

    return [movie for _, _, movie in ranked[:10]]     
# ============================================================
# Hero banner (Discover screen only)
# ============================================================
if st.session_state.get("selected_movie") is None:
    st.markdown("""
    <div class="hero">
        <div class="hero-strip"></div>
        <div class="hero-content">
            <p class="hero-title">🎬 Cinetomy</p>
            <p class="hero-tagline">
                Not sure what to watch? Start with how you feel.
            </p>
        </div>
        <div class="hero-strip"></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="trivia-box">
        <span class="trivia-label">Did you know?</span>
        {st.session_state.trivia_pick}
    </div>
    """, unsafe_allow_html=True)
    
st.markdown("## 🔍 Search Movies")

selected_movie = st_searchbox(
    search_function=search_movies,
    placeholder="Search any movie...",
    label="",
    key="movie_search",
)

if selected_movie:

    st.session_state.selected_movie = selected_movie

    st.rerun()
# ============================================================
# Shared helper: rank a filtered set of movies by predicted score
# ============================================================
def rank_movies(filtered_df, top_n=5):
    if len(filtered_df) == 0:
        return None
    X = filtered_df[feature_cols]
    filtered_df = filtered_df.copy()
    filtered_df["predicted_score"] = model.predict(X)
    return filtered_df.sort_values("predicted_score", ascending=False).head(top_n)

import shap

# ============================================================
# Explainability — real SHAP-based "why this movie" reasons
# ============================================================
# SHAP (SHapley Additive exPlanations) gives per-prediction attribution:
# how much each feature pushed THIS specific prediction up or down relative
# to the model's average prediction. This is a proper, direction-aware
# explanation, not an approximation.
FEATURE_LABELS = {
    "mood_happy": "Happy mood", "mood_sad": "Sad mood", "mood_bittersweet": "Bittersweet mood",
    "mood_energized": "Energized mood", "mood_neutral": "Neutral mood",
    "ending_type_satisfying": "Satisfying ending", "ending_type_earned": "Earned ending",
    "ending_type_ambiguous": "Ambiguous ending", "ending_type_abrupt": "Abrupt ending",
    "ending_type_rushed": "Rushed ending",
    "like_plot_twists": "Has plot twists", "like_strong_pacing": "Strong pacing",
    "like_tight_structure": "Tight structure", "like_unpredictable": "Unpredictable story",
    "dislike_cliche": "Cliché elements", "dislike_narrative_inconsistency": "Narrative inconsistency",
    "dislike_plot_holes": "Plot holes", "dislike_predictable": "Predictability",
    "family_friendly": "Family-friendliness", "has_no_flaws": "Overall polish",
    "is_sequel_or_franchise": "Sequel/franchise status", "animal_harm": "Animal harm content",
    "photosensitivity_warnings": "Photosensitivity concerns", "accessibility_score": "Accessibility",
    "content_sensitivity_score": "Content sensitivity", "num_liking_reasons": "Number of likable traits",
    "num_disliking_reasons": "Number of dislikable traits", "plot_reason_net_score": "Plot reasoning balance",
    "pacing_x_originality": "Pacing & originality combo", "visuals_x_soundtrack": "Visual & sound combo",
    "immersive_x_impactful": "Immersion & impact combo",
}

@st.cache_resource
def load_shap_explainer(_model):
    return shap.TreeExplainer(_model)

explainer = load_shap_explainer(model)

def get_top_reasons(row, top_n=5):
    X_row = row[feature_cols].to_frame().T
    shap_output = explainer(X_row)
    values = shap_output.values[0]
    contributions = list(zip(feature_cols, values))
    contributions.sort(key=lambda x: abs(x[1]), reverse=True)
    return contributions[:top_n]

# ============================================================
# Content-based similarity — "More like this"
# ============================================================
from sklearn.metrics.pairwise import cosine_similarity

@st.cache_data
def build_similarity_index():
    X_all = df[feature_cols].values
    title_to_idx = {t: i for i, t in enumerate(df["movie_title"])}
    return X_all, title_to_idx

X_all, title_to_idx = build_similarity_index()

def get_similar_movies(title, top_n=5):
    if title not in title_to_idx:
        return []
    idx = title_to_idx[title]
    sims = cosine_similarity(X_all[idx:idx + 1], X_all)[0]
    similar_idx = np.argsort(sims)[::-1]
    similar_idx = [i for i in similar_idx if i != idx][:top_n]
    return [
        (df.iloc[i]["movie_title"], sims[i], df.iloc[i].get("poster_url", ""))
        for i in similar_idx
    ]

def render_movie_detail(title):

    row_matches = df[df["movie_title"] == title]
    if len(row_matches) == 0:
        st.warning("Couldn't find that movie anymore.")
        if st.button("← Back to Discover"):
            st.session_state.selected_movie = None
            st.rerun()
        return

    row = row_matches.iloc[0]
    X = row[feature_cols].to_frame().T
    score = model.predict(X)[0]

    if st.button("← Back to Discover"):
        st.session_state.selected_movie = None
        st.rerun()

    if row["backdrop_url"]:
        st.markdown(f"""
        <div style="width:100%; height:340px; border-radius:16px; overflow:hidden;
                    margin-bottom:24px; background-image:url('{row['backdrop_url']}');
                    background-size:cover; background-position:center;
                    border:1px solid #2a2820;"></div>
        """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 3])
    with col1:
        if row["poster_url"]:
            st.image(row["poster_url"], use_container_width=True)
    with col2:
        st.markdown(f"<h1 style='color:#D4A64A; font-family: Playfair Display, serif;'>{row['movie_title']}</h1>", unsafe_allow_html=True)
        if row["release_year"]:
            st.caption(f"Released: {int(row['release_year']) if str(row['release_year']).isdigit() else row['release_year']}")
        if row["genres"]:
            genre_pills = "".join(f'<span class="tag-pill">{g.strip()}</span>' for g in row["genres"].split(","))
            st.markdown(genre_pills, unsafe_allow_html=True)
        st.markdown(f"<p class='score-badge' style='text-align:left; margin-top:12px;'>{score:.2f}</p><p class='score-label' style='text-align:left;'>Predicted score</p>", unsafe_allow_html=True)

        with st.expander("🔍 Why this score?"):
            st.caption(
                "Powered by SHAP — shows how much each trait pushed this movie's "
                "score up or down compared to the model's average prediction."
            )
            reasons = get_top_reasons(row, top_n=5)
            if not reasons:
                st.write("No strongly contributing traits found for this movie.")
            else:
                for col, contribution in reasons:
                    label = FEATURE_LABELS.get(col, col.replace("_", " ").title())
                    if contribution > 0:
                        st.markdown(f"- 🔼 **{label}** — pushed the score up")
                    else:
                        st.markdown(f"- 🔽 **{label}** — pulled the score down")

        if row["overview"]:
            st.write(row["overview"])
        else:
            st.caption("No synopsis available for this title yet.")

        st.markdown("---")

        st.subheader("🎬 Official Trailer")

        trailer_url = get_trailer(row["movie_title"], tmdb_id=row.get("tmdb_id"))

        if trailer_url:
            st.video(trailer_url)
        else:
            st.info("Trailer not available for this movie.")

        st.subheader("Where to watch")

        streaming_in = row.get("streaming_IN", "")
        streaming_us = row.get("streaming_US", "")

        wcol1, wcol2 = st.columns(2)

        with wcol1:
            st.markdown("**🇮🇳 India**")

            if streaming_in:
                for platform in streaming_in.split(","):
                    st.markdown(
                        f'<span class="tag-pill">{platform.strip()}</span>',
                        unsafe_allow_html=True,
                    )
            else:
                st.caption(
                    "Not currently available on a tracked streaming platform in India."
                )

        with wcol2:
            st.markdown("**🇺🇸 United States**")

            if streaming_us:
                for platform in streaming_us.split(","):
                    st.markdown(
                        f'<span class="tag-pill">{platform.strip()}</span>',
                        unsafe_allow_html=True,
                    )
            else:
                st.caption(
                    "Not currently available on a tracked streaming platform in the US."
                )
        streaming_in = row.get("streaming_IN", "")
        streaming_us = row.get("streaming_US", "")
        wcol1, wcol2 = st.columns(2)
        with wcol1:
            st.markdown("**🇮🇳 India**")
            if streaming_in:
                for platform in streaming_in.split(","):
                    st.markdown(f'<span class="tag-pill">{platform.strip()}</span>', unsafe_allow_html=True)
            else:
                st.caption("Not currently available on a tracked streaming platform in India.")
        with wcol2:
            st.markdown("**🇺🇸 United States**")
            if streaming_us:
                for platform in streaming_us.split(","):
                    st.markdown(f'<span class="tag-pill">{platform.strip()}</span>', unsafe_allow_html=True)
            else:
                st.caption("Not currently available on a tracked streaming platform in the US.")

    st.subheader("More like this")
    st.caption(
        "Based on shared traits (mood, ending style, pacing, preferences) — "
        "not necessarily the same genre."
    )
    similar = get_similar_movies(title, top_n=5)
    if not similar:
        st.caption("No similar movies found.")
    else:
        sim_cols = st.columns(5)
        for i, (sim_title, sim_score, sim_poster) in enumerate(similar):
            with sim_cols[i]:
                if sim_poster:
                    st.image(sim_poster, use_container_width=True)
                else:
                    st.markdown(
                        '<div style="width:100%; aspect-ratio:2/3; background:#1f1e24; '
                        'border-radius:8px; display:flex; align-items:center; '
                        'justify-content:center; color:#5a5748; font-size:12px; '
                        'text-align:center; padding:8px;">No poster</div>',
                        unsafe_allow_html=True,
                    )
                st.markdown(f"**{sim_title}**")
                st.caption(f"Similarity: {sim_score:.2f}")
                if st.button("View ▸", key=f"similar_btn_{title}_{i}"):
                    st.session_state.selected_movie = sim_title
                    st.rerun()

if "selected_movie" not in st.session_state:
    st.session_state.selected_movie = None

# ============================================================
# Sidebar — user preference inputs (hidden while viewing a movie detail page)
# ============================================================
if st.session_state.selected_movie is None:
    with st.sidebar:
        st.header("Your Preferences")

        selected_genres = st.multiselect("Genre (optional)", ALL_GENRES)

        mood = st.radio(
            "What mood are you in for?",
            ["Any", "Happy", "Sad", "Bittersweet", "Energized", "Neutral"],
        )

        ending = st.radio(
            "Preferred ending style?",
            ["Any", "Satisfying", "Earned", "Ambiguous", "Abrupt", "Rushed"],
        )

        allow_sequel = st.checkbox("Okay with sequels/franchise movies", value=True)
        family_friendly_only = st.checkbox("Family-friendly only")
        avoid_animal_harm = st.checkbox("Avoid movies with animal harm")
        avoid_photosensitivity = st.checkbox("Avoid photosensitivity warnings")

        st.subheader("What do you enjoy?")
        like_twists = st.checkbox("Plot twists")
        like_pacing = st.checkbox("Strong pacing")
        like_structure = st.checkbox("Tight structure")
        like_unpredictable = st.checkbox("Unpredictability")

        st.subheader("What turns you off?")
        dislike_cliche = st.checkbox("Clichés")
        dislike_inconsistency = st.checkbox("Narrative inconsistency")
        dislike_plotholes = st.checkbox("Plot holes")
        dislike_predictable = st.checkbox("Predictability")

        num_results = st.slider("Number of recommendations", 3, 20, 10)

    # ============================================================
    # Filtering — narrow the catalog based on hard preferences
    # ============================================================
    filtered = df.copy()

    mood_map = {
        "Happy": "mood_happy", "Sad": "mood_sad", "Bittersweet": "mood_bittersweet",
        "Energized": "mood_energized", "Neutral": "mood_neutral",
    }
    if mood != "Any":
        filtered = filtered[filtered[mood_map[mood]] == 1]

    ending_map = {
        "Satisfying": "ending_type_satisfying", "Earned": "ending_type_earned",
        "Ambiguous": "ending_type_ambiguous", "Abrupt": "ending_type_abrupt",
        "Rushed": "ending_type_rushed",
    }
    if ending != "Any":
        filtered = filtered[filtered[ending_map[ending]] == 1]

    if selected_genres:
        filtered = filtered[filtered["genres"].apply(
            lambda g: any(genre in g for genre in selected_genres)
        )]

    if not allow_sequel:
        filtered = filtered[filtered["is_sequel_or_franchise"] == 0]

    if family_friendly_only:
        filtered = filtered[filtered["family_friendly"] >= 0.75]

    if avoid_animal_harm:
        filtered = filtered[filtered["animal_harm"] <= 0]

    if avoid_photosensitivity:
        filtered = filtered[filtered["photosensitivity_warnings"] <= 0]

    if like_twists:
        filtered = filtered[filtered["like_plot_twists"] == 1]
    if like_pacing:
        filtered = filtered[filtered["like_strong_pacing"] == 1]
    if like_structure:
        filtered = filtered[filtered["like_tight_structure"] == 1]
    if like_unpredictable:
        filtered = filtered[filtered["like_unpredictable"] == 1]

    if dislike_cliche:
        filtered = filtered[filtered["dislike_cliche"] == 0]
    if dislike_inconsistency:
        filtered = filtered[filtered["dislike_narrative_inconsistency"] == 0]
    if dislike_plotholes:
        filtered = filtered[filtered["dislike_plot_holes"] == 0]
    if dislike_predictable:
        filtered = filtered[filtered["dislike_predictable"] == 0]

    st.write(f"### {len(filtered)} movies match your preferences")

    top = rank_movies(filtered, top_n=num_results)
    if top is None:
        st.warning("No movies match all these filters — try loosening a few preferences.")
    else:
        cols_per_row = 5

        for start in range(0, len(top), cols_per_row):

            cols = st.columns(cols_per_row)

            batch = top.iloc[start:start+cols_per_row]

            for col, (_, row) in zip(cols, batch.iterrows()):
                with col:
                    render_movie_card(row)

else:
    # ============================================================
    # Movie detail page — shown after clicking "View Details"
    # ============================================================
    render_movie_detail(st.session_state.selected_movie)


# ============================================================
# Rule-based chatbot — response logic
# ============================================================
MOOD_KEYWORDS = {
    "happy": "mood_happy", "sad": "mood_sad", "bittersweet": "mood_bittersweet",
    "energized": "mood_energized", "energetic": "mood_energized", "neutral": "mood_neutral",
}
LIKE_KEYWORDS = {
    "twist": "like_plot_twists", "pacing": "like_strong_pacing",
    "structure": "like_tight_structure", "unpredictable": "like_unpredictable",
}
DISLIKE_KEYWORDS = {
    "cliche": "dislike_cliche", "cliché": "dislike_cliche",
    "plot hole": "dislike_plot_holes", "predictable": "dislike_predictable",
    "inconsistent": "dislike_narrative_inconsistency",
}
CASUAL_HEY = ["hey", "yo", "sup", "what's up", "whats up"]
FORMAL_GREETINGS = ["hello", "hi", "good morning", "good evening", "good afternoon"]
HOW_ARE_YOU = ["how are you", "how're you", "how are u", "how you doing", "hows it going", "how's it going"]
WHO_ARE_YOU = ["who are you", "what's your name", "whats your name", "who r u", "your name"]
THANKS = ["thanks", "thank you", "appreciate"]
BYES = ["bye", "goodbye", "see you", "see ya"]
HELP_WORDS = ["help", "what can you do", "commands", "options"]
TRIVIA_WORDS = ["fact", "trivia", "fun fact"]
CATALOG_PATTERNS = [
    r"what (all )?(movies|films) (do you have|are (in|available))",
    r"how many (movies|films)",
    r"your catalog",
    r"what do you have",
]
RECOMMEND_WORDS = ["recommend", "suggest", "something to watch", "movie for", "watch tonight"]
LOOKUP_PHRASES = ["tell me about", "info on", "information on", "details on", "what is"]

CASUAL_HEY_REPLIES = [
    "Hey, what's up? 🍿 Looking for something to watch?",
    "Heyyy! What are you in the mood for tonight?",
    "Hey! Ready to find you something good.",
]
FORMAL_GREETING_REPLIES = [
    "Hi there! What kind of mood are you in tonight?",
    "Hello! Tell me what you're feeling like watching, or just ask me for a suggestion.",
]
HOW_ARE_YOU_REPLIES = [
    "I'm doing great, thanks for asking! Ready to help you find something good. How about you?",
    "Can't complain — I run on popcorn and good recommendations. How are you doing?",
]
THANKS_REPLIES = ["You're welcome! Anything else you'd like to watch?", "Anytime! Enjoy the movie 🎬"]
BYE_REPLIES = ["See you next time — enjoy the movie!", "Catch you later! Happy watching 🍿"]

def find_keyword(text, keyword_map):
    for kw, col in keyword_map.items():
        if re.search(r"\b" + re.escape(kw) + r"\b", text):
            return col
    return None

def contains_any(text, phrases):
    return any(re.search(r"\b" + re.escape(p) + r"\b", text) for p in phrases)

def handle_recommend(text):
    f = df.copy()
    mood_col = find_keyword(text, MOOD_KEYWORDS)
    if mood_col:
        f = f[f[mood_col] == 1]
    if re.search(r"\bno sequel|not a sequel|avoid sequel", text):
        f = f[f["is_sequel_or_franchise"] == 0]
    if re.search(r"\bfamily.friendly|kids|children\b", text):
        f = f[f["family_friendly"] >= 0.75]
    if re.search(r"no animal harm|avoid animal harm", text):
        f = f[f["animal_harm"] <= 0]
    like_col = find_keyword(text, LIKE_KEYWORDS)
    if like_col:
        f = f[f[like_col] == 1]
    dislike_col = find_keyword(text, DISLIKE_KEYWORDS)
    if dislike_col:
        f = f[f[dislike_col] == 0]

    top_r = rank_movies(f, top_n=3)
    if top_r is None:
        return "Hmm, nothing matched all of that — want to loosen it up a bit? Or check the sidebar filters for more options."
    lines = ["Here's what I'd suggest:"]
    for _, row in top_r.iterrows():
        lines.append(f"- **{row['movie_title']}** (predicted score: {row['predicted_score']:.2f})")
    return "\n".join(lines)

def handle_lookup(text):
    query = text
    for phrase in LOOKUP_PHRASES:
        query = query.replace(phrase, "")
    query = query.strip(" ?.!")
    if not query:
        return "Which movie do you want to know about? Try: 'tell me about Inception'."
    matches = df[df["movie_title"].str.lower().str.contains(re.escape(query.lower()), na=False)]
    if len(matches) == 0:
        return f"I couldn't find a movie matching '{query}' in the catalog."
    if len(matches) > 1:
        names = ", ".join(matches["movie_title"].head(5).tolist())
        return f"I found a few matches: {names}. Could you be more specific?"
    row = matches.iloc[0]
    X = row[feature_cols].to_frame().T
    score = model.predict(X)[0]
    tags = []
    if row["is_sequel_or_franchise"] == 1:
        tags.append("part of a sequel/franchise")
    if row["family_friendly"] >= 0.75:
        tags.append("family-friendly")
    if row["has_no_flaws"] == 1:
        tags.append("highly polished, few flaws")
    tag_text = ", ".join(tags) if tags else "no notable tags"
    return f"**{row['movie_title']}** — predicted score {score:.2f}. It's {tag_text}."

def handle_catalog_question():
    n_total = len(df)
    n_happy = int(df["mood_happy"].sum())
    n_sad = int(df["mood_sad"].sum())
    return (
        f"I've got **{n_total} movies** in my catalog — a real mix of moods, "
        f"including around {n_happy} happy picks and {n_sad} sadder ones, plus "
        f"bittersweet, energized, and neutral vibes too. Want me to recommend one, "
        f"or are you looking for something specific?"
    )

def generate_response(user_text):
    text = user_text.lower().strip()

    if contains_any(text, WHO_ARE_YOU):
        return "I'm Alex, your movie partner 🎬 I help you find something good to watch — just tell me your mood, or ask me anything about the catalog."
    if contains_any(text, HOW_ARE_YOU):
        return random.choice(HOW_ARE_YOU_REPLIES)
    if contains_any(text, CASUAL_HEY):
        return random.choice(CASUAL_HEY_REPLIES)
    if contains_any(text, FORMAL_GREETINGS):
        return random.choice(FORMAL_GREETING_REPLIES)
    if contains_any(text, THANKS):
        return random.choice(THANKS_REPLIES)
    if contains_any(text, BYES):
        return random.choice(BYE_REPLIES)
    if contains_any(text, HELP_WORDS):
        return (
            "I'm Alex, your movie partner. Here's what I can do:\n"
            "- **Recommend** a movie — e.g. 'recommend a happy movie, no sequels'\n"
            "- **Look up** a movie — e.g. 'tell me about The Matrix'\n"
            "- Tell you **what's in my catalog** — just ask\n"
            "- Share a **fun fact** — just ask\n"
            "- Say hi, bye, or ask how I'm doing anytime!"
        )
    if contains_any(text, TRIVIA_WORDS):
        return random.choice(TRIVIA)
    if any(re.search(p, text) for p in CATALOG_PATTERNS):
        return handle_catalog_question()
    if contains_any(text, LOOKUP_PHRASES):
        return handle_lookup(text)
    if contains_any(text, RECOMMEND_WORDS) or find_keyword(text, MOOD_KEYWORDS):
        return handle_recommend(text)

    return (
        "Not totally sure what you mean there — I'm a simple rule-based bot, so I work "
        "best with direct asks. Try 'recommend a sad movie', 'tell me about Inception', "
        "or just type 'help' to see everything I can do."
    )

# ============================================================
# Floating chat widget — toggle button + popup panel
# ============================================================
if "chat_open" not in st.session_state:
    st.session_state.chat_open = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = [
        {"role": "assistant", "content": "Hey, Alex here — your movie partner 🎬 Ask me for a recommendation, look up a movie, or just say hi!"}
    ]

toggle_box = st.container(key="chat_toggle_btn")
with toggle_box:
    icon = "✕" if st.session_state.chat_open else "💬"
    if st.button(icon, key="chat_toggle_button"):
        st.session_state.chat_open = not st.session_state.chat_open
        st.rerun()

if st.session_state.chat_open:
    panel = st.container(key="chat_panel")
    with panel:
        st.markdown('<div class="chat-panel-header">🎬 Alex — Your Movie Partner</div>', unsafe_allow_html=True)

        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        with st.form(key="chat_widget_form", clear_on_submit=True):
            user_input = st.text_input("Message", label_visibility="collapsed", placeholder="Ask me anything...")
            submitted = st.form_submit_button("Send")

        if submitted and user_input:
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            response = generate_response(user_input)
            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.rerun()