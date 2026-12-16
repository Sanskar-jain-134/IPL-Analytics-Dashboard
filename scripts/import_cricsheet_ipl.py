"""Convert Cricsheet's IPL JSON archive into the dashboard CSV files."""

from __future__ import annotations

import argparse
import csv
import json
import zipfile
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "datasets"
DEFAULT_ARCHIVE = DATA_DIR / "cricsheet_ipl_json.zip"

# Normalize franchise names that changed while keeping distinct replacement
# franchises (for example, Deccan Chargers and Sunrisers Hyderabad) separate.
TEAM_ALIASES = {
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
}

BOWLER_CREDITED_DISMISSALS = {
    "bowled",
    "caught",
    "caught and bowled",
    "hit wicket",
    "lbw",
    "stumped",
}

MATCH_COLUMNS = [
    "id", "season", "season_label", "date", "end_date", "city",
    "team1", "team2", "source_team1", "source_team2", "toss_winner",
    "source_toss_winner", "toss_decision", "result", "dl_applied", "winner",
    "source_winner", "eliminator", "source_eliminator", "win_by_runs", "win_by_wickets", "player_of_match",
    "venue", "umpire1", "umpire2", "match_type", "gender", "event_name",
    "event_match_number", "event_stage", "outcome_method", "match_metadata_json",
    "innings_metadata_json",
]

DELIVERY_COLUMNS = [
    "match_id", "inning", "batting_team", "bowling_team", "over", "ball",
    "batsman", "non_striker", "bowler", "is_super_over", "wide_runs",
    "bye_runs", "legbye_runs", "noball_runs", "penalty_runs", "batsman_runs",
    "extra_runs", "total_runs", "player_dismissed", "dismissal_kind", "fielder",
    "source_batting_team", "source_bowling_team", "actual_delivery",
    "dismissal_count", "credited_wickets", "target_runs", "target_overs",
    "wicket_count", "batting_dismissals", "extras_json", "wickets_json",
    "review_json", "replacements_json",
]


def normalize_team(name: str | None) -> str | None:
    if name is None:
        return None
    return TEAM_ALIASES.get(name, name)


def json_cell(value: Any) -> str:
    if value is None or value == {} or value == []:
        return ""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def int_value(value: Any) -> int:
    return int(value or 0)


def names_cell(values: Any) -> str:
    if not isinstance(values, list):
        return "" if values is None else str(values)
    return ", ".join(str(value) for value in values)


def fielders_cell(wicket: dict[str, Any]) -> str:
    fielders = wicket.get("fielders", [])
    names = [item.get("name", "") for item in fielders if isinstance(item, dict)]
    return ", ".join(name for name in names if name)


def match_record(match_id: int, info: dict[str, Any], innings: list[dict[str, Any]]) -> dict[str, Any]:
    teams = info.get("teams", [])
    source_team1 = teams[0] if teams else ""
    source_team2 = teams[1] if len(teams) > 1 else ""
    toss = info.get("toss", {})
    outcome = info.get("outcome", {})
    margin = outcome.get("by", {})
    dates = info.get("dates", [])
    officials = info.get("officials", {})
    umpires = officials.get("umpires", [])
    event = info.get("event", {})
    if not isinstance(event, dict):
        event = {"name": str(event)}

    if "runs" in margin:
        result = "runs"
    elif "wickets" in margin:
        result = "wickets"
    else:
        result = outcome.get("result", "")

    innings_metadata = [
        {key: value for key, value in item.items() if key != "overs"}
        for item in innings
    ]

    return {
        "id": match_id,
        # The played year handles Cricsheet's spanning labels (e.g. 2007/08)
        # and the delayed 2020/21 edition consistently for season filters.
        "season": int(dates[0][:4]) if dates else int(str(info.get("season", 0))[:4]),
        "season_label": info.get("season", ""),
        "date": dates[0] if dates else "",
        "end_date": dates[-1] if dates else "",
        "city": info.get("city", ""),
        "team1": normalize_team(source_team1),
        "team2": normalize_team(source_team2),
        "source_team1": source_team1,
        "source_team2": source_team2,
        "toss_winner": normalize_team(toss.get("winner")),
        "source_toss_winner": toss.get("winner", ""),
        "toss_decision": toss.get("decision", ""),
        "result": result,
        "dl_applied": int(str(outcome.get("method") or "").lower() in {"d/l", "dls"}),
        # Cricsheet records Super Over winners in "eliminator" for tied scores.
        "winner": normalize_team(outcome.get("winner") or outcome.get("eliminator")),
        "source_winner": outcome.get("winner", ""),
        "eliminator": normalize_team(outcome.get("eliminator")),
        "source_eliminator": outcome.get("eliminator", ""),
        "win_by_runs": int_value(margin.get("runs")),
        "win_by_wickets": int_value(margin.get("wickets")),
        "player_of_match": names_cell(info.get("player_of_match", [])),
        "venue": info.get("venue", ""),
        "umpire1": umpires[0] if umpires else "",
        "umpire2": umpires[1] if len(umpires) > 1 else "",
        "match_type": info.get("match_type", ""),
        "gender": info.get("gender", ""),
        "event_name": event.get("name", ""),
        "event_match_number": event.get("match_number", ""),
        "event_stage": event.get("stage", ""),
        "outcome_method": outcome.get("method", ""),
        "match_metadata_json": json_cell(info),
        "innings_metadata_json": json_cell(innings_metadata),
    }


