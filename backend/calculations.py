
import pandas as pd
from pathlib import Path


# ==================================================
# PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

SEASON = "2026"

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / SEASON


# ==================================================
# LOAD DATA
# ==================================================

def load_data(filename):

    file_path = PROCESSED_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    return pd.read_csv(file_path)


def load_all_data():

    return {
        "matches": load_data("matches.csv"),
        "teams": load_data("teams.csv"),
        "batting": load_data("batting.csv"),
        "bowling": load_data("bowling.csv"),
        "team_scores": load_data("team_scores.csv"),
        "team_stats": load_data("team_stats.csv")
    }


def regular_records(df):

    if "is_super_over" in df.columns:
        return df[
            ~df["is_super_over"].fillna(False).astype(bool)
        ].copy()

    return df.copy()


# ==================================================
# BATTING CALCULATIONS
# ==================================================

def calculate_batting_stats(batting_df):

    df = regular_records(batting_df)

    numeric_columns = [
        "runs", "balls", "fours", "sixes", "dots"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce").fillna(0)

    df["not_out"] = (
        df["not_out"]
        .fillna(False)
        .astype(str)
        .str.lower()
        .eq("true")
    )

    stats = df.groupby(
        ["player_id", "player", "team"],
        dropna=False
    ).agg(
        innings=("match_id", "count"),
        runs=("runs", "sum"),
        balls=("balls", "sum"),
        fours=("fours", "sum"),
        sixes=("sixes", "sum"),
        dots=("dots", "sum"),
        not_outs=("not_out", "sum")
    ).reset_index()

    # A player is dismissed when not_out is False.
    stats["dismissals"] = (
        stats["innings"] - stats["not_outs"]
    )

    stats["average"] = (
        stats["runs"] / stats["dismissals"].replace(0, pd.NA)
    )

    stats["strike_rate"] = (
        stats["runs"] * 100 / stats["balls"].replace(0, pd.NA)
    )

    stats["boundaries"] = stats["fours"] + stats["sixes"]

    # Highest individual score.
    highest_scores = df.groupby(
        ["player_id", "player", "team"],
        dropna=False
    )["runs"].max().reset_index(name="highest_score")

    # Half-centuries and centuries.
    df["fifty"] = (
        (df["runs"] >= 50) & (df["runs"] < 100)
    )

    df["century"] = df["runs"] >= 100

    milestones = df.groupby(
        ["player_id", "player", "team"],
        dropna=False
    ).agg(
        fifties=("fifty", "sum"),
        centuries=("century", "sum")
    ).reset_index()

    stats = stats.merge(
        highest_scores,
        on=["player_id", "player", "team"]
    )

    stats = stats.merge(
        milestones,
        on=["player_id", "player", "team"]
    )

    return stats.sort_values(
        by="runs",
        ascending=False
    ).reset_index(drop=True)


# ==================================================
# BOWLING CALCULATIONS
# ==================================================

def calculate_bowling_stats(bowling_df):

    df = regular_records(bowling_df)

    numeric_columns = [
        "balls", "maidens", "runs", "wickets",
        "dots", "fours", "sixes", "wides", "noballs"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        ).fillna(0)

    stats = df.groupby(
        ["player_id", "player", "team"],
        dropna=False
    ).agg(
        innings=("match_id", "count"),
        balls=("balls", "sum"),
        maidens=("maidens", "sum"),
        runs_conceded=("runs", "sum"),
        wickets=("wickets", "sum"),
        dots=("dots", "sum"),
        fours=("fours", "sum"),
        sixes=("sixes", "sum"),
        wides=("wides", "sum"),
        noballs=("noballs", "sum")
    ).reset_index()

    # Legal balls are used for bowling calculations.
    stats["overs"] = stats["balls"] // 6 + (
        stats["balls"] % 6
    ) / 10

    stats["economy"] = (
        stats["runs_conceded"] * 6
        / stats["balls"].replace(0, pd.NA)
    )

    stats["average"] = (
        stats["runs_conceded"]
        / stats["wickets"].replace(0, pd.NA)
    )

    stats["strike_rate"] = (
        stats["balls"]
        / stats["wickets"].replace(0, pd.NA)
    )

    # Best bowling figures in a single innings.
    best_figures = df.groupby(
        ["player_id", "player", "team"],
        dropna=False
    ).apply(
        lambda group: pd.Series({
            "best_wickets": group["wickets"].max(),
            "best_runs": (
                group.loc[
                    group["wickets"].idxmax(), "runs"
                ]
                if len(group) else 0
            )
        }),
        include_groups=False
    ).reset_index()

    # Four-wicket and five-wicket hauls.
    df["four_wickets"] = df["wickets"] >= 4
    df["five_wickets"] = df["wickets"] >= 5

    hauls = df.groupby(
        ["player_id", "player", "team"],
        dropna=False
    ).agg(
        four_wicket_hauls=("four_wickets", "sum"),
        five_wicket_hauls=("five_wickets", "sum")
    ).reset_index()

    stats = stats.merge(
        best_figures,
        on=["player_id", "player", "team"]
    )

    stats = stats.merge(
        hauls,
        on=["player_id", "player", "team"]
    )

    return stats.sort_values(
        by=["wickets", "economy"],
        ascending=[False, True]
    ).reset_index(drop=True)


