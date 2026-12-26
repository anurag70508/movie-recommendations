import html
import time
import requests
import streamlit as st

# =============================
# CONFIG
# =============================
API_BASE = "https://movie-recommendations-rhj7.onrender.com" or "http://127.0.0.1:8000"
TMDB_IMG = "https://image.tmdb.org/t/p/w500"

CATEGORIES = [
    ("trending", "Trending"),
    ("popular", "Popular"),
    ("top_rated", "Top Rated"),
    ("now_playing", "Now Playing"),
    ("upcoming", "Upcoming"),
]

st.set_page_config(
    page_title="Movie Recommender",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# =============================
# HTML & FORMAT HELPERS
# =============================
def render_html(markup: str) -> None:
    """Strips line indentation so Streamlit never treats nested HTML as a code block."""
    compact = "\n".join(line.strip() for line in markup.splitlines() if line.strip())
    st.markdown(compact, unsafe_allow_html=True)


def safe_url(url: str | None) -> str:
    if not url:
        return ""
    s = str(url).strip()
    if s.startswith("https://") or s.startswith("http://"):
        return html.escape(s, quote=True)
    return ""


def format_year(date_str: str | None) -> str:
    if not date_str:
        return ""
    s = str(date_str).strip()
    return s[:4] if len(s) >= 4 and s[:4].isdigit() else ""


def format_rating(val) -> str:
    try:
        num = float(val)
        return f"{num:.1f}" if num > 0 else ""
    except (TypeError, ValueError):
        return ""


def truncate_text(text: str | None, max_len: int = 230) -> str:
    if not text:
        return "Discover full details, cast overview, and tailored recommendations."
    s = " ".join(str(text).split())
    if len(s) <= max_len:
        return s
    return s[: max_len - 1].rsplit(" ", 1)[0].rstrip(".,;:") + "…"


# =============================
# CINEMATIC THEME & CSS
# =============================
def inject_styles() -> None:
    render_html(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --bg-base: #080a0f;
    --bg-surface: #111520;
    --bg-elevated: #171c2b;
    --border-subtle: rgba(255, 255, 255, 0.08);
    --border-hover: rgba(255, 77, 77, 0.55);
    --text-primary: #f8fafc;
    --text-secondary: #94a3b8;
    --text-muted: #64748b;
    --accent: #e50914;
    --accent-bright: #ff3b46;
    --gold: #f5c518;
    --emerald: #22c55e;
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse 80% 50% at 15% -5%, rgba(229, 9, 20, 0.14), transparent 55%),
        radial-gradient(ellipse 65% 45% at 88% 0%, rgba(56, 189, 248, 0.09), transparent 50%),
        var(--bg-base);
    color: var(--text-primary);
}

[data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stAppDeployButton"],
footer,
#MainMenu {
    visibility: hidden;
    height: 0;
}

.block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 3rem !important;
    max-width: 1420px !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: rgba(11, 14, 22, 0.96) !important;
    border-right: 1px solid var(--border-subtle);
}

[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3,
[data-testid="stSidebar"] label {
    color: var(--text-primary) !important;
}

/* Brand Header */
.brand-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    margin-bottom: 1.15rem;
    flex-wrap: wrap;
}

.brand-left {
    display: flex;
    align-items: center;
    gap: 0.85rem;
    text-decoration: none !important;
}

.brand-mark {
    width: 44px;
    height: 44px;
    border-radius: 13px;
    background: linear-gradient(135deg, #e50914 0%, #991b1b 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.35rem;
    box-shadow: 0 8px 24px rgba(229, 9, 20, 0.35);
    flex-shrink: 0;
}

.brand-title {
    font-size: 1.55rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    color: var(--text-primary);
    line-height: 1.1;
}

.brand-title span {
    color: var(--accent-bright);
}

.brand-sub {
    font-size: 0.82rem;
    color: var(--text-secondary);
    margin-top: 2px;
}

.brand-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 13px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid var(--border-subtle);
    color: var(--text-secondary);
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.02em;
}

.brand-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--emerald);
    box-shadow: 0 0 8px rgba(34, 197, 94, 0.8);
}

