import streamlit as st

from components.metrics import format_number, render_metrics
from components.charts import render_bar_chart


def render_teams(data):

    points_table = data["points_table"]
    team_stats = data["team_stats"]

    st.title("Team Analysis")
    st.caption("Compare team performance and explore season standings.")
    st.divider()

    # Points table
    st.subheader("IPL Points Table")

    st.dataframe(
        points_table,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "NRR is provisional and follows the current backend calculation."
    )

    st.divider()

    # Team comparison charts
    left, right = st.columns(2)

    with left:
        st.subheader("Team Wins")

        wins_data = points_table.sort_values("wins")

        render_bar_chart(
            wins_data,
            x="wins",
            y="team",
            color="wins",
            color_scale="Blues",
            x_title="Wins",
            height=450
        )

    with right:
        st.subheader("Runs Scored by Teams")

        runs_data = team_stats.sort_values("runs_scored")

        render_bar_chart(
            runs_data,
            x="runs_scored",
            y="team",
            color="runs_scored",
            color_scale="Teal",
            x_title="Runs",
            height=450
        )

    st.divider()

    # Individual team performance
    st.subheader("Individual Team Performance")

    available_teams = sorted(
        team_stats["team"].dropna().unique()
    )

    selected_team = st.selectbox(
        "Select a team",
        available_teams
    )

    selected_stats = team_stats[
        team_stats["team"] == selected_team
    ]

    if not selected_stats.empty:

        row = selected_stats.iloc[0]

        render_metrics([
            {
                "label": "Matches",
                "value": format_number(row["matches_played"])
            },
            {
                "label": "Wins",
                "value": format_number(row["wins"])
            },
            {
                "label": "Runs Scored",
                "value": format_number(row["runs_scored"])
            },
            {
                "label": "Runs Conceded",
                "value": format_number(row["runs_conceded"])
            }
        ])