# ==================================================
# PLAYER RANKINGS
# ==================================================

def get_top_run_scorers(batting_stats, limit=10):

    return batting_stats.nlargest(
        limit, "runs"
    ).reset_index(drop=True)


def get_top_wicket_takers(bowling_stats, limit=10):

    return bowling_stats.nlargest(
        limit, "wickets"
    ).reset_index(drop=True)


def get_top_strike_rates(
    batting_stats,
    minimum_balls=60,
    limit=10
):

    eligible = batting_stats[
        batting_stats["balls"] >= minimum_balls
    ]

    return eligible.nlargest(
        limit, "strike_rate"
    ).reset_index(drop=True)


def get_best_economy(
    bowling_stats,
    minimum_balls=60,
    limit=10
):

    eligible = bowling_stats[
        bowling_stats["balls"] >= minimum_balls
    ]

    return eligible.nsmallest(
        limit, "economy"
    ).reset_index(drop=True)


# ==================================================
# TEAM STANDINGS
# ==================================================

def calculate_team_standings(
    matches_df,
    team_scores_df,
    team_stats_df
):

    # Start with the basic match statistics.
    standings = team_stats_df.copy()

    regular_scores = regular_records(team_scores_df)

    # Map team names to their regular innings scores.
    score_totals = {}

    for team in standings["team"]:

        team_scores = regular_scores[
            regular_scores["team"] == team
        ]

        runs_scored = pd.to_numeric(
            team_scores["runs"], errors="coerce"
        ).fillna(0).sum()

        runs_conceded = 0

        for _, match in matches_df.iterrows():

            if team not in [match["team1"], match["team2"]]:
                continue

            opponent = (
                match["team2"]
                if match["team1"] == team
                else match["team1"]
            )

            opponent_scores = regular_scores[
                (regular_scores["match_id"] == match["match_id"])
                & (regular_scores["team"] == opponent)
            ]

            runs_conceded += pd.to_numeric(
                opponent_scores["runs"], errors="coerce"
            ).fillna(0).sum()

        score_totals[team] = {
            "runs_scored": runs_scored,
            "runs_conceded": runs_conceded
        }

    # Calculate overs from legal balls.
    # For NRR, an all-out innings is counted as the full
    # allocated overs, rather than the actual balls used.
    def innings_balls(row):

        balls = pd.to_numeric(
            row.get("balls"), errors="coerce"
        )

        if pd.notna(balls) and balls > 0:
            return int(balls)

        overs = str(row.get("overs", "0"))

        try:
            whole, decimal = overs.split(".")
            return int(whole) * 6 + int(decimal)
        except ValueError:
            return int(float(overs) * 6)

    # Store each team's runs and overs for NRR.
    nrr_data = {}

    for team in standings["team"]:

        nrr_data[team] = {
            "runs_scored": 0,
            "balls_faced": 0,
            "runs_conceded": 0,
            "balls_bowled": 0
        }

    for _, match in matches_df.iterrows():

    # Exclude no-result matches from NRR.
        if pd.isna(match["winner_id"]):
            continue

        team1 = match["team1"]
        team2 = match["team2"]

        if pd.isna(team1) or pd.isna(team2):
            continue

        match_id = match["match_id"]

        scores = regular_scores[
            regular_scores["match_id"] == match_id
        ]

        for team, opponent in [
            (team1, team2),
            (team2, team1)
        ]:

            own = scores[scores["team"] == team]
            opposition = scores[scores["team"] == opponent]

            for _, innings in own.iterrows():

                runs = pd.to_numeric(
                    innings["runs"], errors="coerce"
                )

                balls = innings_balls(innings)

                nrr_data[team]["runs_scored"] += (
                    0 if pd.isna(runs) else runs
                )

                # All-out innings use the full 20-over quota.
                wickets = pd.to_numeric(
                    innings["wickets"], errors="coerce"
                )

                if pd.notna(wickets) and wickets >= 10:
                    balls = max(balls, 120)

                nrr_data[team]["balls_faced"] += balls

            for _, innings in opposition.iterrows():

                runs = pd.to_numeric(
                    innings["runs"], errors="coerce"
                )

                balls = innings_balls(innings)

                nrr_data[team]["runs_conceded"] += (
                    0 if pd.isna(runs) else runs
                )

                wickets = pd.to_numeric(
                    innings["wickets"], errors="coerce"
                )

                if pd.notna(wickets) and wickets >= 10:
                    balls = max(balls, 120)

                nrr_data[team]["balls_bowled"] += balls

    standings["net_run_rate"] = standings["team"].apply(
        lambda team: (
            (
                nrr_data[team]["runs_scored"]
                / nrr_data[team]["balls_faced"]
            ) * 6
            -
            (
                nrr_data[team]["runs_conceded"]
                / nrr_data[team]["balls_bowled"]
            ) * 6
        )
        if (
            nrr_data[team]["balls_faced"] > 0
            and nrr_data[team]["balls_bowled"] > 0
        )
        else 0
    )

    standings["net_run_rate"] = standings[
        "net_run_rate"
    ].round(3)

    standings = standings.sort_values(
        by=["points", "net_run_rate", "wins"],
        ascending=[False, False, False]
    ).reset_index(drop=True)

    standings.insert(
        0,
        "position",
        range(1, len(standings) + 1)
    )

    return standings


