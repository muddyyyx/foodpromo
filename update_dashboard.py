import json
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

DODGERS_TEAM_ID = 119
DODGERS_TEAM_NAME = "Los Angeles Dodgers"

# ESPN's LAFC team identifier
LAFC_TEAM_ID = "18966"
LAFC_TEAM_NAME = "LAFC"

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
        "notes": (
            "Free Jumbo Jack with purchase of a large drink. "
            "Usually valid the day after the qualifying Dodgers game."
        )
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
        "trigger_description": (
            "Dodgers turn a double play during a home game"
        ),
        "code": "DODGERS26",
        "free_item": True,
        "purchase_required": True,
        "notes": (
            "Double Char promotion when the Dodgers turn a double play "
            "during a home game. Usually requires a minimum purchase."
        )
    },
    {
        "team": "LAFC",
        "restaurant": "Ono Hawaiian BBQ",
        "food_deal": "$5.99 Chicken Plate Lunch",
        "trigger_type": "lafc_first_goal_first_half",
        "trigger_value": True,
        "trigger_description": (
            "LAFC scores the first goal during the first half of a home match"
        ),
        "code": "LAFCSCORES",
        "free_item": False,
        "purchase_required": True,
        "notes": (
            "Valid online the next business day for registered users at "
            "participating locations. Eligible choices include Hawaiian BBQ "
            "Chicken, Chicken Katsu, and Teriyaki Chicken. Limit one per order."
        )
    }
]


def fetch_json(url):
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0"
        }
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def format_api_date(date_obj):
    return date_obj.strftime("%Y-%m-%d")


# ---------------------------------------------------------
# Dodgers data
# ---------------------------------------------------------

