
import streamlit as st
import pandas as pd

from components.metrics import show_metric
from components.tables import render_table, show_empty_message


def render_matches(data):

    matches = data["matches"]
    team_scores = data["team_scores"]
    batting = data["batting"]
    bowling = data["bowling"]

    # --------------------------------------------------
    # PAGE HEADER
    # --------------------------------------------------

    st.title("Match Centre")
    st.caption("Explore IPL 2026 match results, innings and scorecards.")
    st.divider()

    # --------------------------------------------------
    # TEAM FILTER
    # --------------------------------------------------

    available_teams = sorted(
        set(matches["team1"].dropna())
        | set(matches["team2"].dropna())
    )

    selected_team = st.selectbox(
        "Filter matches by team",
        ["All Teams"] + available_teams,
        key="matches_team_filter"
    )

    filtered_matches = matches.copy()

    if selected_team != "All Teams":
        filtered_matches = filtered_matches[
            (filtered_matches["team1"] == selected_team)
            | (filtered_matches["team2"] == selected_team)
        ]

    if show_empty_message(filtered_matches, "No matches found."):
        return

    # --------------------------------------------------
    # MATCH SELECTION
    # --------------------------------------------------

    filtered_matches = filtered_matches.copy()

    filtered_matches["match_label"] = (
        filtered_matches["date"].dt.strftime("%d %b %Y")
        .fillna("Unknown date")
        + " | "
        + filtered_matches["team1"].fillna("Unknown")
        + " vs "
        + filtered_matches["team2"].fillna("Unknown")
        + " | Match "
        + filtered_matches["match_id"].astype(str)
    )

    selected_label = st.selectbox(
        "Select a match",
        filtered_matches["match_label"].tolist(),
        key="matches_match_selector"
    )

    selected_match = filtered_matches[
        filtered_matches["match_label"] == selected_label
    ].iloc[0]

    match_id = selected_match["match_id"]

    # --------------------------------------------------
    # MATCH DETAILS
    # --------------------------------------------------

    st.divider()

    st.subheader(
        f"{selected_match['team1']} vs {selected_match['team2']}"
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        show_metric(
            "Date",
            selected_match["date"].strftime("%d %b %Y")
            if pd.notna(selected_match["date"])
            else "-"
        )

    with col2:
        show_metric(
            "Venue",
            selected_match["venue"]
            if pd.notna(selected_match["venue"])
            else "-"
        )

    with col3:
        show_metric(
            "City",
            selected_match["city"]
            if pd.notna(selected_match["city"])
            else "-"
        )

    result = selected_match["result"]

    st.info(
        result if pd.notna(result) else "Result unavailable"
    )

    winner = selected_match["winner"]

    st.markdown(
        f"**Winner:** {winner}"
        if pd.notna(winner)
        else "**Winner:** No result"
    )

    # --------------------------------------------------
    # INNINGS SCORECARD
    # --------------------------------------------------

    st.divider()
    st.subheader("Innings Scorecard")

    match_score = team_scores[
        team_scores["match_id"] == match_id
    ].sort_values("innings")

    if not match_score.empty:

        score_display = match_score[
            [
                "innings",
                "team",
                "runs",
                "wickets",
                "overs",
                "is_super_over"
            ]
        ].copy()

        score_display["Innings Type"] = (
            score_display["is_super_over"].apply(
                lambda value: (
                    "Super Over"
                    if str(value).lower() == "true"
                    else "Regular"
                )
            )
        )

        score_display = score_display.drop(
            columns=["is_super_over"]
        )

        render_table(score_display)

    else:
        st.info("No innings scorecard available.")

    # --------------------------------------------------
    # BATTING SCORECARD
    # --------------------------------------------------

    st.divider()
    st.subheader("Batting Scorecard")

    match_batting = batting[
        batting["match_id"] == match_id
    ].copy()

    if not match_batting.empty:

        innings_options = sorted(
            match_batting["innings"].dropna().unique()
        )

        selected_innings = st.selectbox(
            "Select batting innings",
            innings_options,
            key="matches_batting_innings"
        )

        batting_display = match_batting[
            match_batting["innings"] == selected_innings
        ]

        render_table(
            batting_display,
            columns=[
                "player",
                "runs",
                "balls",
                "fours",
                "sixes",
                "strike_rate",
                "dismissal_text",
                "not_out"
            ]
        )

    else:
        st.info("No batting scorecard available.")

    # --------------------------------------------------
    # BOWLING SCORECARD
    # --------------------------------------------------

    st.divider()
    st.subheader("Bowling Scorecard")

    match_bowling = bowling[
        bowling["match_id"] == match_id
    ].copy()

    if not match_bowling.empty:

        bowling_innings_options = sorted(
            match_bowling["innings"].dropna().unique()
        )

        selected_bowling_innings = st.selectbox(
            "Select bowling innings",
            bowling_innings_options,
            key="matches_bowling_innings"
        )

        bowling_display = match_bowling[
            match_bowling["innings"] == selected_bowling_innings
        ]

        render_table(
            bowling_display,
            columns=[
                "player",
                "overs",
                "maidens",
                "runs",
                "wickets",
                "economy",
                "wides",
                "noballs"
            ]
        )

    else:
        st.info("No bowling scorecard available.")
