import streamlit as st
import pandas as pd

from components.metrics import format_number, render_metrics
from components.charts import render_bar_chart
from components.tables import render_table



def render_batting(data):

    batting_stats = data["batting_stats"]

    st.title("Batting Analysis")
    st.caption("Explore player batting performance throughout IPL 2026.")
    st.divider()

    # Team filter
    available_teams = sorted(
        batting_stats["team"].dropna().unique()
    )

    selected_team = st.selectbox(
        "Filter by team",
        ["All Teams"] + available_teams
    )

    filtered = batting_stats.copy()

    if selected_team != "All Teams":
        filtered = filtered[
            filtered["team"] == selected_team
        ]

    # Metrics
    render_metrics([
        {
            "label": "Total Runs",
            "value": format_number(filtered["runs"].sum())
        },
        {
            "label": "Players",
            "value": format_number(len(filtered))
        },
        {
            "label": "Total Fours",
            "value": format_number(filtered["fours"].sum())
        },
        {
            "label": "Total Sixes",
            "value": format_number(filtered["sixes"].sum())
        }
    ])

    st.divider()

    # Charts
    left, right = st.columns(2)

    with left:
        st.subheader("Top Run Scorers")

        chart_data = (
            filtered.nlargest(10, "runs")
            .sort_values("runs")
        )

        render_bar_chart(
            chart_data,
            x="runs",
            y="player",
            color="runs",
            color_scale="Blues",
            hover_data=["team", "average", "strike_rate"],
            x_title="Runs"
        )

    with right:
        st.subheader("Batting Strike Rate")

        strike_data = filtered[
            (filtered["balls"] >= 60)
            & filtered["strike_rate"].notna()
        ]

        strike_data = (
            strike_data.nlargest(10, "strike_rate")
            .sort_values("strike_rate")
        )

        render_bar_chart(
            strike_data,
            x="strike_rate",
            y="player",
            color="strike_rate",
            color_scale="Teal",
            hover_data=["team", "runs", "balls"],
            x_title="Strike Rate"
        )

    st.divider()

    # Complete batting statistics
    st.subheader("Complete Batting Statistics")

    search = st.text_input(
        "Search player",
        placeholder="Enter player name..."
    )

    display_df = filtered.copy()

    if search:
        display_df = display_df[
            display_df["player"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    batting_columns = [
        "player",
        "team",
        "innings",
        "runs",
        "balls",
        "average",
        "strike_rate",
        "fours",
        "sixes",
        "boundaries",
        "highest_score",
        "fifties",
        "centuries"
    ]

    display_df = display_df.sort_values(
        "runs",
        ascending=False
    )

    render_table(
        display_df,
        columns=batting_columns
    )