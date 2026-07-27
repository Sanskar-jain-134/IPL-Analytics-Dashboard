# 🏏 IPL Analytics Dashboard

> A production-ready, fully interactive IPL (Indian Premier League) cricket data analysis dashboard built with Python and Streamlit — exploring 16 seasons of IPL data through beautiful visualizations, real-time filters, and deep analytical insights.

---

# 🌟 Project Overview

**IPL Analytics Dashboard** is a **Python and Streamlit-powered data analytics platform** that provides comprehensive insights into IPL cricket statistics across 16 seasons.

✅ Interactive Plotly charts with zoom, hover, and filter  
✅ Dynamic dropdown filters — teams, players, seasons, venues  
✅ Responsive dark-themed cricket-inspired UI  
✅ Radar comparison charts for multi-player and team comparisons  
✅ Head-to-head matrix heatmap  
✅ KPI metric cards for each analysis section  

---

# 🧠 What Problem Does This Solve?

IPL data spanning 16 seasons is massive and impossible to interpret without structured analysis. This dashboard solves that by providing:

- **Team and player performance insights** across every season
- **Toss and venue analysis** to uncover match-winning patterns
- **Batting and bowling comparisons** with radar charts
- **Season-wise trends** for champions, Orange Cap, and Purple Cap holders

---

# 🚀 Key Features

## 🏠 1. Overview

- All-time stats and records
- Top scorers and wicket takers
- Run-rate trends across seasons

---

## 🏏 2. Team Analysis

- Wins and win percentage
- Head-to-head matrix heatmap
- Season-wise performance breakdown

---

## 🧑 3. Batsman Analysis

- Run scorers, strike rates, and averages
- Boundary counts and radar comparisons

---

## 🎳 4. Bowler Analysis

- Wicket takers, economy, and bowling averages
- Dismissal types and radar charts

---

## 🪙 5. Toss Analysis

- Toss impact on match outcomes
- Bat-first vs chase statistics

| Metric | Detail |
|---|---|
| Toss Impact | Win percentage by toss decision |
| Bat First | Win rate when choosing to bat |
| Chase | Win rate when choosing to field |
| Team-wise | Toss win rates per team |

---

## 🏟️ 6. Stadium Analysis

- Venue-wise matches played
- Average and highest scores per ground

---

## 📅 7. Season Analysis

- Champions per season
- Orange Cap and Purple Cap holders
- Season-wise trend visualizations

---

# 🏗️ System Architecture

```text
Load CSV Datasets (matches.csv + deliveries.csv)
        ↓
Data Preprocessing via Pandas & NumPy
        ↓
Page-wise Analysis Modules
        ↓
Interactive Plotly Chart Generation
        ↓
Streamlit Web Framework Rendering
        ↓
Dynamic Filters — Teams, Players, Seasons, Venues
        ↓
Dashboard Display with KPI Cards & Radar Charts
```

---

# 📂 Project Structure

```text
ipl-analytics-dashboard/
├── app.py
├── generate_data.py
├── requirements.txt
├── README.md
├── datasets/
│   ├── matches.csv
│   └── deliveries.csv
├── pages/
│   ├── __init__.py
│   ├── team_analysis.py
│   ├── batsman_analysis.py
│   ├── bowler_analysis.py
│   └── other_analysis.py
├── utils/
│   ├── __init__.py
│   └── data_loader.py
└── notebooks/
    └── eda.ipynb
```

---

# 📖 File Descriptions

| File / Folder | Purpose |
|---|---|
| `app.py` | Main Streamlit application entry point |
| `generate_data.py` | Script to generate synthetic IPL datasets |
| `requirements.txt` | Python package dependencies |
| `datasets/matches.csv` | Match-level data (988 matches, 2008–2023) |
| `datasets/deliveries.csv` | Ball-by-ball data (237,120+ deliveries) |
| `pages/team_analysis.py` | Team performance analysis module |
| `pages/batsman_analysis.py` | Batting statistics module |
| `pages/bowler_analysis.py` | Bowling statistics module |
| `pages/other_analysis.py` | Toss, Stadium, Season analysis module |
| `utils/data_loader.py` | Data loading and preprocessing helpers |
| `notebooks/eda.ipynb` | Exploratory Data Analysis notebook |

