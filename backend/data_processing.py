
import json
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

SEASON = "2026"

RAW_DIR = PROJECT_ROOT / "data" / "raw" / SEASON
SCORECARD_DIR = RAW_DIR / "scorecards"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / SEASON

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# LOAD JSON DATA
# --------------------------------------------------

def load_json(file_path):

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


# --------------------------------------------------
# PROCESS MATCH DATA
# --------------------------------------------------

def process_matches(matches):

    match_rows = []

    for match in matches:

        teams = match.get("teams", [])
        innings = match.get("innings", [])

        team1 = teams[0] if len(teams) > 0 else {}
        team2 = teams[1] if len(teams) > 1 else {}

        # Only use regular innings.
        regular_innings = [
            item for item in innings
            if not item.get("super_over", False)
        ]

        def get_team_innings(team_id):

            return next(
                (
                    item for item in regular_innings
                    if item.get("team_id") == team_id
                ),
                {}
            )

        team1_innings = get_team_innings(team1.get("id"))
        team2_innings = get_team_innings(team2.get("id"))

        venue = match.get("venue") or {}

        winner_id = match.get("winner_id")

        winner_name = next(
            (
                team.get("name")
                for team in teams
                if team.get("id") == winner_id
            ),
            None
        )

        match_rows.append({

            "match_id": match.get("id"),
            "date": match.get("date"),
            "season": match.get("season"),
            "stage": match.get("stage"),

            "venue": venue.get("name"),
            "city": venue.get("city"),

            "team1": team1.get("name"),
            "team2": team2.get("name"),

            "team1_runs": team1_innings.get("runs"),
            "team1_wickets": team1_innings.get("wickets"),
            "team1_overs": team1_innings.get("overs"),

            "team2_runs": team2_innings.get("runs"),
            "team2_wickets": team2_innings.get("wickets"),
            "team2_overs": team2_innings.get("overs"),

            "winner": winner_name,
            "winner_id": winner_id,
            "result": match.get("result")

        })

    return pd.DataFrame(match_rows)


# --------------------------------------------------
# PROCESS TEAM DATA
# --------------------------------------------------

def process_teams(matches):

    team_records = {}

    for match in matches:

        for team in match.get("teams", []):

            team_id = team.get("id")

            if team_id:

                team_records[team_id] = {
                    "team_id": team_id,
                    "team_name": team.get("name")
                }

    return pd.DataFrame(list(team_records.values()))


# --------------------------------------------------
# PROCESS BATTING, BOWLING AND TEAM SCORES
# --------------------------------------------------

def process_scorecards(matches):

    batting_rows = []
    bowling_rows = []
    team_score_rows = []

    for match in matches:

        match_id = match.get("id")

        scorecard_file = SCORECARD_DIR / f"{match_id}.json"

        if not scorecard_file.exists():

            print(f"Missing scorecard: {match_id}")
            continue

        scorecard = load_json(scorecard_file)

        teams = match.get("teams", [])

        team_names = {
            team.get("id"): team.get("name")
            for team in teams
        }

        for innings_data in scorecard.get("data", []):

            batting_team_id = innings_data.get("team_id")

            batting_team = (
                innings_data.get("team")
                or team_names.get(batting_team_id)
            )

            bowling_team_id = next(
                (
                    team_id
                    for team_id in team_names
                    if team_id != batting_team_id
                ),
                None
            )

            bowling_team = team_names.get(bowling_team_id)

            innings_number = innings_data.get("innings")

            is_super_over = bool(
                innings_data.get("super_over", False)
            )

            total = innings_data.get("total") or {}

            # ----------------------------------
            # TEAM INNINGS SCORE
            # ----------------------------------

            team_score_rows.append({

                "match_id": match_id,
                "date": match.get("date"),
                "season": match.get("season"),

                "team": batting_team,
                "innings": innings_number,

                "runs": total.get("runs"),
                "wickets": total.get("wickets"),
                "overs": total.get("overs"),
                "balls": total.get("balls"),

                "is_super_over": is_super_over,
                "declared": innings_data.get("declared", False)

            })

            # ----------------------------------
            # BATTING RECORDS
            # ----------------------------------

            for player in innings_data.get("batting", []):

                dismissal = player.get("dismissal") or {}

                batting_rows.append({

                    "match_id": match_id,
                    "date": match.get("date"),
                    "innings": innings_number,

                    "team": batting_team,
                    "player_id": player.get("player_id"),
                    "player": player.get("name"),

                    "runs": player.get("runs"),
                    "balls": player.get("balls"),

                    "fours": player.get("fours"),
                    "sixes": player.get("sixes"),
                    "dots": player.get("dots"),

                    "strike_rate": player.get("strike_rate"),

                    "dismissal": dismissal.get("kind"),
                    "dismissal_text": dismissal.get("text"),

                    "not_out": player.get("not_out"),
                    "is_super_over": is_super_over

                })

            # ----------------------------------
            # BOWLING RECORDS
            # ----------------------------------

            for player in innings_data.get("bowling", []):

                bowling_rows.append({

                    "match_id": match_id,
                    "date": match.get("date"),
                    "innings": innings_number,

                    "team": bowling_team,
                    "opponent": batting_team,

                    "player_id": player.get("player_id"),
                    "player": player.get("name"),

                    "overs": player.get("overs"),
                    "balls": player.get("balls"),
                    "maidens": player.get("maidens"),

                    "runs": player.get("runs"),
                    "wickets": player.get("wickets"),

                    "dots": player.get("dots"),
                    "fours": player.get("fours"),
                    "sixes": player.get("sixes"),

                    "wides": player.get("wides"),
                    "noballs": player.get("noballs"),

                    "economy": player.get("economy"),

                    "is_super_over": is_super_over

                })

    return (
        pd.DataFrame(batting_rows),
        pd.DataFrame(bowling_rows),
        pd.DataFrame(team_score_rows)
    )


