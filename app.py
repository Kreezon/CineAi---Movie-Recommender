import requests
import streamlit as st

# =============================
# CONFIG
# =============================
API_BASE = "https://movie-rec-466x.onrender.com" or "http://127.0.0.1:8000"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

st.set_page_config(page_title="CineAi", page_icon="🎬", layout="wide")

# =============================
# 🔥 STYLES (CineAi Theme)
# =============================
st.markdown("""
<style>

/* Background */
body {
    background-color: #0e1117;
}

/* Container */
.block-container {
    padding-top: 1rem;
    padding-bottom: 2rem;
    max-width: 1400px;
}

/* Text */
.small-muted {
    color: #9ca3af;
    font-size: 0.9rem;
}

/* Movie title */
.movie-title {
    font-size: 0.95rem;
    font-weight: 500;
    color: #e5e7eb;
    margin-top: 6px;
    height: 2.4rem;
    overflow: hidden;
}

/* Card (glass effect) */
.card {
    border-radius: 18px;
    padding: 12px;
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(0, 255, 200, 0.15);
    transition: all 0.3s ease;
}

/* Hover effect */
.card:hover {
    transform: scale(1.03);
    border: 1px solid #00ffcc;
    box-shadow: 0px 0px 20px rgba(0,255,200,0.2);
}

/* Buttons */
.stButton>button {
    background: linear-gradient(135deg, #00ffcc, #00c3ff);
    color: black;
    border-radius: 10px;
    border: none;
    padding: 6px 12px;
    font-weight: 600;
}

.stButton>button:hover {
    background: linear-gradient(135deg, #00c3ff, #00ffcc);
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #111827;
}

/* Divider */
hr {
    border: 1px solid rgba(255,255,255,0.1);
}

</style>
""", unsafe_allow_html=True)

# =============================
# STATE
# =============================
if "view" not in st.session_state:
    st.session_state.view = "home"
if "selected_tmdb_id" not in st.session_state:
    st.session_state.selected_tmdb_id = None

def goto_home():
    st.session_state.view = "home"
    st.rerun()

def goto_details(tmdb_id):
    st.session_state.view = "details"
    st.session_state.selected_tmdb_id = tmdb_id
    st.rerun()

# =============================
# API
# =============================
@st.cache_data(ttl=30)
def api_get(path, params=None):
    try:
        r = requests.get(f"{API_BASE}{path}", params=params, timeout=20)
        return r.json(), None
    except Exception as e:
        return None, str(e)

# =============================
# POSTER GRID
# =============================
def poster_grid(cards, cols=6):
    if not cards:
        st.info("No movies found")
        return

    rows = (len(cards) + cols - 1) // cols
    idx = 0

    for _ in range(rows):
        colset = st.columns(cols)
        for c in colset:
            if idx >= len(cards):
                break

            m = cards[idx]
            idx += 1

            with c:
                st.markdown("<div class='card'>", unsafe_allow_html=True)

                if m.get("poster_url"):
                    st.image(m["poster_url"], use_column_width=True)

                if st.button("Open", key=f"{m['tmdb_id']}_{idx}"):
                    goto_details(m["tmdb_id"])

                st.markdown(
                    f"<div class='movie-title'>{m['title']}</div>",
                    unsafe_allow_html=True
                )

                st.markdown("</div>", unsafe_allow_html=True)

# =============================
# SIDEBAR
# =============================
with st.sidebar:
    st.markdown("## 🤖 CineAi")
    st.caption("Your AI Movie Assistant")

    if st.button("🏠 Home"):
        goto_home()

    st.markdown("---")

    home_category = st.selectbox(
        "Category",
        ["trending", "popular", "top_rated", "now_playing", "upcoming"]
    )

    grid_cols = st.slider("Grid Columns", 4, 8, 6)

# =============================
# HEADER
# =============================
st.markdown("<h1 style='color:#00ffcc;'>🎬 CineAi</h1>", unsafe_allow_html=True)
st.markdown(
    "<div class='small-muted'>Search → Discover → AI recommends your next favorite movie 🎯</div>",
    unsafe_allow_html=True
)
st.divider()

# =============================
# HOME
# =============================
if st.session_state.view == "home":

    query = st.text_input("Search movies...", placeholder="Avengers, Batman, Love...")

    if query:
        data, err = api_get("/tmdb/search", {"query": query})

        if data:
            cards = []
            for m in data.get("results", []):
                cards.append({
                    "tmdb_id": m["id"],
                    "title": m["title"],
                    "poster_url": f"{TMDB_IMG}{m['poster_path']}" if m.get("poster_path") else None
                })

            st.markdown("### 🔍 Results")
            poster_grid(cards, grid_cols)
        else:
            st.error(err)

    else:
        data, err = api_get("/home", {"category": home_category})

        if data:
            st.markdown(f"### 🔥 {home_category.upper()}")
            poster_grid(data, grid_cols)
        else:
            st.error(err)

# =============================
# DETAILS
# =============================
elif st.session_state.view == "details":

    tmdb_id = st.session_state.selected_tmdb_id

    if st.button("← Back"):
        goto_home()

    data, err = api_get(f"/movie/id/{tmdb_id}")

    if not data:
        st.error(err)
        st.stop()

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        if data.get("poster_url"):
            st.image(data["poster_url"])
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown(f"## {data['title']}")
        st.write(data.get("overview", "No description"))
        st.markdown("</div>", unsafe_allow_html=True)

    st.divider()

    st.markdown("### 🤖 Recommendations")

    recs, _ = api_get("/recommend/genre", {"tmdb_id": tmdb_id})

    if recs:
        poster_grid(recs, 6)