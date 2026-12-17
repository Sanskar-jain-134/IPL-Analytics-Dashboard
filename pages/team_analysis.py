import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def render(matches, deliveries):
    st.markdown('<h2 class="section-title">🏏 Team Analysis</h2>', unsafe_allow_html=True)

    from utils.data_loader import get_team_stats
    team_stats = get_team_stats(matches)
    teams = sorted(team_stats["Team"].tolist())

    # ── Filters ──────────────────────────────────────────────────────────────
    selected_teams = st.multiselect(
        "Select teams to compare", teams, default=teams[:6], key="team_filter"
    )
    season_range = (int(matches["season"].min()), int(matches["season"].max()))

    if not selected_teams:
        st.warning("Please select at least one team.")
        return

    filt_matches = matches[
        (matches["team1"].isin(selected_teams)) | (matches["team2"].isin(selected_teams))
    ]

    from utils.data_loader import get_team_stats
    stats = get_team_stats(filt_matches)
    stats = stats[stats["Team"].isin(selected_teams)]

    # ── KPI Cards ────────────────────────────────────────────────────────────
    top = stats.iloc[0] if len(stats) else None
    c1, c2, c3, c4 = st.columns(4)
    kpis = [
        ("🏆 Most Wins", f"{top['Team']}" if top is not None else "-", f"{int(top['Wins'])} wins" if top is not None else ""),
        ("📊 Total Matches", str(int(stats['Matches Played'].sum())), f"{season_range[0]}–{season_range[1]}"),
        ("🎯 Best Win %", f"{stats['Win %'].max()}%", stats.loc[stats['Win %'].idxmax(), 'Team'] if len(stats) else "-"),
        ("⚡ Teams Compared", str(len(selected_teams)), "in selection"),
    ]
    for col, (label, val, sub) in zip([c1, c2, c3, c4], kpis):
        col.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{val}</div>
            <div class="kpi-sub">{sub}</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # ── Win % Bar Chart ───────────────────────────────────────────────────────
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### 🏅 Total Wins by Team")
        fig = px.bar(stats.sort_values("Wins"), x="Wins", y="Team", orientation="h",
                     color="Win %", color_continuous_scale="RdYlGn",
                     text="Wins", template="plotly_dark")
        fig.update_traces(textposition="outside")
        fig.update_layout(height=420, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                          font_color="#e0e0e0", coloraxis_showscale=False,
                          margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig, width="stretch", alt="Selected teams ranked by match wins in the chosen seasons.")

    with col_b:
        st.markdown("#### 📈 Win Percentage")
        fig2 = px.bar(stats.sort_values("Win %"), x="Win %", y="Team", orientation="h",
                      color="Win %", color_continuous_scale="Blues",
                      text="Win %", template="plotly_dark")
        fig2.update_traces(texttemplate="%{text}%", textposition="outside")
        fig2.update_layout(height=420, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                           font_color="#e0e0e0", coloraxis_showscale=False,
                           margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig2, width="stretch", alt="Win percentages for the selected teams in the chosen seasons.")

    # ── Season-wise wins ─────────────────────────────────────────────────────
    st.markdown("#### 📅 Season-wise Wins")
    season_wins = []
    for season in range(season_range[0], season_range[1] + 1):
        s_matches = matches[matches["season"] == season]
        for team in selected_teams:
            w = s_matches[s_matches["winner"] == team].shape[0]
            season_wins.append({"Season": season, "Team": team, "Wins": w})
    sw_df = pd.DataFrame(season_wins)
    fig3 = px.line(sw_df, x="Season", y="Wins", color="Team",
                   markers=True, template="plotly_dark",
                   color_discrete_sequence=px.colors.qualitative.Bold)
    fig3.update_layout(height=380, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e0e0", legend=dict(orientation="h", y=-0.2),
                       margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig3, width="stretch", alt="Selected teams' match wins by season.")

    # ── Head-to-Head ──────────────────────────────────────────────────────────
    st.markdown("#### ⚔️ Head-to-Head Matrix")
    h2h = pd.DataFrame(0, index=selected_teams, columns=selected_teams)
    for _, row in filt_matches.iterrows():
        if row["winner"] in selected_teams and row["team1"] in selected_teams and row["team2"] in selected_teams:
            loser = row["team2"] if row["winner"] == row["team1"] else row["team1"]
            if loser in selected_teams:
                h2h.loc[row["winner"], loser] += 1
    heatmap_values = h2h.astype(float)
    heatmap_text = h2h.astype(str).values
    for i, team in enumerate(selected_teams):
        heatmap_values.loc[team, team] = None
        heatmap_text[i, i] = "—"

    # Keep annotations readable for small selections; use hover for larger matrices.
    show_cell_values = len(selected_teams) <= 10
    axis_font_size = max(9, min(12, 180 // max(len(selected_teams), 1)))
    fig4 = go.Figure(data=go.Heatmap(
        z=heatmap_values.values,
        x=h2h.columns.tolist(),
        y=h2h.index.tolist(),
        colorscale="YlOrRd",
        zmin=0,
        text=heatmap_text,
        texttemplate="%{text}" if show_cell_values else None,
        textfont={"size": axis_font_size},
        xgap=2,
        ygap=2,
        hoverongaps=False,
        colorbar={"title": "Wins", "thickness": 14},
        hovertemplate="%{y} beat %{x}<br>Wins: %{z}<extra></extra>",
    ))
    fig4.update_layout(
        height=max(460, min(850, 36 * len(selected_teams) + 180)),
        template="plotly_dark",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e0e0e0",
        margin=dict(l=10, r=30, t=20, b=100),
        xaxis=dict(title="Opponent", tickangle=-35, tickfont=dict(size=axis_font_size), automargin=True),
        yaxis=dict(title="Team", tickfont=dict(size=axis_font_size), automargin=True),
    )
    st.plotly_chart(
        fig4,
        width="stretch",
        alt="Head-to-head wins for each selected team against the other selected teams; values are shown in cells for up to ten teams and on hover for larger selections.",
    )

    # ── Full Stats Table ──────────────────────────────────────────────────────
    st.markdown("#### 📋 Complete Team Statistics")
    st.dataframe(
        stats.style.background_gradient(subset=["Win %"], cmap="Greens"),
        width="stretch",
        hide_index=True,
        alt="Selected teams' match totals, wins, losses, and win percentages.",
    )