/* Search Input & Controls */
div[data-testid="stTextInput"] input {
    background: rgba(17, 21, 32, 0.92) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 14px !important;
    color: var(--text-primary) !important;
    padding: 0.72rem 1rem !important;
    font-size: 0.96rem !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

div[data-testid="stTextInput"] input::placeholder {
    color: var(--text-muted) !important;
}

div[data-testid="stTextInput"] input:focus {
    border-color: var(--accent-bright) !important;
    box-shadow: 0 0 0 3px rgba(229, 9, 20, 0.2) !important;
}

div[data-baseweb="select"] > div {
    background: rgba(17, 21, 32, 0.92) !important;
    border: 1px solid rgba(255, 255, 255, 0.12) !important;
    border-radius: 12px !important;
    color: var(--text-primary) !important;
}

/* Buttons */
div.stButton > button {
    border-radius: 999px !important;
    font-weight: 600 !important;
    font-size: 0.86rem !important;
    padding: 0.45rem 1.05rem !important;
    transition: all 0.2s ease !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    background: rgba(23, 28, 43, 0.85) !important;
    color: #cbd5e1 !important;
}

div.stButton > button:hover {
    border-color: rgba(255, 255, 255, 0.3) !important;
    color: #ffffff !important;
    background: rgba(34, 41, 61, 0.95) !important;
    transform: translateY(-1px);
}

div.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #e50914 0%, #b91c1c 100%) !important;
    border-color: rgba(255, 77, 77, 0.5) !important;
    color: #ffffff !important;
    box-shadow: 0 6px 18px rgba(229, 9, 20, 0.32) !important;
}

div.stButton > button[kind="primary"]:hover {
    box-shadow: 0 8px 24px rgba(229, 9, 20, 0.48) !important;
}

/* Spotlight Hero (Home) */
.spotlight-hero {
    position: relative;
    border-radius: 22px;
    overflow: hidden;
    min-height: 330px;
    display: flex;
    align-items: flex-end;
    margin: 0.4rem 0 1.4rem 0;
    border: 1px solid rgba(255, 255, 255, 0.09);
    box-shadow: 0 22px 50px rgba(0, 0, 0, 0.55);
    background: var(--bg-surface);
}

.hero-bg {
    position: absolute;
    inset: 0;
    background-size: cover;
    background-position: center 22%;
    z-index: 0;
}

.hero-bg-blur {
    filter: blur(22px) brightness(0.5);
    transform: scale(1.12);
}

.hero-scrim {
    position: absolute;
    inset: 0;
    background:
        linear-gradient(90deg, rgba(8, 10, 15, 0.96) 0%, rgba(8, 10, 15, 0.8) 48%, rgba(8, 10, 15, 0.32) 100%),
        linear-gradient(0deg, rgba(8, 10, 15, 0.95) 0%, rgba(8, 10, 15, 0.25) 55%, rgba(8, 10, 15, 0.15) 100%);
    z-index: 1;
}

.hero-content {
    position: relative;
    z-index: 2;
    padding: 2.1rem 2.3rem;
    max-width: 680px;
}

.spotlight-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(229, 9, 20, 0.22);
    border: 1px solid rgba(255, 77, 77, 0.45);
    color: #ff8086;
    font-size: 0.7rem;
    font-weight: 800;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    margin-bottom: 0.85rem;
}

