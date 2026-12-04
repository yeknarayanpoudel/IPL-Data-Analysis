import streamlit as st

from components.metrics import format_number, render_metrics
from components.charts import render_bar_chart
from components.tables import render_table



def render_overview(data):

    matches = data["matches"]
    teams = data["teams"]
    batting_stats = data["batting_stats"]
    top_runs = data["top_runs"]
    top_wickets = data["top_wickets"]
    points_table = data["points_table"]

    st.title("Season Overview")
    st.caption("A complete view of IPL 2026 performance and statistics.")
    st.divider()

    # Season metrics
    total_matches = len(matches)
    total_teams = len(teams)
    total_players = len(batting_stats)
    total_runs = batting_stats["runs"].sum()

    render_metrics([
        {"label": "Matches", "value": format_number(total_matches)},
        {"label": "Teams", "value": format_number(total_teams)},
        {"label": "Players", "value": format_number(total_players)},
        {"label": "Total Runs", "value": format_number(total_runs)}
    ])

    st.divider()

    # Top performers
    left, right = st.columns(2)

    with left:
        st.subheader("Top Run Scorers")

        chart_data = top_runs.head(10).sort_values("runs")

        render_bar_chart(
            chart_data,
            x="runs",
            y="player",
            color="runs",
            color_scale="Blues",
            title=None,
            hover_data=["team", "average", "strike_rate"],
            x_title="Total Runs"
        )

    with right:
        st.subheader("Top Wicket Takers")

        chart_data = top_wickets.head(10).sort_values("wickets")

        render_bar_chart(
            chart_data,
            x="wickets",
            y="player",
            color="wickets",
            color_scale="Teal",
            title=None,
            hover_data=["team", "economy", "average"],
            x_title="Total Wickets"
        )

    st.divider()

    # Points table
    st.subheader("Team Standings")

    display_columns = [
        "position",
        "team",
        "matches_played",
        "wins",
        "losses",
        "no_results",
        "points",
        "net_run_rate"
    ]

    render_table(points_table, columns=display_columns)

    st.caption(
        "NRR is based on the current calculation implementation. "
        "Verify official competition rules before treating it as final."
    )