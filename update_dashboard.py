import json
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

DODGERS_TEAM_ID = 119
DODGERS_TEAM_NAME = "Los Angeles Dodgers"

BASE_DIR = Path(__file__).parent
OUTPUT_HTML = BASE_DIR / "dashboard.html"


PROMOS = [
    {
        "team": "Los Angeles Dodgers",
        "restaurant": "Jack in the Box",
        "food_deal": "Free Jumbo Jack",
        "trigger_type": "strikeouts",
        "trigger_value": 7,
        "trigger_description": "Dodgers pitchers record 7 or more strikeouts",
        "code": "GODODGERS26",
        "free_item": True,
        "purchase_required": True,
        "notes": "Free Jumbo Jack with purchase of a large drink. Usually valid the day after the qualifying Dodgers game."
    },
    {
        "team": "Los Angeles Dodgers",
        "restaurant": "Panda Express",
        "food_deal": "$7 Panda Plate",
        "trigger_type": "home_win",
        "trigger_value": True,
        "trigger_description": "Dodgers win a home game",
        "code": "DODGERSWIN",
        "free_item": False,
        "purchase_required": True,
        "notes": "Discounted Panda Express plate after a Dodgers home win."
    },
    {
        "team": "Los Angeles Dodgers",
        "restaurant": "The Habit Burger Grill",
        "food_deal": "Double Char",
        "trigger_type": "home_double_play",
        "trigger_value": True,
        "trigger_description": "Dodgers turn a double play at a home game",
        "code": "DODGERS26",
        "free_item": True,
        "purchase_required": True,
        "notes": "Double Char promo when Dodgers turn a double play at a home game. Usually requires a minimum purchase."
    }
]


