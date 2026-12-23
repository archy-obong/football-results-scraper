"""Save Bundesliga fixtures and results from the free OpenLigaDB API to CSV."""
import argparse
import csv

import requests

API = "https://api.openligadb.de/getmatchdata/{league}/{season}"
FIELDS = ["date", "matchday", "home", "away", "home_goals", "away_goals"]


def fetch_matches(league, season):
    response = requests.get(API.format(league=league, season=season), timeout=30)
    response.raise_for_status()
    return response.json()


def to_row(match):
    # resultTypeID 2 is the final result; unplayed games have no score yet
    final = {}
    if match.get("matchIsFinished"):
        final = next((r for r in match.get("matchResults") or []
                      if r.get("resultTypeID") == 2), {})
    return {
        "date": match["matchDateTime"],
        "matchday": match["group"]["groupName"],
        "home": match["team1"]["teamName"],
        "away": match["team2"]["teamName"],
        "home_goals": final.get("pointsTeam1", ""),
        "away_goals": final.get("pointsTeam2", ""),
    }


def save_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--league", default="bl1", help="bl1, bl2, ...")
    parser.add_argument("--season", type=int, default=2026,
                        help="year the season started")
    parser.add_argument("--out", default="matches.csv")
    args = parser.parse_args()

    try:
        matches = fetch_matches(args.league, args.season)
    except requests.RequestException as error:
        raise SystemExit(f"Could not fetch data: {error}")
    if not matches:
        raise SystemExit("No matches found. Check the league and season.")

    save_csv([to_row(m) for m in matches], args.out)
    print(f"Saved {len(matches)} matches to {args.out}")


if __name__ == "__main__":
    main()
