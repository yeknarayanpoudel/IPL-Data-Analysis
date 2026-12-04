import time
import json
import os
import requests

from pathlib import Path
from dotenv import load_dotenv


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("OPENCRICKET_API_KEY")

BASE_URL = "https://opencricketapi.com/v1"

IPL_COMPETITION_ID = "comp_indian-premier-league"


# ==========================================
# FETCH ALL IPL MATCHES
# ==========================================

def get_matches(season="2026"):
    """Fetch all available IPL matches using cursor pagination."""

    if not API_KEY:
        raise ValueError("API key not found. Check your .env file.")

    url = f"{BASE_URL}/matches"

    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }

    params = {
        "competition": IPL_COMPETITION_ID,
        "season": season,
        "limit": 100
    }

    all_matches = []
    first_meta = {}
    page = 1

    try:
        while True:

            response = requests.get(
                url,
                headers=headers,
                params=params,
                timeout=20
            )

            response.raise_for_status()

            result = response.json()

            page_matches = result.get("data", [])
            meta = result.get("meta", {})

            if page == 1:
                first_meta = meta.copy()

            all_matches.extend(page_matches)

            print(
                f"Page {page}: {len(page_matches)} matches received"
            )

            cursor = meta.get("next_cursor")

            if not cursor:
                break

            params["cursor"] = cursor
            page += 1

        first_meta["count"] = len(all_matches)
        first_meta["next_cursor"] = None

        return {
            "data": all_matches,
            "meta": first_meta
        }

    except requests.exceptions.RequestException as error:

        print(f"API request failed: {error}")
        return None


# ==========================================
# FETCH ONE MATCH SCORECARD
# ==========================================

def get_scorecard(match_id):
    """Fetch the scorecard of an individual IPL match."""

    if not API_KEY:
        raise ValueError("API key not found.")

    url = f"{BASE_URL}/matches/{match_id}/scorecard"

    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }

    try:

        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.HTTPError as error:

        response = error.response

        print(f"Scorecard request failed for {match_id}: {error}")

        if response is not None:
         print("Response body:", response.text)
         print("Retry-After:", response.headers.get("Retry-After"))

        return None

    except requests.exceptions.RequestException as error:

        print(f"Scorecard request failed for {match_id}: {error}")
        return None


# ==========================================
# FETCH AND SAVE ALL SCORECARDS
# ==========================================

def get_all_scorecards(matches, season="2026"):
    """Fetch and save scorecards for all IPL matches."""

    scorecard_dir = (
        PROJECT_ROOT
        / "data"
        / "raw"
        / str(season)
        / "scorecards"
    )

    scorecard_dir.mkdir(parents=True, exist_ok=True)

    match_list = matches.get("data", [])

    successful = 0
    failed = 0
    skipped = 0

    print("\nDOWNLOADING IPL SCORECARDS...")

    for index, match in enumerate(match_list, start=1):

        match_id = match["id"]

        output_file = scorecard_dir / f"{match_id}.json"

        # Skip already downloaded scorecards
        if output_file.exists():

            print(
                f"[{index}/{len(match_list)}] "
                f"Already saved: {match_id}"
            )

            successful += 1
            skipped += 1
            continue

        print(
            f"[{index}/{len(match_list)}] "
            f"Fetching: {match_id}"
        )

        time.sleep(7)
        scorecard = get_scorecard(match_id)

        if scorecard and scorecard.get("data"):

            try:

                with open(
                    output_file,
                    "w",
                    encoding="utf-8"
                ) as file:

                    json.dump(
                        scorecard,
                        file,
                        indent=4,
                        ensure_ascii=False
                    )

                successful += 1

            except OSError as error:

                failed += 1
                print(f"File saving failed: {error}")

        else:

            failed += 1
            print(f"Failed to fetch scorecard: {match_id}")

    print("\n" + "=" * 45)
    print("SCORECARD DOWNLOAD SUMMARY")
    print("=" * 45)

    print("Total matches:", len(match_list))
    print("Successfully saved:", successful)
    print("Already downloaded:", skipped)
    print("Failed:", failed)

    print("\nScorecard folder:")
    print(scorecard_dir)

    print("=" * 45)

    return {
        "total": len(match_list),
        "successful": successful,
        "skipped": skipped,
        "failed": failed
    }


# ==========================================
# SAVE RAW MATCH DATA
# ==========================================

def save_raw_data(data, season):
    """Save the original API response as a JSON file."""

    output_dir = (
        PROJECT_ROOT
        / "data"
        / "raw"
        / str(season)
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "matches.json"

    with open(
        output_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nData saved successfully: {output_file}")


# ==========================================
# INSPECT FIRST SAVED SCORECARD
# ==========================================

def inspect_first_scorecard(matches, season="2026"):
    """Inspect batting and bowling structure of the first saved scorecard."""

    match_list = matches.get("data", [])

    if not match_list:
        return

    first_match = match_list[0]

    match_id = first_match["id"]

    scorecard_file = (
        PROJECT_ROOT
        / "data"
        / "raw"
        / str(season)
        / "scorecards"
        / f"{match_id}.json"
    )

    if not scorecard_file.exists():

        print("\nFirst match scorecard was not saved.")
        return

    with open(
        scorecard_file,
        "r",
        encoding="utf-8"
    ) as file:

        scorecard = json.load(file)

    print("\n" + "=" * 45)
    print("FIRST MATCH SCORECARD INSPECTION")
    print("=" * 45)

    print("Match:", match_id)

    for innings_data in scorecard.get("data", []):

        print("\nTeam:", innings_data.get("team"))

        print(
            "Available fields:",
            list(innings_data.keys())
        )

        print("\nBatting sample:")

        if innings_data.get("batting"):
            print(innings_data["batting"][0])

        print("\nBowling sample:")

        if innings_data.get("bowling"):
            print(innings_data["bowling"][0])

        print("\nExtras:")
        print(innings_data.get("extras"))

        print("\nFall of wickets:")
        print(innings_data.get("fall_of_wickets"))


# ==========================================
# MAIN EXECUTION
# ==========================================

if __name__ == "__main__":

    season = "2026"

    print("\nFETCHING IPL MATCH DATA...")

    # Step 1: Fetch all matches
    matches = get_matches(season)

    if matches:

        match_list = matches.get("data", [])

        print("\nIPL API CONNECTION SUCCESSFUL!")
        print("Season:", season)
        print("Total matches returned:", len(match_list))

        # Step 2: Save raw match data
        save_raw_data(matches, season)

        if match_list:

            # Step 3: Fetch and save all scorecards
            summary = get_all_scorecards(matches, season)

            # Step 4: Inspect first saved scorecard
            inspect_first_scorecard(matches, season)

            print("\nIPL DATA COLLECTION COMPLETED.")

        else:

            print("No matches found for this season.")

    else:

        print("No match data received.")
