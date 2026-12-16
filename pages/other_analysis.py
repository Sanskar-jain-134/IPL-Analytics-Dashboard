import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np


# ══════════════════════════════════════════════════════════════════════════════
# TOSS ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
def render_toss(matches, deliveries):
    st.markdown('<h2 class="section-title">🪙 Toss Analysis</h2>', unsafe_allow_html=True)

    min_season = int(matches["season"].min())
    max_season = int(matches["season"].max())
    season_range = st.slider("Season Range", min_season, max_season, (min_season, max_season), key="toss_season")
    df = matches[(matches["season"] >= season_range[0]) & (matches["season"] <= season_range[1])].copy()
    df["toss_match_winner"] = df["toss_winner"] == df["winner"]

    won_toss_won_match = df["toss_match_winner"].sum()
    total = len(df)

    c1, c2, c3, c4 = st.columns(4)
    kpis = [
        ("🪙 Toss → Win", f"{won_toss_won_match}", f"{won_toss_won_match/total*100:.1f}% of matches"),
        ("🏏 Bat First Wins", str(int((df["win_by_runs"] > 0).sum())), "defended target"),
        ("🏃 Chase Wins", str(int((df["win_by_wickets"] > 0).sum())), "successful chase"),
        ("📊 Matches", str(total), f"{season_range[0]}–{season_range[1]}"),
    ]
    for col, (label, val, sub) in zip([c1, c2, c3, c4], kpis):
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### 🪙 Toss Decision Distribution")
        td = df["toss_decision"].value_counts().reset_index()
        fig = px.pie(td, names="toss_decision", values="count",
                     color_discrete_sequence=["#3b82f6", "#f59e0b"],
                     template="plotly_dark", hole=0.45)
        fig.update_layout(height=360, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font_color="#e0e0e0", margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch", alt="Share of matches in the selected seasons by toss decision.")

    with col_b:
        st.markdown("#### 🏆 Toss Winner vs Match Winner")
        labels = ["Won Toss & Match", "Won Toss, Lost Match"]
        vals   = [won_toss_won_match, total - won_toss_won_match]
        fig2 = go.Figure(go.Pie(labels=labels, values=vals, hole=0.45,
                                marker_colors=["#22c55e", "#ef4444"]))
        fig2.update_layout(height=360, template="plotly_dark",
                           plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig2, width="stretch", alt="Matches won and lost by teams after winning the toss.")

    st.markdown("#### 📅 Season-wise Toss Impact")
    season_toss = df.groupby("season").apply(
        lambda x: (x["toss_winner"] == x["winner"]).mean() * 100
    ).reset_index(name="Toss Win %")
    fig3 = px.bar(season_toss, x="season", y="Toss Win %",
                  color="Toss Win %", color_continuous_scale="RdYlGn",
                  template="plotly_dark", text_auto=".1f")
    fig3.add_hline(y=50, line_dash="dash", line_color="white", annotation_text="50% baseline")
    fig3.update_layout(height=360, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e0e0", coloraxis_showscale=False,
                       margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig3, width="stretch", alt="Percentage of matches won by the toss winner in each season.")

    st.markdown("#### 🏟️ Toss Win Rate by Team")
    teams = sorted(set(df["team1"].unique()) | set(df["team2"].unique()))
    toss_team = []
    for t in teams:
        tm = df[(df["team1"] == t) | (df["team2"] == t)]
        tw = tm[tm["toss_winner"] == t]
        tw_win = tw[tw["winner"] == t]
        toss_team.append({
            "Team": t,
            "Toss Wins": len(tw),
            "Match Wins After Toss": len(tw_win),
            "Toss → Win %": round(len(tw_win) / len(tw) * 100, 1) if len(tw) else 0
        })
    toss_df = pd.DataFrame(toss_team).sort_values("Toss → Win %", ascending=False)
    fig4 = px.bar(toss_df, x="Team", y="Toss → Win %", color="Toss → Win %",
                  color_continuous_scale="Blues", template="plotly_dark", text_auto=".1f")
    fig4.add_hline(y=50, line_dash="dash", line_color="white")
    fig4.update_layout(height=380, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e0e0", coloraxis_showscale=False,
                       margin=dict(l=10, r=10, t=10, b=80),
                       xaxis_tickangle=-30)
    st.plotly_chart(fig4, width="stretch", alt="Match win percentage after winning the toss for each team.")


# ══════════════════════════════════════════════════════════════════════════════
# STADIUM ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
def render_stadium(matches, deliveries):
    st.markdown('<h2 class="section-title">🏟️ Stadium Analysis</h2>', unsafe_allow_html=True)

    from utils.data_loader import get_venue_stats
    venue_stats = get_venue_stats(matches, deliveries)

    c1, c2, c3, c4 = st.columns(4)
    top_v = venue_stats.iloc[0]
    kpis = [
        ("🏟️ Most Matches", top_v["venue"][:25], f"{int(top_v['Matches'])} matches"),
        ("🏏 Highest Score", str(int(venue_stats["Highest Score"].max())),
         venue_stats.loc[venue_stats["Highest Score"].idxmax(), "venue"][:20]),
        ("📊 Highest Avg", f"{venue_stats['Avg Score'].max()}",
         venue_stats.loc[venue_stats["Avg Score"].idxmax(), "venue"][:20]),
        ("🌍 Total Venues", str(len(venue_stats)), "across India"),
    ]
    for col, (label, val, sub) in zip([c1, c2, c3, c4], kpis):
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### 🏟️ Matches per Venue")
        fig = px.bar(venue_stats.sort_values("Matches"), x="Matches", y="venue",
                     orientation="h", color="Avg Score", color_continuous_scale="Sunset",
                     text="Matches", template="plotly_dark")
        fig.update_traces(textposition="outside")
        fig.update_layout(height=480, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font_color="#e0e0e0", coloraxis_showscale=False,
                          margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch", alt="IPL match counts by venue, with average score shown for context.")

    with col_b:
        st.markdown("#### 🏏 Average Score by Venue")
        fig2 = px.bar(venue_stats.sort_values("Avg Score"), x="Avg Score", y="venue",
                      orientation="h", color="Avg Score", color_continuous_scale="OrRd",
                      text="Avg Score", template="plotly_dark")
        fig2.update_traces(texttemplate="%{text:.0f}", textposition="outside")
        fig2.update_layout(height=480, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", coloraxis_showscale=False,
                           margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig2, width="stretch", alt="Average first- and second-innings scores at each IPL venue.")

    st.markdown("#### 🏆 Highest Scores at Each Venue")
    fig3 = px.bar(venue_stats.sort_values("Highest Score", ascending=False),
                  x="venue", y="Highest Score",
                  color="Highest Score", color_continuous_scale="Reds",
                  template="plotly_dark", text="Highest Score")
    fig3.update_layout(height=380, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e0e0", coloraxis_showscale=False,
                       xaxis_tickangle=-30, margin=dict(l=10, r=10, t=10, b=100))
    st.plotly_chart(fig3, width="stretch", alt="Highest innings totals recorded at each IPL venue.")

    st.markdown("#### 📋 Full Venue Statistics")
    st.dataframe(
        venue_stats.style.background_gradient(subset=["Avg Score", "Highest Score"], cmap="YlOrRd"),
        width="stretch",
        hide_index=True,
        alt="Match counts, cities, average scores, and highest innings scores by venue.",
    )


# ══════════════════════════════════════════════════════════════════════════════
# SEASON ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
def render_season(matches, deliveries):
    st.markdown('<h2 class="section-title">📅 Season Analysis</h2>', unsafe_allow_html=True)

    from utils.data_loader import SEASON_CHAMPIONS, get_batsman_stats, get_bowler_stats
    seasons = sorted(matches["season"].unique())

    selected_season = st.selectbox("Select Season", seasons, index=len(seasons)-1, key="season_sel")

    # Build season summary
    season_summary = []
    for s in seasons:
        sm = matches[matches["season"] == s]
        sd = deliveries[deliveries["match_id"].isin(sm["id"])]
        bat = get_batsman_stats(sd)
        bowl = get_bowler_stats(sd)
        orange = bat.iloc[0]["Player"] if len(bat) else "N/A"
        orange_r = int(bat.iloc[0]["Runs"]) if len(bat) else 0
        purple = bowl.iloc[0]["Player"] if len(bowl) else "N/A"
        purple_w = int(bowl.iloc[0]["Wickets"]) if len(bowl) else 0
        season_summary.append({
            "Season": s,
            "Champion": SEASON_CHAMPIONS.get(s, sm["winner"].mode()[0] if len(sm) > 0 else "N/A"),
            "Matches": len(sm),
            "Total Runs": int(sd["total_runs"].sum()),
            "Total Wickets": int(sd["wicket_count"].sum()),
            "Orange Cap": orange,
            "Orange Runs": orange_r,
            "Purple Cap": purple,
            "Purple Wickets": purple_w,
        })
    ss_df = pd.DataFrame(season_summary)

    # KPI for selected season
    row = ss_df[ss_df["Season"] == selected_season].iloc[0]
    c1, c2, c3, c4 = st.columns(4)
    kpis = [
        ("🏆 Champion", row["Champion"], str(selected_season)),
        ("🟠 Orange Cap", row["Orange Cap"], f"{row['Orange Runs']} runs"),
        ("🟣 Purple Cap", row["Purple Cap"], f"{row['Purple Wickets']} wickets"),
        ("🏏 Matches", str(int(row["Matches"])), f"Total: {int(row['Total Runs'])} runs"),
    ]
    for col, (label, val, sub) in zip([c1, c2, c3, c4], kpis):
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### 📊 Total Runs Per Season")
        fig = px.bar(ss_df, x="Season", y="Total Runs", color="Total Runs",
                     color_continuous_scale="YlOrRd", template="plotly_dark", text_auto=True)
        fig.update_layout(height=360, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font_color="#e0e0e0", coloraxis_showscale=False,
                          margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch", alt="Total IPL runs scored in each season.")

    with col_b:
        st.markdown("#### 🎳 Total Wickets Per Season")
        fig2 = px.bar(ss_df, x="Season", y="Total Wickets", color="Total Wickets",
                      color_continuous_scale="Blues", template="plotly_dark", text_auto=True)
        fig2.update_layout(height=360, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", coloraxis_showscale=False,
                           margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig2, width="stretch", alt="Total IPL wickets recorded in each season.")

    st.markdown("#### 🏆 Season Champions History")
    champ_count = ss_df.groupby("Champion").size().reset_index(name="Titles").sort_values("Titles", ascending=False)
    fig3 = px.bar(champ_count, x="Champion", y="Titles", color="Titles",
                  color_continuous_scale="Viridis", template="plotly_dark", text="Titles")
    fig3.update_layout(height=380, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e0e0", coloraxis_showscale=False,
                       xaxis_tickangle=-30, margin=dict(l=10, r=10, t=10, b=100))
    st.plotly_chart(fig3, width="stretch", alt="IPL title counts by champion team.")

    st.markdown("#### 📋 Season-by-Season Summary")
    show = ss_df[["Season","Champion","Matches","Total Runs","Total Wickets","Orange Cap","Orange Runs","Purple Cap","Purple Wickets"]]
    st.dataframe(
        show.style.applymap(lambda _: "background-color: rgba(251,146,60,0.15)",
                            subset=["Orange Cap", "Orange Runs"])
                 .applymap(lambda _: "background-color: rgba(167,139,250,0.15)",
                           subset=["Purple Cap", "Purple Wickets"]),
        width="stretch",
        hide_index=True,
        alt="Season champions, match counts, runs, wickets, Orange Cap, and Purple Cap leaders.",
    )


def render(matches, deliveries):
    analysis = st.radio(
        "Choose an analysis",
        ["Toss", "Stadium", "Season"],
        horizontal=True,
        key="other_analysis_choice",
    )
    if analysis == "Toss":
        render_toss(matches, deliveries)
    elif analysis == "Stadium":
        render_stadium(matches, deliveries)
    else:
        render_season(matches, deliveries)
