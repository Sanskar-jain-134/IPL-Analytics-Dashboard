import pandas as pd
import numpy as np
import streamlit as st
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "datasets")

@st.cache_data
def load_data():
    matches = pd.read_csv(
        os.path.join(DATA_DIR, "matches.csv"),
        dtype={"match_metadata_json": "string", "innings_metadata_json": "string"},
    )
    deliveries = pd.read_csv(
        os.path.join(DATA_DIR, "deliveries.csv"),
        dtype={
            "extras_json": "string",
            "wickets_json": "string",
            "review_json": "string",
            "replacements_json": "string",
        },
    )

    # Clean matches
    matches["date"] = pd.to_datetime(matches["date"])
    matches["season"] = matches["season"].astype(int)

    # Normalize only franchises that retained the same team through a rename.
    rename_map = {
        "Delhi Daredevils": "Delhi Capitals",
        "Kings XI Punjab": "Punjab Kings",
        "Rising Pune Supergiants": "Rising Pune Supergiant",
        "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    }
    for col in ["team1", "team2", "toss_winner", "winner"]:
        matches[col] = matches[col].replace(rename_map)
    deliveries["batting_team"] = deliveries["batting_team"].replace(rename_map)
    deliveries["bowling_team"] = deliveries["bowling_team"].replace(rename_map)

    return matches, deliveries


def get_team_stats(matches):
    teams = sorted(set(matches["team1"].unique()) | set(matches["team2"].unique()))
    records = []
    for t in teams:
        played = matches[(matches["team1"] == t) | (matches["team2"] == t)]
        wins   = matches[matches["winner"] == t]
        no_result = int(played["winner"].isna().sum())
        decided = len(played) - no_result
        records.append({
            "Team": t,
            "Matches Played": len(played),
            "Wins": len(wins),
            "Losses": len(played) - len(wins) - no_result,
            "No Result": no_result,
            "Win %": round(len(wins) / decided * 100, 1) if decided else 0,
        })
    return pd.DataFrame(records).sort_values("Wins", ascending=False).reset_index(drop=True)


def get_batsman_stats(deliveries):
    innings = deliveries.copy()
    innings["batter_ball"] = innings["wide_runs"].fillna(0).eq(0).astype(int)
    if "batting_dismissals" in innings:
        innings["dismissals"] = innings["batting_dismissals"].fillna(0)
    else:
        innings["dismissals"] = innings["player_dismissed"].eq(innings["batsman"]).astype(int)

    innings = innings.groupby(["batsman", "match_id", "inning"], as_index=False).agg(
        Runs=("batsman_runs", "sum"),
        Balls=("batter_ball", "sum"),
        Dismissals=("dismissals", "sum"),
    )
    bat = innings.groupby("batsman").agg(
        Runs=("Runs", "sum"),
        Balls=("Balls", "sum"),
        Innings=("inning", "count"),
        Dismissals=("Dismissals", "sum"),
    ).reset_index()
    bat["Strike Rate"] = (bat["Runs"] / bat["Balls"].replace(0, np.nan) * 100).round(2)
    bat["Average"] = (bat["Runs"] / bat["Dismissals"].replace(0, np.nan)).round(2)

    fours = deliveries[deliveries["batsman_runs"] == 4].groupby("batsman").size().reset_index(name="Fours")
    sixes = deliveries[deliveries["batsman_runs"] == 6].groupby("batsman").size().reset_index(name="Sixes")

    bat = bat.merge(fours, on="batsman", how="left").merge(sixes, on="batsman", how="left")
    bat[["Fours", "Sixes"]] = bat[["Fours", "Sixes"]].fillna(0).astype(int)
    bat = bat.rename(columns={"batsman": "Player"})
    return bat.sort_values("Runs", ascending=False).reset_index(drop=True)


def get_bowler_stats(deliveries):
    bowl = deliveries.copy()
    if "credited_wickets" in bowl:
        wkts_grp = bowl.groupby("bowler")["credited_wickets"].sum().reset_index(name="Wickets")
    else:
        credited_kinds = {"bowled", "caught", "caught and bowled", "hit wicket", "lbw", "stumped"}
        wkts = bowl[bowl["dismissal_kind"].isin(credited_kinds)]
        wkts_grp = wkts.groupby("bowler").size().reset_index(name="Wickets")

    bowl["legal_balls"] = (
        bowl["wide_runs"].fillna(0).eq(0) & bowl["noball_runs"].fillna(0).eq(0)
    ).astype(int)
    bowl["bowling_runs"] = (
        bowl["total_runs"].fillna(0)
        - bowl["bye_runs"].fillna(0)
        - bowl["legbye_runs"].fillna(0)
        - bowl["penalty_runs"].fillna(0)
    )
    runs_grp = bowl.groupby("bowler").agg(
        Runs=("bowling_runs", "sum"),
        Balls=("legal_balls", "sum"),
        Matches=("match_id", "nunique"),
    ).reset_index()
    runs_grp["Overs"] = (runs_grp["Balls"] // 6 + (runs_grp["Balls"] % 6) / 10).round(1)
    runs_grp["Economy"] = (runs_grp["Runs"] * 6 / runs_grp["Balls"].replace(0, np.nan)).round(2)

    result = runs_grp.merge(wkts_grp, on="bowler", how="left")
    result["Wickets"]  = result["Wickets"].fillna(0).astype(int)
    result["Average"]  = (result["Runs"] / result["Wickets"].replace(0, np.nan)).round(2)
    result["SR"]       = (result["Balls"] / result["Wickets"].replace(0, np.nan)).round(2)
    result = result.rename(columns={"bowler": "Player"})
    return result[result["Wickets"] >= 5].sort_values("Wickets", ascending=False).reset_index(drop=True)


def get_venue_stats(matches, deliveries):
    venue_matches = matches.groupby("venue").agg(
        Matches=("id", "count"),
        City=("city", "first"),
    ).reset_index()

    score_deliveries = deliveries
    if "is_super_over" in deliveries:
        score_deliveries = deliveries[deliveries["is_super_over"].fillna(0).eq(0)]
    inn_runs = score_deliveries.merge(matches[["id", "venue"]], left_on="match_id", right_on="id")
    venue_runs = inn_runs.groupby(["venue", "match_id", "inning"])["total_runs"].sum().reset_index()
    venue_avg = venue_runs.groupby("venue")["total_runs"].mean().reset_index(name="Avg Score")
    venue_high = venue_runs.groupby("venue")["total_runs"].max().reset_index(name="Highest Score")

    result = venue_matches.merge(venue_avg, on="venue", how="left").merge(venue_high, on="venue", how="left")
    result["Avg Score"]     = result["Avg Score"].round(1)
    result["Highest Score"] = result["Highest Score"].fillna(0).astype(int)
    return result.sort_values("Matches", ascending=False).reset_index(drop=True)


SEASON_CHAMPIONS = {
    2008: "Rajasthan Royals", 2009: "Deccan Chargers",
    2010: "Chennai Super Kings", 2011: "Chennai Super Kings",
    2012: "Kolkata Knight Riders", 2013: "Mumbai Indians",
    2014: "Kolkata Knight Riders", 2015: "Mumbai Indians",
    2016: "Sunrisers Hyderabad", 2017: "Mumbai Indians",
    2018: "Chennai Super Kings", 2019: "Mumbai Indians",
    2020: "Mumbai Indians", 2021: "Chennai Super Kings",
    2022: "Gujarat Titans", 2023: "Chennai Super Kings",
    2024: "Kolkata Knight Riders", 2025: "Royal Challengers Bengaluru",
    2026: "Royal Challengers Bengaluru",
}
