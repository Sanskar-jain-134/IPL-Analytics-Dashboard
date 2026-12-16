import pandas as pd
import plotly.express as px
import streamlit as st


def _season_stats(matches, deliveries):
    season_lookup = matches.set_index("id")["season"]
    batting = deliveries.copy()
    batting["season"] = batting["match_id"].map(season_lookup)
    batting = batting.dropna(subset=["season", "batsman"])
    batting["legal_ball"] = batting["wide_runs"].fillna(0).eq(0).astype(int)
    batting["four"] = batting["batsman_runs"].eq(4).astype(int)
    batting["six"] = batting["batsman_runs"].eq(6).astype(int)
    if "batting_dismissals" in batting:
        batting["is_out"] = batting["batting_dismissals"].fillna(0)
    else:
        batting["is_out"] = batting["player_dismissed"].eq(batting["batsman"]).astype(int)

    innings = batting.groupby(
        ["batsman", "season", "match_id", "inning"], as_index=False
    ).agg(
        Runs=("batsman_runs", "sum"),
        Balls=("legal_ball", "sum"),
        Fours=("four", "sum"),
        Sixes=("six", "sum"),
        Dismissals=("is_out", "sum"),
        Teams=("batting_team", "first"),
    )

    seasons = innings.groupby(["batsman", "season"], as_index=False).agg(
        Runs=("Runs", "sum"),
        Innings=("inning", "count"),
        Balls=("Balls", "sum"),
        Fours=("Fours", "sum"),
        Sixes=("Sixes", "sum"),
        Dismissals=("Dismissals", "sum"),
        Teams=("Teams", lambda teams: ", ".join(sorted(set(teams.dropna())))),
    )
    dismissals = seasons["Dismissals"].where(seasons["Dismissals"] != 0)
    balls = seasons["Balls"].where(seasons["Balls"] != 0)
    seasons["Average"] = seasons["Runs"].div(dismissals).fillna(0)
    seasons["Strike Rate"] = seasons["Runs"].div(balls).mul(100).fillna(0)
    seasons["Boundaries"] = seasons["Fours"] + seasons["Sixes"]
    seasons["season"] = seasons["season"].astype(int)
    return seasons.sort_values("season")


def render(matches, deliveries):
    st.markdown('<h2 class="section-title">Player Career Trajectory</h2>', unsafe_allow_html=True)
    st.caption("Explore a batter's season-by-season runs, average, strike rate, and team history.")

    season_stats = _season_stats(matches, deliveries)
    career_totals = season_stats.groupby("batsman")["Runs"].sum().sort_values(ascending=False)
    eligible_players = career_totals[career_totals >= 200].index.tolist()
    if not eligible_players:
        st.info("There is not enough batting data to show a career trajectory.")
        return

    player = st.selectbox("Choose a batter", eligible_players, key="career_player")
    player_stats = season_stats[season_stats["batsman"] == player].copy()
    totals = player_stats[["Runs", "Innings", "Balls", "Fours", "Sixes", "Dismissals"]].sum()
    career_average = totals["Runs"] / totals["Dismissals"] if totals["Dismissals"] else 0
    career_strike_rate = totals["Runs"] / totals["Balls"] * 100 if totals["Balls"] else 0
    best_season = player_stats.loc[player_stats["Runs"].idxmax()]

    cards = st.columns(4)
    metrics = [
        ("Career Runs", f"{int(totals['Runs']):,}"),
        ("Career Average", f"{career_average:.1f}"),
        ("Career Strike Rate", f"{career_strike_rate:.1f}"),
        ("Best Season", f"{best_season['season']} · {int(best_season['Runs']):,} runs"),
    ]
    for card, (label, value) in zip(cards, metrics):
        card.markdown(
            f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{value}</div></div>',
            unsafe_allow_html=True,
        )

    metric = st.selectbox(
        "Chart metric",
        ["Runs", "Average", "Strike Rate", "Boundaries", "Innings"],
        key="career_metric",
    )
    fig = px.line(
        player_stats,
        x="season",
        y=metric,
        markers=True,
        custom_data=["Innings", "Runs", "Average", "Strike Rate", "Teams"],
        template="plotly_dark",
        labels={"season": "Season", metric: metric},
        title=f"{player} · {metric} by season",
    )
    fig.update_traces(
        line_color="#f59e0b",
        marker=dict(size=9, color="#ef4444"),
        hovertemplate=(
            "Season %{x}<br>" + metric + ": %{y:.1f}<br>"
            "Innings: %{customdata[0]}<br>Runs: %{customdata[1]}<br>"
            "Average: %{customdata[2]:.1f}<br>Strike rate: %{customdata[3]:.1f}<br>"
            "Team(s): %{customdata[4]}<extra></extra>"
        ),
    )
    fig.update_layout(
        height=430,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e0e0e0",
        xaxis=dict(tickmode="linear", dtick=1),
        margin=dict(l=10, r=10, t=55, b=10),
    )
    st.plotly_chart(
        fig,
        width="stretch",
        alt=f"{player}'s {metric.lower()} across the IPL seasons in which they played.",
    )

    st.markdown("#### Season by season")
    display = player_stats[[
        "season", "Teams", "Innings", "Runs", "Average", "Strike Rate", "Fours", "Sixes"
    ]].rename(columns={"season": "Season", "Teams": "Team(s)"})
    for column in ["Average", "Strike Rate"]:
        display[column] = display[column].round(1)
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        alt=f"Season-by-season batting results for {player}, including runs, average, strike rate, and boundaries.",
    )
