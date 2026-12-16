import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
from pathlib import Path

np.random.seed(42)
random.seed(42)

DATA_DIR = Path(__file__).resolve().parent / "datasets"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ── Teams & venues ──────────────────────────────────────────────────────────
TEAMS = [
    "Mumbai Indians", "Chennai Super Kings", "Royal Challengers Bangalore",
    "Kolkata Knight Riders", "Delhi Capitals", "Sunrisers Hyderabad",
    "Rajasthan Royals", "Punjab Kings", "Lucknow Super Giants",
    "Gujarat Titans"
]

VENUES = {
    "Wankhede Stadium": "Mumbai",
    "MA Chidambaram Stadium": "Chennai",
    "M.Chinnaswamy Stadium": "Bangalore",
    "Eden Gardens": "Kolkata",
    "Arun Jaitley Stadium": "Delhi",
    "Rajiv Gandhi Intl. Cricket Stadium": "Hyderabad",
    "Sawai Mansingh Stadium": "Jaipur",
    "Punjab Cricket Association Stadium": "Mohali",
    "BRSABV Ekana Cricket Stadium": "Lucknow",
    "Narendra Modi Stadium": "Ahmedabad",
    "DY Patil Stadium": "Mumbai",
    "Brabourne Stadium": "Mumbai",
}

HOME_VENUE = {
    "Mumbai Indians": "Wankhede Stadium",
    "Chennai Super Kings": "MA Chidambaram Stadium",
    "Royal Challengers Bangalore": "M.Chinnaswamy Stadium",
    "Kolkata Knight Riders": "Eden Gardens",
    "Delhi Capitals": "Arun Jaitley Stadium",
    "Sunrisers Hyderabad": "Rajiv Gandhi Intl. Cricket Stadium",
    "Rajasthan Royals": "Sawai Mansingh Stadium",
    "Punjab Kings": "Punjab Cricket Association Stadium",
    "Lucknow Super Giants": "BRSABV Ekana Cricket Stadium",
    "Gujarat Titans": "Narendra Modi Stadium",
}