---

# 📊 Dataset Information

| File | Rows | Columns | Description |
|---|---|---|---|
| `matches.csv` | ~988 | 18 | One row per IPL match |
| `deliveries.csv` | ~237,120 | 21 | One row per ball delivered |

## matches.csv Columns

`id, season, city, date, team1, team2, toss_winner, toss_decision, result, dl_applied, winner, win_by_runs, win_by_wickets, player_of_match, venue, umpire1, umpire2`

## deliveries.csv Columns

`match_id, inning, batting_team, bowling_team, over, ball, batsman, non_striker, bowler, is_super_over, wide_runs, bye_runs, legbye_runs, noball_runs, penalty_runs, batsman_runs, extra_runs, total_runs, player_dismissed, dismissal_kind, fielder`

> **Note:** The bundled dataset is synthetically generated to closely mirror real IPL statistics. For analysis with actual IPL data, replace the CSV files with data from [Kaggle IPL Dataset](https://www.kaggle.com/datasets/nowke9/ipldata).

---

# ⚙️ Technologies Used

## Backend & Data Processing
- Python 3.10+
- Pandas
- NumPy

## Visualization
- Plotly
- Matplotlib
- Seaborn

## Web Framework
- Streamlit 1.32+

## Styling
- Custom CSS
- Google Fonts — Rajdhani + Space Grotesk

---

# 🔄 Complete Application Flow

```text
Clone Repository & Install Dependencies
        ↓
Generate Sample Data via generate_data.py
        ↓
Run Dashboard via streamlit run app.py
        ↓
Open Browser at http://localhost:8501
        ↓
Select Analysis Section from Sidebar
        ↓
Apply Dynamic Filters — Teams, Players, Seasons, Venues
        ↓
Explore Interactive Charts, KPI Cards & Radar Comparisons
```

---

# 🛠️ Installation Guide

## 1️⃣ Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/ipl-analytics-dashboard.git
cd ipl-analytics-dashboard
```

---

## 2️⃣ Create Virtual Environment

### Windows
```bash
python -m venv venv
venv\Scripts\activate
```

### macOS / Linux
```bash
python -m venv venv
source venv/bin/activate
```

---

## 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4️⃣ Generate Sample Data

```bash
python generate_data.py
```

> This creates `datasets/matches.csv` and `datasets/deliveries.csv` with realistic IPL data.

---

## 5️⃣ Run the Dashboard

```bash
streamlit run app.py
```

Open your browser at:

```text
http://localhost:8501
```

---

# 🚢 Deployment

## Streamlit Community Cloud (Free)

```text
1. Push project to a public GitHub repository
2. Go to share.streamlit.io
3. Click New App → select repo → set app.py as main file
4. Click Deploy — live in minutes!
```

## Heroku

```bash
heroku create your-ipl-dashboard
git push heroku main
heroku open
```

## Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

---

# 📈 Future Improvements

- [ ] Live IPL data integration via ESPNCricinfo API
- [ ] Player career trajectory charts
- [ ] Machine learning win probability predictor
- [ ] Fantasy points calculator
- [ ] Export reports as PDF
- [ ] Mobile-optimized layout
- [ ] Dark / light mode toggle
- [ ] Social sharing of stats cards

---

# 🎯 Project Summary

### One-Line Description

> "A production-ready Streamlit dashboard that analyzes 16 seasons of IPL cricket data with interactive Plotly visualizations, dynamic filters, team and player comparisons, toss analysis, and season-wise insights."

---

## Author

Parivelrajan M R

Final Year B.Tech Information Technology

College of Engineering Guindy (CEG)

Anna University, Chennai