# --------------------------------------------------
# CALCULATE BASIC TEAM STATISTICS
# --------------------------------------------------

def calculate_team_stats(matches, team_scores_df):

    team_stats = {}

    # Exclude Super Over innings from regular team totals.
    regular_scores = team_scores_df[
        ~team_scores_df["is_super_over"].fillna(False)
    ]

    for match in matches:

        teams = match.get("teams", [])

        winner_id = match.get("winner_id")
        match_id = match.get("id")

        # Get this match's regular innings scores.
        match_scores = regular_scores[
            regular_scores["match_id"] == match_id
        ]

        for team in teams:

            team_id = team.get("id")
            team_name = team.get("name")

            if team_id not in team_stats:

                team_stats[team_id] = {

                    "team": team_name,

                    "matches_played": 0,
                    "wins": 0,
                    "losses": 0,
                    "no_results": 0,

                    "points": 0,

                    "runs_scored": 0,
                    "runs_conceded": 0,

                    "wickets_lost": 0,
                    "wickets_taken": 0

                }

            stats = team_stats[team_id]

            stats["matches_played"] += 1

            # Determine match result.
            if winner_id == team_id:

                stats["wins"] += 1
                stats["points"] += 2

            elif winner_id is not None:

                stats["losses"] += 1

            else:

                stats["no_results"] += 1
                stats["points"] += 1

            # Get this team's regular innings.
            own_scores = match_scores[
                match_scores["team"] == team_name
            ]

            # Get opponent's regular innings.
            opponent_scores = match_scores[
                match_scores["team"] != team_name
            ]

            stats["runs_scored"] += (
                own_scores["runs"].fillna(0).sum()
            )

            stats["wickets_lost"] += (
                own_scores["wickets"].fillna(0).sum()
            )

            stats["runs_conceded"] += (
                opponent_scores["runs"].fillna(0).sum()
            )

            stats["wickets_taken"] += (
                opponent_scores["wickets"].fillna(0).sum()
            )

    return pd.DataFrame(list(team_stats.values()))


# --------------------------------------------------
# MAIN EXECUTION
# --------------------------------------------------

def main():

    print("\nLOADING IPL MATCH DATA...")

    match_data = load_json(RAW_DIR / "matches.json")

    matches = match_data.get("data", [])

    print("Total matches loaded:", len(matches))


    # ----------------------------------------------
    # PROCESS MATCHES
    # ----------------------------------------------

    print("\nPROCESSING MATCH DATA...")

    matches_df = process_matches(matches)


    # ----------------------------------------------
    # PROCESS TEAMS
    # ----------------------------------------------

    print("\nPROCESSING TEAM DATA...")

    teams_df = process_teams(matches)


    # ----------------------------------------------
    # PROCESS SCORECARDS
    # ----------------------------------------------

    print("\nPROCESSING SCORECARDS...")

    batting_df, bowling_df, team_scores_df = (
        process_scorecards(matches)
    )


    # ----------------------------------------------
    # CALCULATE TEAM STATISTICS
    # ----------------------------------------------

    print("\nCALCULATING TEAM STATISTICS...")

    team_stats_df = calculate_team_stats(
        matches,
        team_scores_df
    )


    # ----------------------------------------------
    # SAVE PROCESSED CSV FILES
    # ----------------------------------------------

    matches_df.to_csv(
        PROCESSED_DIR / "matches.csv",
        index=False
    )

    teams_df.to_csv(
        PROCESSED_DIR / "teams.csv",
        index=False
    )

    batting_df.to_csv(
        PROCESSED_DIR / "batting.csv",
        index=False
    )

    bowling_df.to_csv(
        PROCESSED_DIR / "bowling.csv",
        index=False
    )

    team_scores_df.to_csv(
        PROCESSED_DIR / "team_scores.csv",
        index=False
    )

    team_stats_df.to_csv(
        PROCESSED_DIR / "team_stats.csv",
        index=False
    )


    # ----------------------------------------------
    # DISPLAY SUMMARY
    # ----------------------------------------------

    print("\n" + "=" * 50)
    print("IPL DATA PROCESSING COMPLETED")
    print("=" * 50)

    print("Matches:", len(matches_df))
    print("Teams:", len(teams_df))
    print("Batting records:", len(batting_df))
    print("Bowling records:", len(bowling_df))
    print("Team innings records:", len(team_scores_df))

    print(
        "Super Over innings:",
        team_scores_df["is_super_over"].sum()
    )

    print("\nGenerated files:")

    for file in sorted(PROCESSED_DIR.glob("*.csv")):
        print(file.name)

    print("\nOutput folder:")
    print(PROCESSED_DIR)

    print("=" * 50)


if __name__ == "__main__":
    main()