.hero-title {
    font-size: clamp(1.75rem, 3.2vw, 2.75rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.08;
    color: #ffffff;
    margin: 0 0 0.7rem 0;
}

.hero-meta-row {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 0.9rem;
}

.meta-chip {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 4px 10px;
    border-radius: 8px;
    font-size: 0.78rem;
    font-weight: 600;
    background: rgba(255, 255, 255, 0.09);
    border: 1px solid rgba(255, 255, 255, 0.12);
    color: #e2e8f0;
    backdrop-filter: blur(8px);
}

.meta-chip-gold {
    background: rgba(245, 197, 24, 0.15);
    border-color: rgba(245, 197, 24, 0.35);
    color: #fde047;
}

.hero-overview {
    color: #cbd5e1;
    font-size: 0.95rem;
    line-height: 1.55;
    margin: 0 0 1.25rem 0;
}

.hero-cta {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 10px 22px;
    border-radius: 999px;
    background: linear-gradient(135deg, #e50914 0%, #c11119 100%);
    color: #ffffff !important;
    text-decoration: none !important;
    font-size: 0.9rem;
    font-weight: 700;
    box-shadow: 0 10px 24px rgba(229, 9, 20, 0.38);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.hero-cta:hover {
    transform: translateY(-2px);
    box-shadow: 0 14px 30px rgba(229, 9, 20, 0.55);
}

/* Section Headers */
.section-header {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 0.75rem;
    margin: 1.35rem 0 0.9rem 0;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid var(--border-subtle);
}

.section-title {
    font-size: 1.22rem;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--text-primary);
    display: flex;
    align-items: center;
    gap: 8px;
}

.section-accent-bar {
    width: 4px;
    height: 18px;
    border-radius: 99px;
    background: linear-gradient(180deg, #ff3b46, #e50914);
    display: inline-block;
}

.section-meta {
    font-size: 0.8rem;
    font-weight: 600;
    color: var(--text-secondary);
}

/* Poster Grid */
.poster-grid {
    display: grid;
    gap: 1.1rem;
    margin-bottom: 1.8rem;
}

.movie-card {
    display: flex;
    flex-direction: column;
    text-decoration: none !important;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 15px;
    overflow: hidden;
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.24s ease, box-shadow 0.24s ease;
    color: inherit !important;
}

.movie-card:hover {
    transform: translateY(-6px);
    border-color: var(--border-hover);
    box-shadow: 0 18px 34px rgba(0, 0, 0, 0.58), 0 0 0 1px rgba(229, 9, 20, 0.22);
}

.poster-wrap {
    position: relative;
    aspect-ratio: 2 / 3;
    width: 100%;
    overflow: hidden;
    background: linear-gradient(160deg, #1b2234 0%, #0d1018 100%);
}

.poster-wrap img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    transition: transform 0.38s ease;
}

.movie-card:hover .poster-wrap img {
    transform: scale(1.06);
}

.poster-fallback {
    width: 100%;
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 1rem;
    text-align: center;
    color: var(--text-secondary);
    gap: 0.45rem;
    font-size: 0.82rem;
    font-weight: 600;
}

.poster-fallback .fallback-icon {
    font-size: 1.9rem;
    opacity: 0.7;
}

.poster-overlay {
    position: absolute;
    inset: 0;
    background: linear-gradient(180deg, rgba(0, 0, 0, 0) 40%, rgba(8, 10, 15, 0.88) 100%);
    opacity: 0;
    display: flex;
    align-items: flex-end;
    justify-content: center;
    padding: 0.85rem;
    transition: opacity 0.24s ease;
}

.movie-card:hover .poster-overlay {
    opacity: 1;
}

.overlay-pill {
    padding: 6px 14px;
    border-radius: 999px;
    background: rgba(229, 9, 20, 0.92);
    color: #ffffff;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.01em;
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.45);
}

.badge-rating {
    position: absolute;
    top: 9px;
    right: 9px;
    padding: 3px 8px;
    border-radius: 8px;
    background: rgba(8, 10, 15, 0.82);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(245, 197, 24, 0.4);
    color: #fde047;
    font-size: 0.72rem;
    font-weight: 700;
    z-index: 2;
}

.badge-match {
    position: absolute;
    top: 9px;
    left: 9px;
    padding: 3px 8px;
    border-radius: 8px;
    background: rgba(15, 23, 42, 0.86);
    backdrop-filter: blur(8px);
    border: 1px solid rgba(34, 197, 94, 0.5);
    color: #86efac;
    font-size: 0.7rem;
    font-weight: 700;
    z-index: 2;
}

.card-body {
    padding: 0.68rem 0.78rem 0.8rem 0.78rem;
}

.card-title {
    font-size: 0.88rem;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1.25;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
    min-height: 2.2em;
}

.card-year {
    font-size: 0.75rem;
    font-weight: 500;
    color: var(--text-muted);
    margin-top: 4px;
}

/* Details Hero */
.details-hero {
    position: relative;
    border-radius: 24px;
    overflow: hidden;
    border: 1px solid rgba(255, 255, 255, 0.09);
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.62);
    background: var(--bg-surface);
    margin: 0.5rem 0 1.8rem 0;
}

.details-scrim {
    position: absolute;
    inset: 0;
    background:
        linear-gradient(90deg, rgba(8, 10, 15, 0.96) 0%, rgba(8, 10, 15, 0.86) 52%, rgba(8, 10, 15, 0.55) 100%),
        linear-gradient(0deg, rgba(8, 10, 15, 0.98) 0%, rgba(8, 10, 15, 0.35) 55%, rgba(8, 10, 15, 0.25) 100%);
    z-index: 1;
}

.details-inner {
    position: relative;
    z-index: 2;
    display: flex;
    gap: 2.2rem;
    padding: 2.3rem;
    align-items: center;
}

.details-poster {
    width: 240px;
    flex-shrink: 0;
    border-radius: 16px;
    overflow: hidden;
    aspect-ratio: 2 / 3;
    border: 1px solid rgba(255, 255, 255, 0.14);
    box-shadow: 0 20px 44px rgba(0, 0, 0, 0.72);
    background: var(--bg-elevated);
}

.details-poster img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
}