# ==================================================
# MAIN EXECUTION
# ==================================================

def main():

    print("\nLOADING PROCESSED IPL DATA...")

    data = load_all_data()

    batting_df = data["batting"]
    bowling_df = data["bowling"]

    print("Data loaded successfully.")

    # ----------------------------------------------
    # BATTING
    # ----------------------------------------------

    print("\nCALCULATING BATTING STATISTICS...")

    batting_stats = calculate_batting_stats(
        batting_df
    )

    batting_stats.to_csv(
        PROCESSED_DIR / "batting_stats.csv",
        index=False
    )

    # ----------------------------------------------
    # BOWLING
    # ----------------------------------------------

    print("\nCALCULATING BOWLING STATISTICS...")

    bowling_stats = calculate_bowling_stats(
        bowling_df
    )

    bowling_stats.to_csv(
        PROCESSED_DIR / "bowling_stats.csv",
        index=False
    )

    # ----------------------------------------------
    # PLAYER RANKINGS
    # ----------------------------------------------

    print("\nGENERATING PLAYER RANKINGS...")

    top_runs = get_top_run_scorers(
        batting_stats
    )

    top_wickets = get_top_wicket_takers(
        bowling_stats
    )

    top_runs.to_csv(
        PROCESSED_DIR / "top_run_scorers.csv",
        index=False
    )

    top_wickets.to_csv(
        PROCESSED_DIR / "top_wicket_takers.csv",
        index=False
    )

    # ----------------------------------------------
    # TEAM STANDINGS
    # ----------------------------------------------

    print("\nCALCULATING TEAM STANDINGS...")

    standings = calculate_team_standings(
        data["matches"],
        data["team_scores"],
        data["team_stats"]
    )

    standings.to_csv(
        PROCESSED_DIR / "points_table.csv",
        index=False
    )

    # ----------------------------------------------
    # SUMMARY
    # ----------------------------------------------

    print("\n" + "=" * 50)
    print("IPL CALCULATIONS COMPLETED")
    print("=" * 50)

    print("Players with batting records:", len(batting_stats))
    print("Players with bowling records:", len(bowling_stats))

    print("\nTOP 5 RUN SCORERS")

    print(
        top_runs[
            ["player", "team", "runs", "average", "strike_rate"]
        ].head().to_string(index=False)
    )

    print("\nTOP 5 WICKET TAKERS")

    print(
        top_wickets[
            ["player", "team", "wickets", "economy", "average"]
        ].head().to_string(index=False)
    )

    print("\nPOINTS TABLE")

    print(
        standings[
            ["position", "team", "matches_played",
             "wins", "losses", "no_results",
             "points", "net_run_rate"]
        ].to_string(index=False)
    )

    print("\nGenerated calculation files:")

    for filename in [
        "batting_stats.csv",
        "bowling_stats.csv",
        "top_run_scorers.csv",
        "top_wicket_takers.csv",
        "points_table.csv"
    ]:
        print(filename)

    print("\nOutput folder:")
    print(PROCESSED_DIR)

    print("=" * 50)


if __name__ == "__main__":
    main()