def fetch_json(url):
    with urllib.request.urlopen(url, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def format_api_date(date_obj):
    return date_obj.strftime("%Y-%m-%d")


def format_display_date(date_string):
    date_obj = datetime.fromisoformat(date_string.replace("Z", "+00:00"))
    return date_obj.strftime("%A, %B %d, %Y")


def get_latest_dodgers_game():
    today = datetime.now()
    start_date = today - timedelta(days=7)

    start = format_api_date(start_date)
    end = format_api_date(today)

    schedule_url = (
        "https://statsapi.mlb.com/api/v1/schedule"
        f"?sportId=1"
        f"&teamId={DODGERS_TEAM_ID}"
        f"&startDate={start}"
        f"&endDate={end}"
        f"&hydrate=linescore"
    )

    data = fetch_json(schedule_url)

    completed_games = []

    for date_entry in data.get("dates", []):
        for game in date_entry.get("games", []):
            status = game.get("status", {}).get("detailedState")

            if status == "Final":
                completed_games.append(game)

    if not completed_games:
        return None

    return completed_games[-1]


def get_game_feed(game_pk):
    feed_url = f"https://statsapi.mlb.com/api/v1.1/game/{game_pk}/feed/live"
    return fetch_json(feed_url)


def get_dodgers_game_stats(game, game_feed):
    game_date = format_display_date(game["gameDate"])

    home_team = game["teams"]["home"]["team"]["name"]
    away_team = game["teams"]["away"]["team"]["name"]

    home_score = game["teams"]["home"].get("score", 0)
    away_score = game["teams"]["away"].get("score", 0)

    dodgers_are_home = home_team == DODGERS_TEAM_NAME

    if dodgers_are_home:
        dodgers_score = home_score
        opponent_score = away_score
    else:
        dodgers_score = away_score
        opponent_score = home_score

    dodgers_won = dodgers_score > opponent_score

    boxscore_teams = game_feed["liveData"]["boxscore"]["teams"]

    if dodgers_are_home:
        dodgers_boxscore = boxscore_teams["home"]
    else:
        dodgers_boxscore = boxscore_teams["away"]

    pitching_stats = dodgers_boxscore.get("teamStats", {}).get("pitching", {})
    fielding_stats = dodgers_boxscore.get("teamStats", {}).get("fielding", {})

    strikeouts = int(pitching_stats.get("strikeOuts", 0))
    double_plays = int(fielding_stats.get("doublePlays", 0))

    return {
        "game_date": game_date,
        "home_team": home_team,
        "away_team": away_team,
        "home_score": home_score,
        "away_score": away_score,
        "dodgers_are_home": dodgers_are_home,
        "dodgers_won": dodgers_won,
        "dodgers_score": dodgers_score,
        "opponent_score": opponent_score,
        "strikeouts": strikeouts,
        "double_plays": double_plays,
        "game_pk": game["gamePk"]
    }


def check_promos(stats):
    checked_promos = []

    for promo in PROMOS:
        active = False

        if promo["trigger_type"] == "home_win":
            active = stats["dodgers_are_home"] and stats["dodgers_won"]

        elif promo["trigger_type"] == "strikeouts":
            active = stats["strikeouts"] >= promo["trigger_value"]

        elif promo["trigger_type"] == "home_double_play":
            active = stats["dodgers_are_home"] and stats["double_plays"] >= 1

        checked_promos.append({
            **promo,
            "active": active
        })

    return checked_promos


def yes_no(value):
    return "Yes" if value else "No"


def build_promo_items(promos):
    html = ""

    for promo in promos:
        status = "ACTIVE" if promo["active"] else "NOT ACTIVE"
        active_class = "active-promo" if promo["active"] else "inactive-promo"

        html += f"""
        <div class="promo-list-item {active_class}">
            <div class="promo-status">{status}</div>

            <div class="promo-info">
                <h3>{promo["restaurant"]}</h3>
                <p><strong>Deal:</strong> {promo["food_deal"]}</p>
                <p><strong>Trigger:</strong> {promo["trigger_description"]}</p>
                <p><strong>Code:</strong> {promo["code"]}</p>
                <p><strong>Free Item:</strong> {yes_no(promo["free_item"])}</p>
                <p><strong>Purchase Required:</strong> {yes_no(promo["purchase_required"])}</p>
                <p><strong>Notes:</strong> {promo["notes"]}</p>
            </div>
        </div>
        """

    return html


def generate_dashboard_html(stats=None, checked_promos=None, error_message=None):
    updated_at = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")

    if error_message:
        game_card_html = f"""
        <div class="latest-game-card">
            <h3>Latest Dodgers Game</h3>
            <p>{error_message}</p>
            <p><strong>Last Updated:</strong> {updated_at}</p>
        </div>
        """

        promo_list_html = "<p>No promo data available.</p>"

    elif stats is None:
        game_card_html = f"""
        <div class="latest-game-card">
            <h3>Latest Dodgers Game</h3>
            <p>No completed Dodgers game found in the last 7 days.</p>
            <p><strong>Last Updated:</strong> {updated_at}</p>
        </div>
        """

        promo_list_html = "<p>No promo data available.</p>"

    else:
        game_card_html = f"""
        <div class="latest-game-card">
            <h3>Latest Dodgers Game</h3>

            <div class="game-card-grid">
                <p><strong>Date:</strong> {stats["game_date"]}</p>
                <p><strong>Score:</strong> {stats["away_team"]} {stats["away_score"]} - {stats["home_team"]} {stats["home_score"]}</p>
                <p><strong>Home Game:</strong> {yes_no(stats["dodgers_are_home"])}</p>
                <p><strong>Dodgers Won:</strong> {yes_no(stats["dodgers_won"])}</p>
                <p><strong>Pitching Strikeouts:</strong> {stats["strikeouts"]}</p>
                <p><strong>Double Plays:</strong> {stats["double_plays"]}</p>
                <p><strong>Last Updated:</strong> {updated_at}</p>
            </div>
        </div>
        """

        promo_list_html = build_promo_items(checked_promos)

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="300">
    <link rel="stylesheet" href="static/styles.css">
    <title>LA Food Promo Dashboard</title>
</head>
<body>

    <h1>Deals Today</h1>

    <section class="dashboard-section">
        <h2>Dodgers Promos</h2>

        {game_card_html}

        <h2>Available Promos</h2>

        <div id="promo-list">
            {promo_list_html}
        </div>
    </section>

</body>
</html>
"""

    OUTPUT_HTML.write_text(html, encoding="utf-8")


def main():
    try:
        latest_game = get_latest_dodgers_game()

        if latest_game is None:
            generate_dashboard_html()
            print("No completed Dodgers game found. Dashboard updated.")
            return

        game_feed = get_game_feed(latest_game["gamePk"])
        stats = get_dodgers_game_stats(latest_game, game_feed)
        checked_promos = check_promos(stats)

        generate_dashboard_html(stats, checked_promos)
        print("Dashboard updated successfully.")

    except Exception as error:
        generate_dashboard_html(error_message="Could not load Dodgers game data.")
        print(f"Error updating dashboard: {error}")


if __name__ == "__main__":
    main()