.details-copy {
    flex: 1;
    min-width: 0;
}

.details-title {
    font-size: clamp(1.75rem, 3.1vw, 2.7rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    color: #ffffff;
    line-height: 1.1;
    margin: 0 0 0.85rem 0;
}

.genre-chip {
    display: inline-block;
    padding: 4px 11px;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 600;
    background: rgba(229, 9, 20, 0.16);
    border: 1px solid rgba(255, 77, 77, 0.36);
    color: #fca5a5;
}

.details-overview-label {
    font-size: 0.74rem;
    font-weight: 800;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin: 1.25rem 0 0.4rem 0;
}

.details-overview {
    font-size: 0.98rem;
    line-height: 1.65;
    color: #e2e8f0;
    max-width: 72ch;
    margin: 0;
}

.empty-state {
    padding: 1.5rem 1.8rem;
    border-radius: 16px;
    border: 1px dashed rgba(255, 255, 255, 0.14);
    background: rgba(17, 21, 32, 0.55);
    color: var(--text-secondary);
    font-size: 0.9rem;
    margin-bottom: 1.4rem;
}

.sidebar-note {
    padding: 0.9rem 1rem;
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid var(--border-subtle);
    font-size: 0.8rem;
    color: var(--text-secondary);
    line-height: 1.5;
    margin-top: 0.6rem;
}

@media (max-width: 960px) {
    .poster-grid {
        grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
    }
    .details-inner {
        flex-direction: column;
        align-items: flex-start;
        padding: 1.6rem;
    }
    .details-poster {
        width: 175px;
    }
}

@media (max-width: 580px) {
    .poster-grid {
        grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
        gap: 0.75rem;
    }
    .hero-content {
        padding: 1.5rem 1.35rem;
    }
}
</style>
"""
    )


inject_styles()


# =============================
# STATE & ROUTING
# =============================
if "view" not in st.session_state:
    st.session_state.view = "home"
if "selected_tmdb_id" not in st.session_state:
    st.session_state.selected_tmdb_id = None
if "home_category" not in st.session_state:
    st.session_state.home_category = "trending"
if "search_query" not in st.session_state:
    st.session_state.search_query = ""

qp_view = st.query_params.get("view")
qp_id = st.query_params.get("id")
if qp_view in ("home", "details"):
    st.session_state.view = qp_view
if qp_id:
    try:
        st.session_state.selected_tmdb_id = int(qp_id)
        st.session_state.view = "details"
    except ValueError:
        pass


def reset_to_home() -> None:
    """Callback-safe navigation back to home."""
    st.session_state.view = "home"
    st.session_state.search_query = ""
    st.query_params["view"] = "home"
    if "id" in st.query_params:
        del st.query_params["id"]


def select_category(cat: str) -> None:
    """Callback-safe category switch."""
    st.session_state.home_category = cat
    st.session_state.view = "home"
    st.session_state.search_query = ""
    st.query_params["view"] = "home"
    if "id" in st.query_params:
        del st.query_params["id"]


def clear_search() -> None:
    st.session_state.search_query = ""


def goto_details(tmdb_id: int) -> None:
    st.session_state.view = "details"
    st.session_state.selected_tmdb_id = int(tmdb_id)
    st.query_params["view"] = "details"
    st.query_params["id"] = str(int(tmdb_id))
    st.rerun()


# =============================
# API HELPERS (cached & retried)
# =============================
@st.cache_resource
def get_http_session() -> requests.Session:
    return requests.Session()


@st.cache_data(ttl=300, show_spinner=False)
def _api_get_cached(path: str, params_items: tuple):
    params = dict(params_items) if params_items else None
    session = get_http_session()
    last_err = None

    for attempt in range(2):
        try:
            r = session.get(f"{API_BASE}{path}", params=params, timeout=35)
            if r.status_code < 400:
                return r.json()
            last_err = f"HTTP {r.status_code}: {r.text[:300]}"
            if r.status_code not in (502, 503, 504):
                break
        except requests.RequestException as e:
            last_err = f"Request failed: {e}"

        if attempt == 0:
            time.sleep(0.5)

    # Raising prevents Streamlit from caching failed responses
    raise RuntimeError(last_err or "Request failed")


def api_get_json(path: str, params: dict | None = None):
    params_items = tuple(sorted(params.items())) if params else ()
    try:
        return _api_get_cached(path, params_items), None
    except Exception as e:
        return None, str(e)


# =============================
# UI COMPONENTS
# =============================
def render_brand_header() -> None:
    render_html(
        """
<div class="brand-bar">
<a href="?view=home" target="_self" class="brand-left">
<div class="brand-mark">🎬</div>
<div>
<div class="brand-title">Movie<span>Recommender</span></div>
<div class="brand-sub">Hybrid TF-IDF story similarity + TMDB discovery</div>
</div>
</a>
<div class="brand-pill">
<span class="brand-dot"></span>
Live Catalog
</div>
</div>
"""
    )


def render_section_header(title: str, meta: str = "") -> None:
    safe_title = html.escape(title)
    meta_html = (
        f'<span class="section-meta">{html.escape(meta)}</span>' if meta else ""
    )
    render_html(
        f"""
<div class="section-header">
<div class="section-title"><span class="section-accent-bar"></span>{safe_title}</div>
{meta_html}
</div>
"""
    )


def render_poster_grid(cards: list[dict], cols: int = 6) -> None:
    if not cards:
        render_html('<div class="empty-state">No movies to display here yet.</div>')
        return

    card_chunks = []
    for m in cards:
        tmdb_id = m.get("tmdb_id")
        if not tmdb_id:
            continue

        title_raw = m.get("title") or "Untitled"
        title = html.escape(title_raw)
        poster = safe_url(m.get("poster_url"))
        year = format_year(m.get("release_date"))
        rating = format_rating(m.get("vote_average"))
        match_pct = m.get("match_pct")

        if poster:
            media_html = f'<img src="{poster}" alt="{title}" loading="lazy" />'
        else:
            media_html = (
                f'<div class="poster-fallback">'
                f'<div class="fallback-icon">🎞️</div>'
                f"<div>{title}</div></div>"
            )

        rating_html = f'<div class="badge-rating">★ {rating}</div>' if rating else ""
        match_html = (
            f'<div class="badge-match">{int(match_pct)}% Match</div>'
            if match_pct
            else ""
        )
        year_html = (
            f'<div class="card-year">{html.escape(year)}</div>'
            if year
            else '<div class="card-year">&nbsp;</div>'
        )

        card_chunks.append(
            f'<a href="?view=details&id={int(tmdb_id)}" target="_self" class="movie-card">'
            f'<div class="poster-wrap">'
            f"{media_html}"
            f"{match_html}"
            f"{rating_html}"
            f'<div class="poster-overlay"><span class="overlay-pill">View Details →</span></div>'
            f"</div>"
            f'<div class="card-body">'
            f'<div class="card-title">{title}</div>'
            f"{year_html}"
            f"</div>"
            f"</a>"
        )

    grid_html = (
        f'<div class="poster-grid" style="grid-template-columns: repeat({int(cols)}, minmax(0, 1fr));">'
        + "".join(card_chunks)
        + "</div>"
    )
    render_html(grid_html)


def render_spotlight_hero(card: dict, category_label: str) -> None:
    tmdb_id = int(card["tmdb_id"])
    title_raw = card.get("title") or "Featured Movie"
    rating = format_rating(card.get("vote_average"))
    year = format_year(card.get("release_date"))
    backdrop = ""
    poster = safe_url(card.get("poster_url"))
    overview = ""
    genres: list[str] = []

    # Enrich the #1 featured movie with backdrop, genres, and overview (cached)
    details, err = api_get_json(f"/movie/id/{tmdb_id}")
    if not err and details:
        backdrop = safe_url(details.get("backdrop_url"))
        if not poster:
            poster = safe_url(details.get("poster_url"))
        overview = details.get("overview") or ""
        genres = [g.get("name", "") for g in (details.get("genres") or []) if g.get("name")][:3]
        if details.get("release_date"):
            year = format_year(details.get("release_date"))

    if backdrop:
        bg_html = f'<div class="hero-bg" style="background-image: url(\'{backdrop}\');"></div>'
    elif poster:
        bg_html = f'<div class="hero-bg hero-bg-blur" style="background-image: url(\'{poster}\');"></div>'
    else:
        bg_html = '<div class="hero-bg"></div>'

    chips = []
    if rating:
        chips.append(f'<span class="meta-chip meta-chip-gold">★ {rating}</span>')
    if year:
        chips.append(f'<span class="meta-chip">{html.escape(year)}</span>')
    for g in genres:
        chips.append(f'<span class="meta-chip">{html.escape(g)}</span>')

    render_html(
        f"""
<div class="spotlight-hero">
{bg_html}
<div class="hero-scrim"></div>
<div class="hero-content">
<div class="spotlight-badge">● {html.escape(category_label)} #1</div>
<h1 class="hero-title">{html.escape(title_raw)}</h1>
<div class="hero-meta-row">{"".join(chips)}</div>
<p class="hero-overview">{html.escape(truncate_text(overview, 210))}</p>
<a href="?view=details&id={tmdb_id}" target="_self" class="hero-cta">Explore Movie →</a>
</div>
</div>
"""
    )


def to_cards_from_tfidf_items(tfidf_items: list | None) -> list[dict]:
    cards = []
    for x in tfidf_items or []:
        tmdb = x.get("tmdb") or {}
        if not tmdb.get("tmdb_id"):
            continue
        score = x.get("score")
        match_pct = None
        try:
            if score is not None and float(score) > 0:
                match_pct = min(99, max(1, round(float(score) * 100)))
        except (TypeError, ValueError):
            match_pct = None

        cards.append(
            {
                "tmdb_id": tmdb["tmdb_id"],
                "title": tmdb.get("title") or x.get("title") or "Untitled",
                "poster_url": tmdb.get("poster_url"),
                "release_date": tmdb.get("release_date"),
                "vote_average": tmdb.get("vote_average"),
                "match_pct": match_pct,
            }
        )
    return cards


def parse_tmdb_search_to_cards(data, keyword: str, limit: int = 24):
    keyword_l = keyword.strip().lower()
    raw_items = []

    if isinstance(data, dict) and "results" in data:
        for m in data.get("results") or []:
            title = (m.get("title") or "").strip()
            tmdb_id = m.get("id")
            if not title or not tmdb_id:
                continue
            poster_path = m.get("poster_path")
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": f"{TMDB_IMG}{poster_path}" if poster_path else None,
                    "release_date": m.get("release_date", ""),
                    "vote_average": m.get("vote_average"),
                }
            )
    elif isinstance(data, list):
        for m in data:
            tmdb_id = m.get("tmdb_id") or m.get("id")
            title = (m.get("title") or "").strip()
            if not title or not tmdb_id:
                continue
            raw_items.append(
                {
                    "tmdb_id": int(tmdb_id),
                    "title": title,
                    "poster_url": m.get("poster_url"),
                    "release_date": m.get("release_date", ""),
                    "vote_average": m.get("vote_average"),
                }
            )
    else:
        return [], []

    matched = [x for x in raw_items if keyword_l in x["title"].lower()]
    final_list = matched if matched else raw_items

    suggestions = []
    for x in final_list[:10]:
        year = format_year(x.get("release_date"))
        label = f"{x['title']} ({year})" if year else x["title"]
        suggestions.append((label, x["tmdb_id"]))

    return suggestions, final_list[:limit]


# =============================
# SIDEBAR
# =============================
with st.sidebar:
    st.markdown("## 🎬 Controls")
    st.button(
        "🏠 Back to Home",
        use_container_width=True,
        type="primary" if st.session_state.view == "home" else "secondary",
        on_click=reset_to_home,
    )
    st.markdown("---")
    grid_cols = st.slider("Posters per row (Desktop)", 4, 8, 6)
    if st.button("🔄 Refresh Cached Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    render_html(
        """
<div class="sidebar-note">
<strong>How recommendations work</strong><br/>
Movies combine local <strong>TF-IDF content similarity</strong> with live <strong>TMDB genre discovery</strong>. Click any poster card to explore.
</div>
"""
    )


# =============================
# HEADER
# =============================
render_brand_header()


# ==========================================================
# VIEW: HOME
# ==========================================================
if st.session_state.view == "home":
    # Search Bar Row
    if st.session_state.search_query.strip():
        s_col, c_col = st.columns([6.5, 1.1], vertical_alignment="bottom")
        with s_col:
            typed = st.text_input(
                "Search movies",
                key="search_query",
                placeholder="Search any movie title (e.g., Interstellar, Dune, Inception)...",
                label_visibility="collapsed",
            )
        with c_col:
            st.button("✕ Clear", use_container_width=True, on_click=clear_search)
    else:
        typed = st.text_input(
            "Search movies",
            key="search_query",
            placeholder="🔍 Search any movie title (e.g., Interstellar, Dune, Inception)...",
            label_visibility="collapsed",
        )

    # Search Mode
    if typed.strip():
        query = typed.strip()
        if len(query) < 2:
            st.caption("Type at least 2 characters to search TMDB.")
            st.stop()

        with st.spinner("Searching catalog..."):
            data, err = api_get_json("/tmdb/search", params={"query": query})

        if err or data is None:
            st.error(f"Search failed: {err}")
            st.stop()

        suggestions, cards = parse_tmdb_search_to_cards(data, query, limit=24)

        if suggestions:
            labels = ["— Quick jump to a movie —"] + [s[0] for s in suggestions]
            selected = st.selectbox(
                "Quick Jump",
                labels,
                index=0,
                label_visibility="collapsed",
            )
            if selected != "— Quick jump to a movie —":
                label_to_id = {s[0]: s[1] for s in suggestions}
                goto_details(label_to_id[selected])

        render_section_header(f'Results for "{query}"', f"{len(cards)} matches")
        render_poster_grid(cards, cols=grid_cols)
        st.stop()

    # Category Pill Bar
    pill_cols = st.columns(len(CATEGORIES))
    for col, (cat_key, cat_label) in zip(pill_cols, CATEGORIES):
        is_active = st.session_state.home_category == cat_key
        with col:
            st.button(
                cat_label,
                key=f"cat_btn_{cat_key}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
                on_click=select_category,
                args=(cat_key,),
            )

    active_cat = st.session_state.home_category
    active_label = dict(CATEGORIES).get(active_cat, active_cat.replace("_", " ").title())

    with st.spinner(f"Loading {active_label.lower()} movies..."):
        home_cards, err = api_get_json(
            "/home", params={"category": active_cat, "limit": 25}
        )

    if err or not home_cards:
        st.error(f"Home feed failed: {err or 'Unknown error'}")
        st.stop()

    # Spotlight #1 Movie + Remaining 24 in Grid (clean 4×6 / 6×4 / 3×8)
    render_spotlight_hero(home_cards[0], active_label)

    grid_cards = home_cards[1:] if len(home_cards) > 1 else home_cards
    render_section_header(f"{active_label} Movies", f"{len(grid_cards)} titles")
    render_poster_grid(grid_cards, cols=grid_cols)


# ==========================================================
# VIEW: DETAILS
# ==========================================================
elif st.session_state.view == "details":
    tmdb_id = st.session_state.selected_tmdb_id
    if not tmdb_id:
        st.warning("No movie selected.")
        st.button("← Back to Home", on_click=reset_to_home)
        st.stop()

    top_l, _ = st.columns([1.4, 5.6])
    with top_l:
        st.button("← Back to Home", use_container_width=True, on_click=reset_to_home)

    with st.spinner("Loading movie details..."):
        data, err = api_get_json(f"/movie/id/{tmdb_id}")

    if err or not data:
        st.error(f"Could not load details: {err or 'Unknown error'}")
        st.stop()

    title_raw = (data.get("title") or "Untitled").strip()
    release_raw = data.get("release_date") or ""
    year = format_year(release_raw)
    genres = [g.get("name", "") for g in (data.get("genres") or []) if g.get("name")]
    overview = data.get("overview") or "No overview available for this movie."
    poster = safe_url(data.get("poster_url"))
    backdrop = safe_url(data.get("backdrop_url"))

    if backdrop:
        bg_html = f'<div class="hero-bg" style="background-image: url(\'{backdrop}\');"></div>'
    elif poster:
        bg_html = f'<div class="hero-bg hero-bg-blur" style="background-image: url(\'{poster}\');"></div>'
    else:
        bg_html = '<div class="hero-bg"></div>'

    if poster:
        poster_html = f'<img src="{poster}" alt="{html.escape(title_raw)}" />'
    else:
        poster_html = (
            f'<div class="poster-fallback">'
            f'<div class="fallback-icon">🎞️</div>'
            f"<div>{html.escape(title_raw)}</div></div>"
        )

    meta_chips = []
    if year:
        meta_chips.append(f'<span class="meta-chip">{html.escape(year)}</span>')
    if release_raw and release_raw != year:
        meta_chips.append(
            f'<span class="meta-chip">Released {html.escape(release_raw)}</span>'
        )
    for g in genres:
        meta_chips.append(f'<span class="genre-chip">{html.escape(g)}</span>')

    render_html(
        f"""
<div class="details-hero">
{bg_html}
<div class="details-scrim"></div>
<div class="details-inner">
<div class="details-poster">{poster_html}</div>
<div class="details-copy">
<h1 class="details-title">{html.escape(title_raw)}</h1>
<div class="hero-meta-row">{"".join(meta_chips)}</div>
<div class="details-overview-label">Synopsis</div>
<p class="details-overview">{html.escape(overview)}</p>
</div>
</div>
</div>
"""
    )

    # Recommendations
    with st.spinner("Finding similar movies..."):
        bundle, err2 = api_get_json(
            "/movie/search",
            params={
                "query": title_raw,
                "tmdb_id": tmdb_id,
                "tfidf_top_n": 12,
                "genre_limit": 12,
            },
        )

    if not err2 and bundle:
        tfidf_cards = to_cards_from_tfidf_items(bundle.get("tfidf_recommendations"))
        genre_cards = bundle.get("genre_recommendations") or []

        render_section_header(
            "Similar Movies",
            f"TF-IDF content match • {len(tfidf_cards)} titles" if tfidf_cards else "Not in local TF-IDF dataset",
        )
        if tfidf_cards:
            render_poster_grid(tfidf_cards, cols=grid_cols)
        else:
            render_html(
                '<div class="empty-state">This title isn’t indexed in your local TF-IDF dataset yet (common for newer releases). Check out the genre picks below!</div>'
            )

        lead_genre = genres[0] if genres else "Similar Genre"
        render_section_header(
            f"More Like This in {lead_genre}",
            f"{len(genre_cards)} popular picks",
        )
        render_poster_grid(genre_cards, cols=grid_cols)
    else:
        render_section_header("More Like This", "Genre discovery")
        genre_only, err3 = api_get_json(
            "/recommend/genre", params={"tmdb_id": tmdb_id, "limit": 18}
        )
        if not err3 and genre_only:
            render_poster_grid(genre_only, cols=grid_cols)
        else:
            render_html(
                '<div class="empty-state">Recommendations are temporarily unavailable. Try refreshing in a moment.</div>'
            )