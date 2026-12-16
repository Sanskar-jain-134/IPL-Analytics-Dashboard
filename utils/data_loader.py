import pandas as pd
import numpy as np
import streamlit as st
import os

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "datasets")

@st.cache_data
def load_data():
    matches = pd.read_csv(os.path.join(DATA_DIR, "matches.csv"))
    deliveries = pd.read_csv(os.path.join(DATA_DIR, "deliveries.csv"))

    # Clean matches
    matches["date"] = pd.to_datetime(matches["date"])
    matches["season"] = matches["season"].astype(int)

    # Standardise team names (older franchise names → current)
    rename_map = {
        "Deccan Chargers": "Sunrisers Hyderabad",
        "Delhi Daredevils": "Delhi Capitals",
        "Kings XI Punjab": "Punjab Kings",
        "Rising Pune Supergiant": "Rajasthan Royals",
        "Rising Pune Supergiants": "Rajasthan Royals",
        "Pune Warriors": "Kolkata Knight Riders",
        "Kochi Tuskers Kerala": "Chennai Super Kings",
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
        records.append({
            "Team": t,
            "Matches Played": len(played),
            "Wins": len(wins),
            "Losses": len(played) - len(wins),
            "Win %": round(len(wins) / len(played) * 100, 1) if len(played) else 0,
        })
    return pd.DataFrame(records).sort_values("Wins", ascending=False).reset_index(drop=True)


def get_batsman_stats(deliveries):
    bat = deliveries.groupby("batsman").agg(
        Runs=("batsman_runs", "sum"),
        Balls=("batsman_runs", "count"),
        Innings=("match_id", "nunique"),
    ).reset_index()
    bat["Strike Rate"] = (bat["Runs"] / bat["Balls"] * 100).round(2)
    bat["Average"]     = (bat["Runs"] / bat["Innings"]).round(2)

    fours = deliveries[deliveries["batsman_runs"] == 4].groupby("batsman").size().reset_index(name="Fours")
    sixes = deliveries[deliveries["batsman_runs"] == 6].groupby("batsman").size().reset_index(name="Sixes")

    bat = bat.merge(fours, on="batsman", how="left").merge(sixes, on="batsman", how="left")
    bat[["Fours", "Sixes"]] = bat[["Fours", "Sixes"]].fillna(0).astype(int)
    bat = bat.rename(columns={"batsman": "Player"})
    return bat.sort_values("Runs", ascending=False).reset_index(drop=True)


def get_bowler_stats(deliveries):
    bowl = deliveries.copy()
    wkts = bowl[bowl["dismissal_kind"].notna() & (bowl["dismissal_kind"] != "run out")]
    wkts_grp = wkts.groupby("bowler").size().reset_index(name="Wickets")

    runs_grp  = bowl.groupby("bowler").agg(
        Runs=("total_runs", "sum"),
        Balls=("total_runs", "count"),
        Matches=("match_id", "nunique"),
    ).reset_index()
    runs_grp["Overs"]   = (runs_grp["Balls"] / 6).round(1)
    runs_grp["Economy"] = (runs_grp["Runs"] / runs_grp["Overs"]).round(2)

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

    inn_runs = deliveries.merge(matches[["id", "venue"]], left_on="match_id", right_on="id")
    venue_runs = inn_runs.groupby(["venue", "match_id", "inning"])["batsman_runs"].sum().reset_index()
    venue_avg = venue_runs.groupby("venue")["batsman_runs"].mean().reset_index(name="Avg Score")
    venue_high = venue_runs.groupby("venue")["batsman_runs"].max().reset_index(name="Highest Score")

    result = venue_matches.merge(venue_avg, on="venue", how="left").merge(venue_high, on="venue", how="left")
    result["Avg Score"]     = result["Avg Score"].round(1)
    result["Highest Score"] = result["Highest Score"].fillna(0).astype(int)
    return result.sort_values("Matches", ascending=False).reset_index(drop=True)


SEASON_CHAMPIONS = {
    2008: "Rajasthan Royals", 2009: "Sunrisers Hyderabad",
    2010: "Chennai Super Kings", 2011: "Chennai Super Kings",
    2012: "Kolkata Knight Riders", 2013: "Mumbai Indians",
    2014: "Kolkata Knight Riders", 2015: "Mumbai Indians",
    2016: "Sunrisers Hyderabad", 2017: "Mumbai Indians",
    2018: "Chennai Super Kings", 2019: "Mumbai Indians",
    2020: "Mumbai Indians", 2021: "Chennai Super Kings",
    2022: "Gujarat Titans", 2023: "Chennai Super Kings",
    2024: "Kolkata Knight Riders", 2025: "Royal Challengers Bangalore",
    2026: "Royal Challengers Bangalore",
}
