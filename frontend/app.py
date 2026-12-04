from pages.overview import render_overview
from pages.batting import render_batting
from pages.bowling import render_bowling
from pages.teams import render_teams
from pages.matches import render_matches
import streamlit as st
import pandas as pd
from pathlib import Path

# ==================================================
# COMPONENT IMPORTS
# ==================================================

from components.navbar import render_navbar

from components.metrics import (
    show_metric,
    format_number,
    render_metrics
)

from components.charts import (
    render_bar_chart
)

from components.tables import (
    show_empty_message,
    render_table,
    render_searchable_table
)

from styles import load_css


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="IPL Analytics",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# ==================================================
# PROJECT CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

SEASON = "2026"

DATA_DIR = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / SEASON
)


# ==================================================
# LOAD CSS
# ==================================================

load_css()


# ==================================================
# DATA LOADING
# ==================================================

@st.cache_data
def load_csv(filename):

    file_path = DATA_DIR / filename

    if not file_path.exists():

        raise FileNotFoundError(
            f"Missing file: {filename}. "
            "Run the backend processing and calculations first."
        )

    return pd.read_csv(file_path)


@st.cache_data
def load_all_data():

    return {
        "matches": load_csv("matches.csv"),
        "teams": load_csv("teams.csv"),

        "batting": load_csv("batting.csv"),
        "bowling": load_csv("bowling.csv"),

        "team_scores": load_csv("team_scores.csv"),
        "team_stats": load_csv("team_stats.csv"),

        "batting_stats": load_csv("batting_stats.csv"),
        "bowling_stats": load_csv("bowling_stats.csv"),

        "top_runs": load_csv("top_run_scorers.csv"),
        "top_wickets": load_csv("top_wicket_takers.csv"),

        "points_table": load_csv("points_table.csv")
    }


try:

    data = load_all_data()

except Exception as error:

    st.error(f"Unable to load IPL data: {error}")

    st.info(
        "Run these commands from your project root:\n\n"
        "1. `python3 backend/data_processing.py`\n\n"
        "2. `python3 backend/calculations.py`"
    )

    st.stop()


# ==================================================
# ASSIGN DATAFRAMES
# ==================================================

matches = data["matches"]
teams = data["teams"]

batting = data["batting"]
bowling = data["bowling"]

team_scores = data["team_scores"]
team_stats = data["team_stats"]

batting_stats = data["batting_stats"]
bowling_stats = data["bowling_stats"]

top_runs = data["top_runs"]
top_wickets = data["top_wickets"]

points_table = data["points_table"]


# ==================================================
# DATA PREPARATION
# ==================================================

# Convert date columns.

for df in [matches, batting, bowling, team_scores]:

    if "date" in df.columns:

        df["date"] = pd.to_datetime(
            df["date"],
            errors="coerce"
        )


# Convert numeric columns.

numeric_columns = [

    (
        batting_stats,
        [
            "runs",
            "average",
            "strike_rate",
            "balls",
            "fours",
            "sixes",
            "boundaries"
        ]
    ),

    (
        bowling_stats,
        [
            "wickets",
            "economy",
            "average",
            "strike_rate",
            "runs_conceded",
            "balls"
        ]
    ),

    (
        points_table,
        [
            "matches_played",
            "wins",
            "losses",
            "no_results",
            "points",
            "net_run_rate"
        ]
    )
]


for df, columns in numeric_columns:

    for column in columns:

        if column in df.columns:

            df[column] = pd.to_numeric(
                df[column],
                errors="coerce"
            )


# ==================================================
# NAVIGATION
# ==================================================

page = render_navbar()



# ==================================================
# PAGE NAVIGATION
# ==================================================


if page == "Overview":
    render_overview(data)

elif page == "Batting":
    render_batting(data)

elif page == "Bowling":
    render_bowling(data)

elif page == "Teams":
    render_teams(data)

elif page == "Matches":
    render_matches(data)


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "IPL Analytics | 2026 Season | "
    "Data processed with Python and Pandas | "
    "Visualizations powered by Plotly"
)
