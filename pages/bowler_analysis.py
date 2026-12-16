import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np


def render(matches, deliveries):
    st.markdown('<h2 class="section-title">🎳 Bowler Analysis</h2>', unsafe_allow_html=True)

    from utils.data_loader import get_bowler_stats
    bowl_stats = get_bowler_stats(deliveries)

    # ── Filters ───────────────────────────────────────────────────────────────
    col1, col2 = st.columns([2, 1])
    with col1:
        all_bowlers = bowl_stats["Player"].tolist()
        compare_bowlers = st.multiselect("Compare Bowlers", all_bowlers,
                                          default=all_bowlers[:5], key="bowl_compare")
    with col2:
        top_n = st.slider("Top N Bowlers", 5, 30, 15, key="bowl_topn")

    top_bowl = bowl_stats.head(top_n)

    # ── KPI Cards ─────────────────────────────────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    best = bowl_stats.iloc[0]
    eco_best = bowl_stats[bowl_stats["Wickets"] >= 20].sort_values("Economy").iloc[0]
    avg_best = bowl_stats[bowl_stats["Wickets"] >= 20].sort_values("Average").iloc[0]
    kpis = [
        ("🏆 Most Wickets", best["Player"], f"{int(best['Wickets'])} wickets"),
        ("💨 Best Economy", eco_best["Player"], f"{eco_best['Economy']} runs/over"),
        ("🎯 Best Average", avg_best["Player"], f"{avg_best['Average']} runs/wicket"),
        ("⚡ Total Wickets", str(int(bowl_stats["Wickets"].sum())), "across all matches"),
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
        st.markdown(f"#### 🏆 Top {top_n} Wicket Takers")
        fig = px.bar(top_bowl.sort_values("Wickets"), x="Wickets", y="Player",
                     orientation="h", color="Economy", color_continuous_scale="RdYlGn_r",
                     text="Wickets", template="plotly_dark")
        fig.update_traces(textposition="outside")
        fig.update_layout(height=500, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font_color="#e0e0e0", coloraxis_showscale=False,
                          margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch", alt="Top bowlers ranked by wickets, with economy shown for context.")

    with col_b:
        st.markdown("#### 📉 Economy vs Wickets")
        sig = bowl_stats[bowl_stats["Wickets"] >= 10].copy()
        fig2 = px.scatter(sig, x="Wickets", y="Economy",
                          size="Overs", color="Average", text="Player",
                          color_continuous_scale="RdBu_r", template="plotly_dark")
        fig2.update_traces(textposition="top center", textfont_size=9)
        fig2.update_layout(height=500, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", coloraxis_showscale=False,
                           margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig2, width="stretch", alt="Economy rate and wickets for bowlers with at least ten wickets.")

    # ── Dismissal type pie ────────────────────────────────────────────────────
    col_c, col_d = st.columns(2)
    with col_c:
        st.markdown("#### 🎯 Dismissal Types")
        dis = deliveries[deliveries["dismissal_kind"].notna()].groupby("dismissal_kind").size().reset_index(name="Count")
        fig3 = px.pie(dis, names="dismissal_kind", values="Count",
                      color_discrete_sequence=px.colors.qualitative.Bold,
                      template="plotly_dark", hole=0.4)
        fig3.update_layout(height=380, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", legend=dict(orientation="h", y=-0.1),
                           margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig3, width="stretch", alt="Distribution of recorded IPL dismissals by dismissal type.")

    with col_d:
        st.markdown("#### 🎳 Bowling Average vs SR")
        q = bowl_stats[bowl_stats["Wickets"] >= 15].copy()
        fig4 = px.scatter(q, x="Average", y="SR", size="Wickets",
                          color="Economy", text="Player",
                          color_continuous_scale="Turbo", template="plotly_dark")
        fig4.update_traces(textposition="top center", textfont_size=9)
        fig4.update_layout(height=380, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", coloraxis_showscale=False,
                           margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig4, width="stretch", alt="Bowling average and strike rate for bowlers with at least fifteen wickets.")

    # ── Comparison Radar ──────────────────────────────────────────────────────
    if len(compare_bowlers) >= 2:
        st.markdown("#### 🕸️ Bowler Comparison Radar")
        metrics = ["Wickets", "Economy", "Average", "SR", "Overs"]
        radar_df = bowl_stats[bowl_stats["Player"].isin(compare_bowlers)][["Player"] + metrics].copy()
        # invert economy/average/SR so lower = better normalised to higher
        for inv in ["Economy", "Average", "SR"]:
            radar_df[inv + "_n"] = 1 - (radar_df[inv] - radar_df[inv].min()) / (radar_df[inv].max() - radar_df[inv].min() + 1e-9)
        radar_df["Wickets_n"] = (radar_df["Wickets"] - radar_df["Wickets"].min()) / (radar_df["Wickets"].max() - radar_df["Wickets"].min() + 1e-9)
        radar_df["Overs_n"]   = (radar_df["Overs"] - radar_df["Overs"].min()) / (radar_df["Overs"].max() - radar_df["Overs"].min() + 1e-9)
        norm_cols = ["Wickets_n", "Economy_n", "Average_n", "SR_n", "Overs_n"]
        labels    = ["Wickets", "Economy ↑", "Average ↑", "SR ↑", "Overs"]
        fig5 = go.Figure()
        colors = px.colors.qualitative.Bold
        for i, (_, row) in enumerate(radar_df.iterrows()):
            vals = [row[c] for c in norm_cols] + [row[norm_cols[0]]]
            fig5.add_trace(go.Scatterpolar(
                r=vals, theta=labels + [labels[0]],
                fill="toself", name=row["Player"],
                line_color=colors[i % len(colors)], opacity=0.75,
            ))
        fig5.update_layout(height=480, template="plotly_dark",
                           polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                           plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", legend=dict(orientation="h", y=-0.1),
                           margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig5, width="stretch", alt="Normalized bowling statistics for the selected bowler comparison.")

    if compare_bowlers:
        sel = bowl_stats[bowl_stats["Player"].isin(compare_bowlers)][
            ["Player", "Wickets", "Runs", "Overs", "Economy", "Average", "SR", "Matches"]
        ]
        st.dataframe(
            sel.style.background_gradient(subset=["Wickets"], cmap="Reds"),
            width="stretch",
            hide_index=True,
            alt="Wickets, runs conceded, overs, economy, average, and strike rate for selected bowlers.",
        )