SEASON_CHAMPIONS = {
    2008: "Rajasthan Royals", 2009: "Deccan Chargers",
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

# ── Batsmen & Bowlers ────────────────────────────────────────────────────────
BATSMEN = {
    "Mumbai Indians":        ["Rohit Sharma","Ishan Kishan","Suryakumar Yadav","Hardik Pandya","Kieron Pollard"],
    "Chennai Super Kings":   ["MS Dhoni","Ruturaj Gaikwad","Devon Conway","Ambati Rayudu","Faf du Plessis"],
    "Royal Challengers Bangalore": ["Virat Kohli","AB de Villiers","Glenn Maxwell","Faf du Plessis","Dinesh Karthik"],
    "Kolkata Knight Riders": ["Shubman Gill","Venkatesh Iyer","Eoin Morgan","Andre Russell","Dinesh Karthik"],
    "Delhi Capitals":        ["Rishabh Pant","David Warner","Shikhar Dhawan","Axar Patel","Mitchell Marsh"],
    "Sunrisers Hyderabad":   ["David Warner","Kane Williamson","Manish Pandey","Jonny Bairstow","Nicholas Pooran"],
    "Rajasthan Royals":      ["Sanju Samson","Jos Buttler","Yashasvi Jaiswal","Devdutt Padikkal","Shimron Hetmyer"],
    "Punjab Kings":          ["KL Rahul","Mayank Agarwal","Chris Gayle","Nicholas Pooran","Liam Livingstone"],
    "Lucknow Super Giants":  ["KL Rahul","Quinton de Kock","Deepak Hooda","Marcus Stoinis","Ayush Badoni"],
    "Gujarat Titans":        ["Hardik Pandya","Shubman Gill","David Miller","Wriddhiman Saha","Abhinav Manohar"],
}
BOWLERS = {
    "Mumbai Indians":        ["Jasprit Bumrah","Trent Boult","Rahul Chahar","Krunal Pandya","Hardik Pandya"],
    "Chennai Super Kings":   ["Deepak Chahar","Dwayne Bravo","Ravindra Jadeja","Shardul Thakur","Imran Tahir"],
    "Royal Challengers Bangalore": ["Mohammed Siraj","Yuzvendra Chahal","Harshal Patel","Kyle Jamieson","Washington Sundar"],
    "Kolkata Knight Riders": ["Pat Cummins","Lockie Ferguson","Varun Chakravarthy","Sunil Narine","Shivam Mavi"],
    "Delhi Capitals":        ["Kagiso Rabada","Anrich Nortje","Ravichandran Ashwin","Avesh Khan","Axar Patel"],
    "Sunrisers Hyderabad":   ["Bhuvneshwar Kumar","T Natarajan","Rashid Khan","Umran Malik","Jason Holder"],
    "Rajasthan Royals":      ["Trent Boult","Prasidh Krishna","Yuzvendra Chahal","Ravichandran Ashwin","Riyan Parag"],
    "Punjab Kings":          ["Mohammed Shami","Arshdeep Singh","Ravi Bishnoi","Riley Meredith","Kagiso Rabada"],
    "Lucknow Super Giants":  ["Avesh Khan","Mohsin Khan","Ravi Bishnoi","Jason Holder","Mark Wood"],
    "Gujarat Titans":        ["Mohammed Shami","Lockie Ferguson","Rashid Khan","Alzarri Joseph","R Sai Kishore"],
}

# ── Build matches.csv ────────────────────────────────────────────────────────
matches = []
match_id = 1
for season in range(2008, 2027):
    active = TEAMS if season >= 2022 else TEAMS[:8]
    n_matches = 74 if season >= 2022 else 60
    date = datetime(season, 3, 25)
    for _ in range(n_matches):
        t1, t2 = random.sample(active, 2)
        venue = HOME_VENUE.get(t1, random.choice(list(VENUES.keys())))
        city  = VENUES[venue]
        toss_winner = random.choice([t1, t2])
        toss_decision = random.choice(["bat", "field"])
        batting_first = toss_winner if toss_decision == "bat" else (t2 if toss_winner == t1 else t1)
        chasing       = t2 if batting_first == t1 else t1

        # realistic scores
        score1 = int(np.clip(np.random.normal(170, 20), 100, 230))
        score2 = int(np.clip(np.random.normal(162, 22), 90, 230))

        if score1 > score2:
            winner, result, margin_type, margin = batting_first, "runs", "runs", score1 - score2
        else:
            winner, result, margin_type, margin = chasing, "wickets", "wickets", random.randint(1, 9)

        # final override for known champions in last match of season
        matches.append({
            "id": match_id, "season": season,
            "city": city, "date": date.strftime("%Y-%m-%d"),
            "team1": t1, "team2": t2,
            "toss_winner": toss_winner, "toss_decision": toss_decision,
            "result": result, "dl_applied": random.choices([0, 1], [0.96, 0.04])[0],
            "winner": winner, "win_by_runs": margin if margin_type == "runs" else 0,
            "win_by_wickets": margin if margin_type == "wickets" else 0,
            "player_of_match": random.choice(BATSMEN.get(winner, ["Unknown"])),
            "venue": venue, "umpire1": "Umpire A", "umpire2": "Umpire B",
        })
        date += timedelta(days=1)
        match_id += 1

matches_df = pd.DataFrame(matches)
matches_df.to_csv(DATA_DIR / "matches.csv", index=False)
print(f"matches.csv: {len(matches_df)} rows")

# ── Build deliveries.csv ─────────────────────────────────────────────────────
rows = []
for _, m in matches_df.iterrows():
    mid   = m["id"]
    bat_t = m["team1"]  # simplified
    bowl_t= m["team2"]
    for innings in [1, 2]:
        bteam = bat_t if innings == 1 else bowl_t
        fteam = bowl_t if innings == 1 else bat_t
        batters  = BATSMEN.get(bteam, BATSMEN["Mumbai Indians"])
        bowlers_ = BOWLERS.get(fteam, BOWLERS["Mumbai Indians"])
        over_balls = []
        wickets = 0
        for ov in range(20):
            for ball in range(1, 7):
                batter  = random.choice(batters)
                bowler  = random.choice(bowlers_)
                extras  = random.choices([0,1,2],[0.88,0.07,0.05])[0]
                noball  = random.choices([0,1],[0.97,0.03])[0]
                wide    = random.choices([0,1],[0.93,0.07])[0]
                if wide or noball:
                    run = 1; is_wicket = 0; dis_kind = None; fielder = None
                else:
                    run = random.choices([0,1,2,3,4,6],[0.33,0.30,0.10,0.02,0.15,0.10])[0]
                    if wickets < 10 and ov > 3:
                        is_wicket = random.choices([0,1],[0.94,0.06])[0]
                    else:
                        is_wicket = 0
                    if is_wicket:
                        wickets += 1
                        dis_kind = random.choice(["caught","bowled","lbw","run out","stumped"])
                        fielder  = random.choice(bowlers_) if dis_kind in ["caught","run out"] else None
                    else:
                        dis_kind = None; fielder = None
                rows.append({
                    "match_id": mid, "inning": innings,
                    "batting_team": bteam, "bowling_team": fteam,
                    "over": ov+1, "ball": ball,
                    "batsman": batter, "non_striker": random.choice(batters),
                    "bowler": bowler,
                    "is_super_over": 0,
                    "wide_runs": wide, "bye_runs": 0, "legbye_runs": 0,
                    "noball_runs": noball, "penalty_runs": 0,
                    "batsman_runs": run if not wide else 0,
                    "extra_runs": extras,
                    "total_runs": run + extras,
                    "player_dismissed": batter if is_wicket else None,
                    "dismissal_kind": dis_kind,
                    "fielder": fielder,
                })

deliveries_df = pd.DataFrame(rows)
deliveries_df.to_csv(DATA_DIR / "deliveries.csv", index=False)
print(f"deliveries.csv: {len(deliveries_df)} rows")
