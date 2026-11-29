import streamlit as st


def render_movie_card(row):
    """
    Render a premium Netflix-style movie recommendation card.
    """

    tags = []

    if row["is_sequel_or_franchise"] == 1:
        tags.append("🎞 Franchise")

    if row["family_friendly"] >= 0.75:
        tags.append("👨‍👩‍👧 Family")

    if row["has_no_flaws"] == 1:
        tags.append("⭐ Polished")

    st.markdown("<div class='poster-card'>", unsafe_allow_html=True)

    # ------------------------
    # Poster
    # ------------------------

    if row.get("poster_url"):
        st.markdown("<div class='poster-image'>", unsafe_allow_html=True)
        st.image(row["poster_url"], use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    else:
        st.markdown(
            """
            <div class="poster-placeholder">
                No Poster
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ------------------------
    # Rating
    # ------------------------

    st.markdown(
        f"""
        <div class="poster-rating">
            ⭐ {row['predicted_score']:.2f}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ------------------------
    # Movie Title
    # ------------------------

    st.markdown(
        f"""
        <div class="poster-title">
            {row['movie_title']}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ------------------------
    # Genres
    # ------------------------

    genres = row.get("genres", "")

    if genres:
        display = " • ".join(genres.split(",")[:2])

        st.markdown(
            f"""
            <div class="poster-genre">
                {display}
            </div>
            """,
            unsafe_allow_html=True,
        )

    else:
        st.markdown(
            """
            <div class="poster-genre">
                Genre unavailable
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ------------------------
    # Tags
    # ------------------------

    if tags:
        st.markdown(
            f"""
            <div class="poster-tags">
                {" • ".join(tags)}
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="poster-tags">
                &nbsp;
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)

    # ------------------------
    # Button
    # ------------------------

    if st.button(
        "🎬 View Details",
        key=f"detail_btn_{row.name}",
        use_container_width=True,
    ):
        st.session_state.selected_movie = row["movie_title"]
        st.rerun()