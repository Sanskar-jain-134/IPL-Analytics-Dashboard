import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sys, os

sys.path.insert(0, os.path.dirname(__file__))

from utils.data_loader import SEASON_CHAMPIONS, load_data
from pages import team_analysis, batsman_analysis, bowler_analysis, other_analysis, career_analysis, ai_assistant

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="IPL Statistics Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&family=Space+Grotesk:wght@300;400;500;600&display=swap');

  :root {
    --bg-primary:   #0a0e1a;
    --bg-secondary: #111827;
    --bg-card:      #1a2235;
    --accent-gold:  #f59e0b;
    --accent-blue:  #3b82f6;
    --accent-red:   #ef4444;
    --accent-green: #22c55e;
    --text-primary: #f1f5f9;
    --text-muted:   #94a3b8;
    --border:       rgba(255,255,255,0.08);
  }

  html, body, .stApp {
    background-color: var(--bg-primary) !important;
    color: var(--text-primary) !important;
    font-family: 'Space Grotesk', sans-serif;
  }

  /* Sidebar */
  [data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0d1321 0%, #1a2235 100%) !important;
    border-right: 1px solid var(--border);
  }
  /* Streamlit auto-discovers files in pages/; use the dashboard navigation below. */
  [data-testid="stSidebarNav"] { display: none !important; }
  [data-testid="stSidebar"] * { color: var(--text-primary) !important; }

  /* Header */
  .dashboard-header {
    text-align: center;
    padding: 1.5rem 0 1rem;
    margin-bottom: 0.5rem;
  }
  .dashboard-title {
    font-family: 'Rajdhani', sans-serif;
    font-size: 3rem;
    font-weight: 700;
    background: linear-gradient(135deg, #f59e0b 0%, #ef4444 50%, #3b82f6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: 2px;
    margin: 0;
    line-height: 1;
  }
  .dashboard-subtitle {
    color: var(--text-muted);
    font-size: 1rem;
    margin-top: 0.25rem;
    letter-spacing: 4px;
    text-transform: uppercase;
    font-weight: 300;
  }
  .ipl-badge {
    display: inline-block;
    background: linear-gradient(135deg, #f59e0b, #ef4444);
    color: #0a0e1a;
    font-family: 'Rajdhani', sans-serif;
    font-weight: 700;
    padding: 0.15rem 0.75rem;
    border-radius: 999px;
    font-size: 0.8rem;
    letter-spacing: 2px;
    margin-bottom: 0.5rem;
  }

  /* Section title */
  .section-title {
    font-family: 'Rajdhani', sans-serif;
    font-size: 1.75rem;
    font-weight: 700;
    color: var(--text-primary);
    border-left: 4px solid var(--accent-gold);
    padding-left: 0.75rem;
    margin-bottom: 1rem;
  }

  /* KPI Cards */
  .kpi-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.1rem 1.2rem;
    margin-bottom: 1rem;
    border-top: 3px solid var(--accent-gold);
    transition: transform 0.2s;
  }
  .kpi-card:hover { transform: translateY(-2px); }
  .kpi-label {
    font-size: 0.72rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 2px;
    font-weight: 600;
    margin-bottom: 0.35rem;
  }
  .kpi-value {
    font-family: 'Rajdhani', sans-serif;
    font-size: 1.45rem;
    font-weight: 700;
    color: var(--accent-gold);
    line-height: 1.1;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .kpi-sub {
    font-size: 0.75rem;
    color: var(--text-muted);
    margin-top: 0.2rem;
  }

  /* Nav buttons */
  .stButton > button {
    background: transparent !important;
    color: var(--text-muted) !important;
    border: 1px solid var(--border) !important;
    border-radius: 8px !important;
    width: 100% !important;
    text-align: left !important;
    padding: 0.6rem 1rem !important;
    font-size: 0.9rem !important;
    transition: all 0.2s !important;
    font-family: 'Space Grotesk', sans-serif !important;
  }
  .stButton > button:hover {
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
    border-color: var(--accent-gold) !important;
  }

  /* Inputs */
  .stSelectbox > div > div,
  .stMultiselect > div > div {
    background: var(--bg-card) !important;
    border-color: var(--border) !important;
    color: var(--text-primary) !important;
    border-radius: 8px !important;
  }
  .stSlider > div > div > div { background: var(--accent-blue) !important; }

  /* Divider */
  hr { border-color: var(--border) !important; margin: 0.5rem 0 1rem !important; }

  /* Dataframe */
  [data-testid="stDataFrame"] { border-radius: 8px; overflow: hidden; }

  /* Plotly tooltip / modebar */
  .js-plotly-plot .modebar { background: transparent !important; }

  /* Hide streamlit branding */
  #MainMenu, footer, header { visibility: hidden; }
  .block-container { padding-top: 1rem !important; }

  /* Sidebar nav section */
  .nav-section-title {
    font-size: 0.65rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 3px;
    margin: 1rem 0 0.4rem;
    font-weight: 600;
  }
  .stat-pill {
    display: inline-block;
    background: rgba(251,146,60,0.15);
    border: 1px solid rgba(251,146,60,0.3);
    color: var(--accent-gold);
    font-size: 0.7rem;
    font-weight: 600;
    padding: 0.1rem 0.5rem;
    border-radius: 999px;
    margin: 0.15rem;
  }
</style>
""", unsafe_allow_html=True)

# ── Load Data ─────────────────────────────────────────────────────────────────
with st.spinner("Loading IPL data..."):
    matches, deliveries = load_data()

dataset_first_season = int(matches["season"].min())
dataset_latest_season = int(matches["season"].max())

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 0.5rem 0 1rem;">
        <div style="font-family:'Rajdhani',sans-serif; font-size:1.6rem; font-weight:700;
                    background:linear-gradient(135deg,#f59e0b,#ef4444);
                    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
                    background-clip:text; letter-spacing:2px;">
            🏏 IPL Statistics
        </div>
        <div style="color:#64748b; font-size:0.7rem; letter-spacing:3px; margin-top:0.2rem;">
            DASHBOARD v1.0
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="nav-section-title">📊 Navigation</div>', unsafe_allow_html=True)

    pages = {
        "🏠  Overview":         "overview",
        "🏏  Team Analysis":    "team",
        "🧑  Batsman Analysis": "batsman",
        "🎳  Bowler Analysis":  "bowler",
        "📈  Career Analysis":  "career",
        "📊  Other Analysis":   "other",
        "🤖  IPL AI Assistant": "ai",
    }
    if "page" not in st.session_state:
        st.session_state["page"] = "overview"
    elif st.session_state["page"] in {"toss", "stadium", "season"}:
        st.session_state["page"] = "other"

    def set_active_page(page_key):
        st.session_state["page"] = page_key

    for label, key in pages.items():
        st.button(label, key=f"nav_{key}", on_click=set_active_page, args=(key,))

    st.markdown("---")
    season_range = st.slider(
        "Season range",
        min_value=dataset_first_season,
        max_value=dataset_latest_season,
        value=(dataset_first_season, dataset_latest_season),
        step=1,
        key="analysis_season_range",
    )
    matches = matches[matches["season"].between(*season_range)].copy()
    deliveries = deliveries[deliveries["match_id"].isin(matches["id"])].copy()
    first_season = int(matches["season"].min())
    latest_season = int(matches["season"].max())
    st.markdown('<div class="nav-section-title">📈 Quick Stats</div>', unsafe_allow_html=True)
    total_matches   = len(matches)
    total_seasons   = matches["season"].nunique()
    total_teams     = len(set(matches["team1"].unique()) | set(matches["team2"].unique()))
    total_deliveries= len(deliveries)

    st.markdown(f"""
    <span class="stat-pill">🏏 {total_matches} Matches</span>
    <span class="stat-pill">📅 {total_seasons} Seasons</span>
    <span class="stat-pill">🤝 {total_teams} Teams</span>
    <span class="stat-pill">⚡ {total_deliveries:,} Deliveries</span>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.caption(f"Analysis range: {first_season}–{latest_season} · {total_matches:,} matches")
    st.caption("Source: [Cricsheet IPL data](https://cricsheet.org/downloads/) · ODC-BY 1.0")

# ── Main Content ──────────────────────────────────────────────────────────────
page = st.session_state.get("page", "overview")

if page == "overview":
    # ── Dashboard Header ──────────────────────────────────────────────────────
    st.markdown(f"""
    <div class="dashboard-header">
        <div class="ipl-badge">INDIAN PREMIER LEAGUE</div>
        <h1 class="dashboard-title">IPL STATISTICS DASHBOARD</h1>
        <p class="dashboard-subtitle">{first_season} – {latest_season} · Data-Driven Cricket Intelligence</p>
    </div>
    """, unsafe_allow_html=True)

    # Overview KPIs
    c1, c2, c3, c4, c5 = st.columns(5)
    total_runs = int(deliveries["total_runs"].sum())
    total_wkts = int(deliveries["wicket_count"].sum())
    selected_seasons = set(matches["season"])
    title_counts = pd.Series({
        season: champion
        for season, champion in SEASON_CHAMPIONS.items()
        if season in selected_seasons
    }).value_counts()
    most_titles = title_counts.index[0]
    kpis = [
        ("🏏 Total Matches",   f"{total_matches:,}",  f"{first_season}–{latest_season}"),
        ("🏟️  Total Seasons",  f"{total_seasons}",    "editions"),
        ("⚡ Total Runs",      f"{total_runs:,}",      "all innings"),
        ("🎳 Total Wickets",   f"{total_wkts:,}",      "all innings"),
        ("🏆 Most Titles",     most_titles[:12],        f"{int(title_counts.iloc[0])} IPL titles"),
    ]
    for col, (label, val, sub) in zip([c1, c2, c3, c4, c5], kpis):
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### 🏆 Wins in Selected Seasons")
        wins = matches.groupby("winner").size().reset_index(name="Wins").sort_values("Wins", ascending=True).tail(10)
        fig = px.bar(wins, x="Wins", y="winner", orientation="h",
                     color="Wins", color_continuous_scale="RdYlGn",
                     text="Wins", template="plotly_dark")
        fig.update_traces(textposition="outside")
        fig.update_layout(height=400, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font_color="#e0e0e0", coloraxis_showscale=False, yaxis_title="",
                          margin=dict(l=10, r=30, t=10, b=10))
        st.plotly_chart(fig, width="stretch", alt="IPL teams ranked by match wins.")

    with col_b:
        st.markdown("#### 📅 Matches Per Season")
        mps = matches.groupby("season").size().reset_index(name="Matches")
        fig2 = px.area(mps, x="season", y="Matches", template="plotly_dark",
                       color_discrete_sequence=["#3b82f6"])
        fig2.update_traces(fill="tozeroy", fillcolor="rgba(59,130,246,0.2)")
        fig2.update_layout(height=400, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig2, width="stretch", alt="Number of recorded IPL matches in each season.")

    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown("#### 🏏 Top 10 Run Scorers in Selected Seasons")
        bat_top = deliveries.groupby("batsman")["batsman_runs"].sum().reset_index(name="Runs").sort_values("Runs", ascending=False).head(10)
        fig3 = px.bar(bat_top, x="batsman", y="Runs", color="Runs",
                      color_continuous_scale="Oranges", template="plotly_dark", text_auto=True)
        fig3.update_layout(height=380, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", coloraxis_showscale=False,
                           xaxis_tickangle=-30, margin=dict(l=10, r=10, t=10, b=80))
        st.plotly_chart(fig3, width="stretch", alt="Leading IPL batters ranked by runs scored.")

    with col_d:
        st.markdown("#### 🎳 Top 10 Wicket Takers in Selected Seasons")
        bowl_top = deliveries.groupby("bowler")["credited_wickets"].sum().reset_index(name="Wickets") \
            .sort_values("Wickets", ascending=False).head(10)
        fig4 = px.bar(bowl_top, x="bowler", y="Wickets", color="Wickets",
                      color_continuous_scale="Blues", template="plotly_dark", text_auto=True)
        fig4.update_layout(height=380, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", coloraxis_showscale=False,
                           xaxis_tickangle=-30, margin=dict(l=10, r=10, t=10, b=80))
        st.plotly_chart(fig4, width="stretch", alt="Bowlers ranked by wickets credited to them.")

    st.markdown("#### 🔥 Run Rate by Season — Powerplay vs Death Overs (Selected Seasons)")
    regular_deliveries = deliveries[deliveries["is_super_over"].eq(0)].copy()
    regular_deliveries["season"] = regular_deliveries["match_id"].map(
        matches.set_index("id")["season"]
    )
    regular_deliveries["legal_balls"] = (
        regular_deliveries["wide_runs"].eq(0) & regular_deliveries["noball_runs"].eq(0)
    ).astype(int)

    def phase_run_rate(frame, name):
        summary = frame.groupby("season").agg(
            Runs=("total_runs", "sum"),
            Balls=("legal_balls", "sum"),
        )
        summary[name] = (summary["Runs"] * 6 / summary["Balls"]).where(summary["Balls"] > 0)
        return summary[[name]].reset_index().rename(columns={"season": "Season"})

    pp = phase_run_rate(regular_deliveries[regular_deliveries["over"] <= 6], "Powerplay")
    death = phase_run_rate(regular_deliveries[regular_deliveries["over"] >= 17], "Death Overs")
    rr = pp.merge(death, on="Season")
    fig5 = go.Figure()
    fig5.add_trace(go.Scatter(x=rr["Season"], y=rr["Powerplay"].round(2), name="Powerplay RR",
                              mode="lines+markers", line=dict(color="#3b82f6", width=2)))
    fig5.add_trace(go.Scatter(x=rr["Season"], y=rr["Death Overs"].round(2), name="Death Overs RR",
                              mode="lines+markers", line=dict(color="#ef4444", width=2)))
    fig5.update_layout(height=340, template="plotly_dark",
                       plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e0e0", legend=dict(orientation="h", y=1.1),
                       yaxis_title="Run Rate", xaxis_title="Season",
                       margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig5, width="stretch", alt="Powerplay and death-over run rates across IPL seasons.")

elif page == "team":
    team_analysis.render(matches, deliveries)

elif page == "batsman":
    batsman_analysis.render(matches, deliveries)

elif page == "career":
    career_analysis.render(matches, deliveries)

elif page == "other":
    other_analysis.render(matches, deliveries)

elif page == "bowler":
    bowler_analysis.render(matches, deliveries)

elif page == "ai":
    ai_assistant.render(matches, deliveries)