def delivery_records(match_id: int, info: dict[str, Any], innings: list[dict[str, Any]]):
    teams = info.get("teams", [])
    for inning_number, inning in enumerate(innings, start=1):
        source_batting_team = inning.get("team", "")
        source_bowling_team = next((team for team in teams if team != source_batting_team), "")
        target = inning.get("target", {})
        is_super_over = int(bool(inning.get("super_over", False)))

        for over_entry in inning.get("overs", []):
            over_number = int_value(over_entry.get("over")) + 1
            for ball_number, delivery in enumerate(over_entry.get("deliveries", []), start=1):
                extras = delivery.get("extras", {})
                runs = delivery.get("runs", {})
                wickets = delivery.get("wickets", [])
                first_wicket = wickets[0] if wickets else {}
                kinds = [wicket.get("kind", "") for wicket in wickets]
                batter = delivery.get("batter", "")
                credited_wickets = sum(
                    kind in BOWLER_CREDITED_DISMISSALS for kind in kinds
                )
                wicket_count = sum(kind != "retired hurt" for kind in kinds)
                batting_dismissals = sum(
                    wicket.get("player_out") == batter
                    and wicket.get("kind") != "retired hurt"
                    for wicket in wickets
                )

                yield {
                    "match_id": match_id,
                    "inning": inning_number,
                    "batting_team": normalize_team(source_batting_team),
                    "bowling_team": normalize_team(source_bowling_team),
                    "over": over_number,
                    "ball": ball_number,
                    "batsman": batter,
                    "non_striker": delivery.get("non_striker", ""),
                    "bowler": delivery.get("bowler", ""),
                    "is_super_over": is_super_over,
                    "wide_runs": int_value(extras.get("wides")),
                    "bye_runs": int_value(extras.get("byes")),
                    "legbye_runs": int_value(extras.get("legbyes")),
                    "noball_runs": int_value(extras.get("noballs")),
                    "penalty_runs": int_value(extras.get("penalty")),
                    "batsman_runs": int_value(runs.get("batter")),
                    "extra_runs": int_value(runs.get("extras")),
                    "total_runs": int_value(runs.get("total")),
                    "player_dismissed": first_wicket.get("player_out", ""),
                    "dismissal_kind": first_wicket.get("kind", ""),
                    "fielder": fielders_cell(first_wicket),
                    "source_batting_team": source_batting_team,
                    "source_bowling_team": source_bowling_team,
                    "actual_delivery": delivery.get("actual_delivery", ""),
                    "dismissal_count": len(wickets),
                    "credited_wickets": credited_wickets,
                    "target_runs": target.get("runs", ""),
                    "target_overs": target.get("overs", ""),
                    "wicket_count": wicket_count,
                    "batting_dismissals": batting_dismissals,
                    "extras_json": json_cell(extras),
                    "wickets_json": json_cell(wickets),
                    "review_json": json_cell(delivery.get("review")),
                    "replacements_json": json_cell(delivery.get("replacements")),
                }


def import_archive(archive_path: Path, output_dir: Path) -> tuple[int, int]:
    if not archive_path.is_file():
        raise FileNotFoundError(
            f"Archive not found: {archive_path}. Download the IPL JSON archive from "
            "https://cricsheet.org/downloads/ and save it as datasets/cricsheet_ipl_json.zip."
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    matches_path = output_dir / "matches.csv"
    deliveries_path = output_dir / "deliveries.csv"
    match_count = delivery_count = 0

    with zipfile.ZipFile(archive_path) as archive, \
            matches_path.open("w", newline="", encoding="utf-8") as matches_file, \
            deliveries_path.open("w", newline="", encoding="utf-8") as deliveries_file:
        match_writer = csv.DictWriter(matches_file, fieldnames=MATCH_COLUMNS)
        delivery_writer = csv.DictWriter(deliveries_file, fieldnames=DELIVERY_COLUMNS)
        match_writer.writeheader()
        delivery_writer.writeheader()

        json_paths = sorted(
            (name for name in archive.namelist() if name.lower().endswith(".json")),
            key=lambda name: (0, int(Path(name).stem))
            if Path(name).stem.isdigit()
            else (1, name),
        )
        for fallback_id, name in enumerate(json_paths, start=1):
            payload = json.loads(archive.read(name))
            info = payload["info"]
            innings = payload.get("innings", [])
            match_id = int(Path(name).stem) if Path(name).stem.isdigit() else fallback_id

            match_writer.writerow(match_record(match_id, info, innings))
            match_count += 1
            for row in delivery_records(match_id, info, innings):
                delivery_writer.writerow(row)
                delivery_count += 1

    return match_count, delivery_count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--output-dir", type=Path, default=DATA_DIR)
    args = parser.parse_args()

    matches, deliveries = import_archive(args.archive, args.output_dir)
    print(f"Imported {matches:,} matches and {deliveries:,} deliveries.")
    print(f"Matches: {args.output_dir / 'matches.csv'}")
    print(f"Deliveries: {args.output_dir / 'deliveries.csv'}")


if __name__ == "__main__":
    main()
