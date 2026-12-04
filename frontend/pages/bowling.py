import streamlit as st
import pandas as pd

from components.metrics import format_number, render_metrics
from components.charts import render_bar_chart
from components.tables import render_table


def render_bowling(data):

    bowling_stats = data["bowling_stats"]

    st.title("Bowling Analysis")
    st.caption("Explore bowling performance, wickets and economy rates.")
    st.divider()

    # Team filter
    available_teams = sorted(
        bowling_stats["team"].dropna().unique()
    )

    selected_team = st.selectbox(
        "Filter by team",
        ["All Teams"] + available_teams
    )

    filtered = bowling_stats.copy()

    if selected_team != "All Teams":
        filtered = filtered[
            filtered["team"] == selected_team
        ]

    # Metrics
    average_economy = filtered["economy"].mean()

    render_metrics([
        {
            "label": "Total Wickets",
            "value": format_number(filtered["wickets"].sum())
        },
        {
            "label": "Bowlers",
            "value": format_number(len(filtered))
        },
        {
            "label": "Runs Conceded",
            "value": format_number(filtered["runs_conceded"].sum())
        },
        {
            "label": "Average Economy",
            "value": f"{average_economy:.2f}"
            if pd.notna(average_economy)
            else "-"
        }
    ])

    st.divider()

    # Charts
    left, right = st.columns(2)

    with left:
        st.subheader("Top Wicket Takers")

        chart_data = (
            filtered.nlargest(10, "wickets")
            .sort_values("wickets")
        )

        render_bar_chart(
            chart_data,
            x="wickets",
            y="player",
            color="wickets",
            color_scale="Teal",
            hover_data=["team", "economy", "average"],
            x_title="Wickets"
        )

    with right:
        st.subheader("Best Economy Rates")

        economy_data = filtered[
            (filtered["balls"] >= 60)
            & filtered["economy"].notna()
        ]

        economy_data = (
            economy_data.nsmallest(10, "economy")
            .sort_values("economy", ascending=False)
        )

        render_bar_chart(
            economy_data,
            x="economy",
            y="player",
            color="economy",
            color_scale="Blues",
            hover_data=["team", "wickets", "average"],
            x_title="Economy Rate"
        )

    st.divider()

    # Complete bowling statistics
    st.subheader("Complete Bowling Statistics")

    search = st.text_input(
        "Search bowler",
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

    bowling_columns = [
        "player",
        "team",
        "innings",
        "overs",
        "maidens",
        "runs_conceded",
        "wickets",
        "economy",
        "average",
        "strike_rate",
        "best_wickets",
        "best_runs",
        "four_wicket_hauls",
        "five_wicket_hauls"
    ]

    display_df = display_df.sort_values(
        "wickets",
        ascending=False
    )

    render_table(
        display_df,
        columns=bowling_columns
    )