def get_latest_dodgers_game():
    today = datetime.now()
    start_date = today - timedelta(days=7)

    start = format_api_date(start_date)
    end = format_api_date(today)

    schedule_url = (
        "https://statsapi.mlb.com/api/v1/schedule"
        "?sportId=1"
        f"&teamId={DODGERS_TEAM_ID}"
        f"&startDate={start}"
        f"&endDate={end}"
        "&hydrate=linescore"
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
    url = f"https://statsapi.mlb.com/api/v1.1/game/{game_pk}/feed/live"
    return fetch_json(url)


def get_dodgers_game_stats(game, game_feed):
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

    boxscore_teams = game_feed["liveData"]["boxscore"]["teams"]

    if dodgers_are_home:
        dodgers_boxscore = boxscore_teams["home"]
    else:
        dodgers_boxscore = boxscore_teams["away"]

    team_stats = dodgers_boxscore.get("teamStats", {})
    pitching_stats = team_stats.get("pitching", {})
    fielding_stats = team_stats.get("fielding", {})

    return {
        "dodgers_are_home": dodgers_are_home,
        "dodgers_won": dodgers_score > opponent_score,
        "strikeouts": int(pitching_stats.get("strikeOuts", 0)),
        "double_plays": int(fielding_stats.get("doublePlays", 0))
    }


# ---------------------------------------------------------
# LAFC data
# ---------------------------------------------------------

def get_latest_lafc_event():
    """
    Gets LAFC's most recent completed match from ESPN's scoreboard data.
    """

    today = datetime.now()
    start_date = today - timedelta(days=14)

    date_range = (
        f"{start_date.strftime('%Y%m%d')}-"
        f"{today.strftime('%Y%m%d')}"
    )

    url = (
        "https://site.api.espn.com/apis/site/v2/sports/"
        "soccer/usa.1/scoreboard"
        f"?dates={date_range}&limit=100"
    )

    data = fetch_json(url)
    completed_lafc_events = []

    for event in data.get("events", []):
        competition = event.get("competitions", [{}])[0]
        competitors = competition.get("competitors", [])

        lafc_is_playing = any(
            competitor.get("team", {}).get("id") == LAFC_TEAM_ID
            for competitor in competitors
        )

        completed = (
            event.get("status", {})
            .get("type", {})
            .get("completed", False)
        )

        if lafc_is_playing and completed:
            completed_lafc_events.append(event)

    if not completed_lafc_events:
        return None

    completed_lafc_events.sort(
        key=lambda event: event.get("date", "")
    )

    return completed_lafc_events[-1]


def get_lafc_match_details(event):
    """
    Loads scoring information for an LAFC match.
    """

    event_id = event["id"]

    url = (
        "https://site.api.espn.com/apis/site/v2/sports/"
        f"soccer/usa.1/summary?event={event_id}"
    )

    return fetch_json(url)


def get_goal_minute(play):
    """
    Attempts to turn a clock value such as 23' or 45'+2 into a number.
    """

    clock = play.get("clock", {})

    value = (
        clock.get("value")
        or clock.get("displayValue")
        or ""
    )

    try:
        return float(value)
    except (TypeError, ValueError):
        pass

    display_value = str(clock.get("displayValue", ""))

    # Examples:
    # 23'
    # 45'+2
    # 45+2
    cleaned = (
        display_value
        .replace("'", "")
        .replace('"', "")
        .strip()
    )

    if "+" in cleaned:
        main_minute = cleaned.split("+")[0]

        try:
            return float(main_minute)
        except ValueError:
            return None

    try:
        return float(cleaned)
    except ValueError:
        return None


def get_lafc_promo_stats(event, match_details):
    competition = event.get("competitions", [{}])[0]
    competitors = competition.get("competitors", [])

    lafc_competitor = None

    for competitor in competitors:
        team_id = competitor.get("team", {}).get("id")

        if team_id == LAFC_TEAM_ID:
            lafc_competitor = competitor
            break

    if lafc_competitor is None:
        return {
            "lafc_are_home": False,
            "lafc_scored_first": False,
            "first_goal_in_first_half": False,
            "lafc_first_goal_first_half": False
        }

    lafc_are_home = lafc_competitor.get("homeAway") == "home"

    goals = []

    for play in match_details.get("scoringPlays", []):
        is_goal = play.get("scoringPlay", False)

        # Some responses identify goals through the play type.
        play_type = (
            play.get("type", {})
            .get("text", "")
            .lower()
        )

        if not is_goal and "goal" not in play_type:
            continue

        team = play.get("team", {})
        team_id = str(team.get("id", ""))

        minute = get_goal_minute(play)

        goals.append({
            "team_id": team_id,
            "minute": minute
        })

    goals_with_minutes = [
        goal for goal in goals
        if goal["minute"] is not None
    ]

    goals_with_minutes.sort(key=lambda goal: goal["minute"])

    if not goals_with_minutes:
        return {
            "lafc_are_home": lafc_are_home,
            "lafc_scored_first": False,
            "first_goal_in_first_half": False,
            "lafc_first_goal_first_half": False
        }

    first_goal = goals_with_minutes[0]

    lafc_scored_first = first_goal["team_id"] == LAFC_TEAM_ID

    # A first-half stoppage-time goal may be reported as minute 45.
    first_goal_in_first_half = first_goal["minute"] <= 45

    return {
        "lafc_are_home": lafc_are_home,
        "lafc_scored_first": lafc_scored_first,
        "first_goal_in_first_half": first_goal_in_first_half,
        "lafc_first_goal_first_half": (
            lafc_are_home
            and lafc_scored_first
            and first_goal_in_first_half
        )
    }


# ---------------------------------------------------------
# Promo checking and HTML
# ---------------------------------------------------------

def check_promos(dodgers_stats, lafc_stats):
    checked_promos = []

    for promo in PROMOS:
        active = False
        trigger_type = promo["trigger_type"]

        if trigger_type == "home_win" and dodgers_stats:
            active = (
                dodgers_stats["dodgers_are_home"]
                and dodgers_stats["dodgers_won"]
            )

        elif trigger_type == "strikeouts" and dodgers_stats:
            active = (
                dodgers_stats["strikeouts"]
                >= promo["trigger_value"]
            )

        elif trigger_type == "home_double_play" and dodgers_stats:
            active = (
                dodgers_stats["dodgers_are_home"]
                and dodgers_stats["double_plays"] >= 1
            )

        elif (
            trigger_type == "lafc_first_goal_first_half"
            and lafc_stats
        ):
            active = lafc_stats["lafc_first_goal_first_half"]

        checked_promos.append({
            **promo,
            "active": active
        })

    return checked_promos


def yes_no(value):
    return "Yes" if value else "No"


def get_last_game_played_at(dodgers_game, lafc_event):
    """Return the newest completed game/match timestamp, if available."""
    timestamps = []

    if dodgers_game and dodgers_game.get("gameDate"):
        timestamps.append(dodgers_game["gameDate"])

    if lafc_event and lafc_event.get("date"):
        timestamps.append(lafc_event["date"])

    return max(timestamps) if timestamps else None


def is_game_stale(last_game_played_at, now=None):
    """Fail closed when no completed game has been seen for seven days."""
    if not last_game_played_at:
        return True

    try:
        played_at = datetime.fromisoformat(
            last_game_played_at.replace("Z", "+00:00")
        )

        if played_at.tzinfo is None:
            played_at = played_at.replace(tzinfo=timezone.utc)

        current_time = now or datetime.now(timezone.utc)
        if current_time.tzinfo is None:
            current_time = current_time.replace(tzinfo=timezone.utc)

        return current_time - played_at > timedelta(days=7)
    except (AttributeError, TypeError, ValueError):
        # Invalid or missing timestamps should never leave a coupon active.
        return True


def build_promo_items(promos, coupons_deactivated=False):
    html = ""

    for promo in promos:
        status = "ACTIVE" if promo["active"] else "NOT ACTIVE"
        active_class = "active-promo" if promo["active"] else "inactive-promo"

        # Never display a usable coupon when game data is stale.
        if coupons_deactivated:
            status = "COUPONS DEACTIVATED"
            active_class = "deactivated-promo"

        code = "Deactivated" if coupons_deactivated else promo["code"]

        html += f"""
        <div class="promo-list-item {active_class}">
            <div class="promo-status">{status}</div>

            <div class="promo-info">
                <div class="promo-team">{promo["team"]}</div>

                <h3>{promo["restaurant"]}</h3>

                <p>
                    <strong>Deal:</strong>
                    {promo["food_deal"]}
                </p>

                <p>
                    <strong>Trigger:</strong>
                    {promo["trigger_description"]}
                </p>

                <p>
                    <strong>Code:</strong>
                    <span class="promo-code">{code}</span>
                </p>

                <p>
                    <strong>Free Item:</strong>
                    {yes_no(promo["free_item"])}
                </p>

                <p>
                    <strong>Purchase Required:</strong>
                    {yes_no(promo["purchase_required"])}
                </p>

                <p>
                    <strong>Notes:</strong>
                    {promo["notes"]}
                </p>
            </div>
        </div>
        """

    return html


def generate_dashboard_html(
    checked_promos=None,
    error_message=None,
    last_game_played_at=None
):
    updated_at = datetime.now().strftime(
        "%A, %B %d, %Y at %I:%M %p"
    )

    if error_message:
        message_html = f"""
        <div class="dashboard-message error-message">
            <p>{error_message}</p>
        </div>
        """
    else:
        message_html = ""

    last_game_is_stale = is_game_stale(last_game_played_at)

    if last_game_is_stale:
        stale_message_html = """
        <div class="dashboard-message coupon-deactivated-message">
            <p><strong>Coupons are temporarily deactivated.</strong> No game has been played in the last seven days, so promotion codes will remain unavailable until fresh game results are received.</p>
        </div>
        """
    else:
        stale_message_html = ""

    promo_list_html = build_promo_items(
        checked_promos or [],
        coupons_deactivated=last_game_is_stale
    )

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">

    <meta
        http-equiv="refresh"
        content="300"
    >

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    >

    <link
        rel="stylesheet"
        href="static/styles.css"
    >

    <title>LA Food Promo Dashboard</title>
</head>

<body>
    <header class="dashboard-header">
        <h1>Deals Today</h1>

        <p class="last-updated">
            Last checked: {updated_at}
        </p>
    </header>

    <main class="dashboard-section">
        {message_html}
        {stale_message_html}

        <div id="promo-list">
            {promo_list_html}
        </div>
    </main>
</body>
</html>
"""

    OUTPUT_HTML.write_text(html, encoding="utf-8")


# ---------------------------------------------------------
# Main program
# ---------------------------------------------------------

def main():
    dodgers_stats = None
    lafc_stats = None
    errors = []
    latest_dodgers_game = None
    latest_lafc_event = None

    # Get the latest Dodgers result.
    try:
        latest_dodgers_game = get_latest_dodgers_game()

        if latest_dodgers_game:
            game_feed = get_game_feed(
                latest_dodgers_game["gamePk"]
            )

            dodgers_stats = get_dodgers_game_stats(
                latest_dodgers_game,
                game_feed
            )

    except Exception as error:
        errors.append(f"Dodgers data error: {error}")
        print(f"Dodgers data error: {error}")

    # Get the latest LAFC result.
    try:
        latest_lafc_event = get_latest_lafc_event()

        if latest_lafc_event:
            match_details = get_lafc_match_details(
                latest_lafc_event
            )

            lafc_stats = get_lafc_promo_stats(
                latest_lafc_event,
                match_details
            )

    except Exception as error:
        errors.append(f"LAFC data error: {error}")
        print(f"LAFC data error: {error}")

    checked_promos = check_promos(
        dodgers_stats,
        lafc_stats
    )

    error_message = None

    if dodgers_stats is None and lafc_stats is None:
        error_message = (
            "Game information could not be loaded. "
            "The promotion details are still shown below."
        )

    generate_dashboard_html(
        checked_promos=checked_promos,
        error_message=error_message,
        last_game_played_at=get_last_game_played_at(
            latest_dodgers_game,
            latest_lafc_event
        )
    )

    print("Dashboard updated successfully.")

    for promo in checked_promos:
        print(
            f'{promo["restaurant"]}: '
            f'{"ACTIVE" if promo["active"] else "NOT ACTIVE"}'
        )


if __name__ == "__main__":
    main()
