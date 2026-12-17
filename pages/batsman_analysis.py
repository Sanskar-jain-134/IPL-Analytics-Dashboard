import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def render(matches, deliveries):
    st.markdown('<h2 class="section-title">🏏 Batsman Analysis</h2>', unsafe_allow_html=True)

    from utils.data_loader import get_batsman_stats
    bat_stats = get_batsman_stats(deliveries)

    # ── Filters ───────────────────────────────────────────────────────────────
    col1, col2 = st.columns([2, 1])
    with col1:
        all_players = bat_stats[bat_stats["Runs"] >= 200]["Player"].tolist()
        compare_players = st.multiselect("Compare Players", all_players,
                                         default=all_players[:5], key="bat_compare")
    with col2:
        top_n = st.slider("Top N Batsmen", 5, 30, 15, key="bat_topn")

    top_bat = bat_stats.head(top_n)

    # ── KPI Cards ─────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    best = bat_stats.iloc[0]
    kpis = [
        ("👑 Top Run Scorer", best["Player"], f"{int(best['Runs'])} runs"),
        ("⚡ Best Strike Rate", bat_stats.loc[bat_stats['Strike Rate'].idxmax(), 'Player'],
         f"{bat_stats['Strike Rate'].max()}"),
        ("🎯 Highest Average", bat_stats.loc[bat_stats['Average'].idxmax(), 'Player'],
         f"{bat_stats['Average'].max()}"),
        ("💥 Most Sixes", bat_stats.loc[bat_stats['Sixes'].idxmax(), 'Player'],
         f"{int(bat_stats['Sixes'].max())} sixes"),
    ]
    for col, (label, val, sub) in zip([c1, c2, c3, c4], kpis):
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── Top Run Scorers ───────────────────────────────────────────────────────
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown(f"#### 🏆 Top {top_n} Run Scorers")
        fig = px.bar(top_bat.sort_values("Runs"), x="Runs", y="Player", orientation="h",
                     color="Strike Rate", color_continuous_scale="Sunset",
                     text="Runs", template="plotly_dark")
        fig.update_traces(textposition="outside")
        fig.update_layout(height=500, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font_color="#e0e0e0", coloraxis_showscale=False,
                          margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch", alt="Top batters ordered by total runs, with strike rate shown for context.")

    with col_b:
        st.markdown(f"#### ⚡ Strike Rate vs Runs")
        qualifying_batters = bat_stats[bat_stats["Runs"] >= 200]
        fig2 = px.scatter(
            qualifying_batters,
            x="Runs",
            y="Strike Rate",
            color="Average",
            hover_name="Player",
            hover_data={
                "Runs": ":,",
                "Strike Rate": ":.1f",
                "Average": ":.1f",
                "Innings": True,
                "Fours": True,
                "Sixes": True,
            },
            labels={
                "Runs": "Runs scored",
                "Strike Rate": "Strike rate",
                "Average": "Batting average",
            },
            color_continuous_scale="Viridis",
            template="plotly_dark",
            opacity=0.72,
        )
        fig2.update_traces(marker=dict(size=9, line=dict(width=0.6, color="#1a2235")))
        fig2.update_layout(height=500, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0",
                           coloraxis_colorbar=dict(title="Batting average", thickness=14),
                           margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(
            fig2,
            width="stretch",
            alt="Player strike rates against runs scored, with batting average shown by color.",
        )

    # ── Boundaries ────────────────────────────────────────────────────────────
    st.markdown(f"#### 🎯 Fours & Sixes — Top {top_n}")
    boundary_df = top_bat[["Player", "Fours", "Sixes"]].melt("Player", var_name="Type", value_name="Count")
    fig3 = px.bar(boundary_df, x="Player", y="Count", color="Type", barmode="group",
                  color_discrete_map={"Fours": "#3b82f6", "Sixes": "#f59e0b"},
                  template="plotly_dark")
    fig3.update_layout(height=380, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e0e0", legend=dict(orientation="h", y=1.05),
                       margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig3, width="stretch", alt="Fours and sixes scored by the leading IPL batters.")

    # ── Player Comparison Radar ───────────────────────────────────────────────
    if len(compare_players) >= 2:
        st.markdown("#### 🕸️ Player Comparison Radar")
        radar_metrics = ["Runs", "Strike Rate", "Average", "Fours", "Sixes"]
        fig4 = go.Figure()
        cmp_df = bat_stats[bat_stats["Player"].isin(compare_players)][["Player"] + radar_metrics].copy()
        # normalise
        for m in radar_metrics:
            cmp_df[m + "_n"] = (cmp_df[m] - cmp_df[m].min()) / (cmp_df[m].max() - cmp_df[m].min() + 1e-9)
        colors = px.colors.qualitative.Bold
        for i, (_, row) in enumerate(cmp_df.iterrows()):
            vals = [row[m + "_n"] for m in radar_metrics] + [row[radar_metrics[0] + "_n"]]
            fig4.add_trace(go.Scatterpolar(
                r=vals, theta=radar_metrics + [radar_metrics[0]],
                fill="toself", name=row["Player"],
                line_color=colors[i % len(colors)], opacity=0.75,
            ))
        fig4.update_layout(height=480, template="plotly_dark",
                           polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                           plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", legend=dict(orientation="h", y=-0.1),
                           margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig4, width="stretch", alt="Normalized batting statistics for the selected player comparison.")

    # ── Run Distribution ──────────────────────────────────────────────────────
    if compare_players:
        st.markdown("#### 📊 Individual Scoring Breakdown")
        sel = bat_stats[bat_stats["Player"].isin(compare_players)][
            ["Player", "Runs", "Balls", "Innings", "Fours", "Sixes", "Strike Rate", "Average"]
        ]
        st.dataframe(
            sel.style.background_gradient(subset=["Runs", "Strike Rate"], cmap="YlOrRd"),
            width="stretch",
            hide_index=True,
            alt="Runs, balls faced, innings, boundaries, strike rate, and average for selected batters.",
        )
