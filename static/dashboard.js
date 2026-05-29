// ===============================
// LA Food Promo Dashboard
// Hardcoded promos + MLB API check
// ===============================

const DODGERS_TEAM_ID = 119;
const DODGERS_TEAM_NAME = "Los Angeles Dodgers";

const promos = {
    deals: {
        "Los Angeles Dodgers": [
            {
                team: "Los Angeles Dodgers",
                restaurant: "Jack in the Box",
                food_deal: "Free Jumbo Jack",
                trigger_type: "strikeouts",
                trigger_value: 7,
                trigger_description: "Dodgers pitchers record 7 or more strikeouts",
                code: "GODODGERS26",
                free_item: true,
                purchase_required: true,
                notes: "Free Jumbo Jack with purchase of a large drink. Usually valid the day after the qualifying Dodgers game."
            },
            {
                team: "Los Angeles Dodgers",
                restaurant: "Panda Express",
                food_deal: "$7 Panda Plate",
                trigger_type: "home_win",
                trigger_value: true,
                trigger_description: "Dodgers win a home game",
                code: "DODGERSWIN",
                free_item: false,
                purchase_required: true,
                notes: "Discounted Panda Express plate after a Dodgers home win."
            },
            {
                team: "Los Angeles Dodgers",
                restaurant: "The Habit Burger Grill",
                food_deal: "Double Char",
                trigger_type: "home_double_play",
                trigger_value: true,
                trigger_description: "Dodgers turn a double play at a home game",
                code: "DODGERS26",
                free_item: true,
                purchase_required: true,
                notes: "Double Char promo when Dodgers turn a double play at a home game. Usually requires a minimum purchase."
            }
        ]
    }
};


// ===============================
// Helper functions
// ===============================

function formatDate(date) {
    return date.toISOString().split("T")[0];
}

function formatDisplayDate(dateString) {
    const date = new Date(dateString);

    return date.toLocaleDateString("en-US", {
        weekday: "long",
        year: "numeric",
        month: "long",
        day: "numeric"
    });
}


// ===============================
// Step 1: Get latest completed Dodgers game
// ===============================

async function getLatestDodgersGame() {
    const today = new Date();

    const startDate = new Date();
    startDate.setDate(today.getDate() - 7);

    const start = formatDate(startDate);
    const end = formatDate(today);

    const scheduleUrl =
        `https://statsapi.mlb.com/api/v1/schedule?sportId=1&teamId=${DODGERS_TEAM_ID}&startDate=${start}&endDate=${end}&hydrate=linescore`;

    const response = await fetch(scheduleUrl);

    if (!response.ok) {
        throw new Error("Could not load Dodgers schedule from MLB API.");
    }

    const data = await response.json();

    let completedGames = [];

    data.dates.forEach(dateEntry => {
        dateEntry.games.forEach(game => {
            const status = game.status?.detailedState;

            if (status === "Final") {
                completedGames.push(game);
            }
        });
    });

    if (completedGames.length === 0) {
        return null;
    }

    return completedGames[completedGames.length - 1];
}


// ===============================
// Step 2: Get detailed game feed
// This gives us boxscore-style stats.
// ===============================

async function getGameFeed(gamePk) {
    const feedUrl = `https://statsapi.mlb.com/api/v1.1/game/${gamePk}/feed/live`;

    const response = await fetch(feedUrl);

    if (!response.ok) {
        throw new Error("Could not load game feed from MLB API.");
    }

    return await response.json();
}


// ===============================
// Step 3: Pull Dodgers stats from game
// ===============================

function getDodgersGameStats(game, gameFeed) {
    const gameDate = formatDisplayDate(game.gameDate);

    const homeTeam = game.teams.home.team.name;
    const awayTeam = game.teams.away.team.name;

    const homeScore = game.teams.home.score ?? 0;
    const awayScore = game.teams.away.score ?? 0;

    const dodgersAreHome = homeTeam === DODGERS_TEAM_NAME;

    const dodgersScore = dodgersAreHome ? homeScore : awayScore;
    const opponentScore = dodgersAreHome ? awayScore : homeScore;

    const dodgersWon = dodgersScore > opponentScore;

    const boxscoreTeams = gameFeed.liveData.boxscore.teams;

    const dodgersBoxscore = dodgersAreHome
        ? boxscoreTeams.home
        : boxscoreTeams.away;

    const dodgersPitchingStats =
        dodgersBoxscore.teamStats?.pitching || {};

    const dodgersFieldingStats =
        dodgersBoxscore.teamStats?.fielding || {};

    const strikeouts = Number(dodgersPitchingStats.strikeOuts || 0);
    const doublePlays = Number(dodgersFieldingStats.doublePlays || 0);

    return {
        gameDate,
        homeTeam,
        awayTeam,
        homeScore,
        awayScore,
        dodgersAreHome,
        dodgersWon,
        dodgersScore,
        opponentScore,
        strikeouts,
        doublePlays,
        gamePk: game.gamePk
    };
}


// ===============================
// Step 4: Check which promos are active
// ===============================

function checkPromos(stats) {
    const dodgersPromos = promos.deals["Los Angeles Dodgers"];

    return dodgersPromos.map(promo => {
        let isActive = false;

        if (promo.trigger_type === "home_win") {
            isActive = stats.dodgersAreHome && stats.dodgersWon;
        }

        if (promo.trigger_type === "strikeouts") {
            isActive = stats.strikeouts >= promo.trigger_value;
        }

        if (promo.trigger_type === "home_double_play") {
            isActive = stats.dodgersAreHome && stats.doublePlays >= 1;
        }

        return {
            ...promo,
            active: isActive
        };
    });
}


// ===============================
// Step 5: Display on page
// Latest game is a card.
// Promos are a two-column list underneath.
// ===============================

function displayPromos(checkedPromos, stats) {
    const gameCard = document.getElementById("latest-game-card");
    const promoList = document.getElementById("promo-list");

    if (!gameCard || !promoList) {
        console.error("Missing #latest-game-card or #promo-list in HTML.");
        return;
    }

    gameCard.innerHTML = "";
    promoList.innerHTML = "";

    gameCard.classList.add("latest-game-card");

    gameCard.innerHTML = `
        <h3>Latest Dodgers Game</h3>

        <div class="game-card-grid">
            <p><strong>Date:</strong> ${stats.gameDate}</p>
            <p><strong>Score:</strong> ${stats.awayTeam} ${stats.awayScore} - ${stats.homeTeam} ${stats.homeScore}</p>
            <p><strong>Home Game:</strong> ${stats.dodgersAreHome ? "Yes" : "No"}</p>
            <p><strong>Dodgers Won:</strong> ${stats.dodgersWon ? "Yes" : "No"}</p>
            <p><strong>Pitching Strikeouts:</strong> ${stats.strikeouts}</p>
            <p><strong>Double Plays:</strong> ${stats.doublePlays}</p>
        </div>
    `;

    checkedPromos.forEach(promo => {
        const promoItem = document.createElement("div");
        promoItem.classList.add("promo-list-item");

        if (promo.active) {
            promoItem.classList.add("active-promo");
        } else {
            promoItem.classList.add("inactive-promo");
        }

        promoItem.innerHTML = `
            <div class="promo-status">
                ${promo.active ? "ACTIVE" : "NOT ACTIVE"}
            </div>

            <div class="promo-info">
                <h3>${promo.restaurant}</h3>
                <p><strong>Deal:</strong> ${promo.food_deal}</p>
                <p><strong>Trigger:</strong> ${promo.trigger_description}</p>
                <p><strong>Code:</strong> ${promo.code}</p>
                <p><strong>Free Item:</strong> ${promo.free_item ? "Yes" : "No"}</p>
                <p><strong>Purchase Required:</strong> ${promo.purchase_required ? "Yes" : "No"}</p>
                <p><strong>Notes:</strong> ${promo.notes}</p>
            </div>
        `;

        promoList.appendChild(promoItem);
    });
}


// ===============================
// Step 6: Main function
// This runs when the page loads.
// ===============================

async function loadDodgersPromos() {
    const gameCard = document.getElementById("latest-game-card");
    const promoList = document.getElementById("promo-list");

    if (!gameCard || !promoList) {
        console.error("Missing #latest-game-card or #promo-list in HTML.");
        return;
    }

    try {
        gameCard.innerHTML = "Checking latest Dodgers game...";
        promoList.innerHTML = "Loading promos...";

        const latestGame = await getLatestDodgersGame();

        if (!latestGame) {
            gameCard.innerHTML = `
                <h3>Latest Dodgers Game</h3>
                <p>No completed Dodgers game found in the last 7 days.</p>
            `;

            promoList.innerHTML = `
                <p>No promo data available yet.</p>
            `;

            return;
        }

        const gameFeed = await getGameFeed(latestGame.gamePk);
        const stats = getDodgersGameStats(latestGame, gameFeed);
        const checkedPromos = checkPromos(stats);

        displayPromos(checkedPromos, stats);

    } catch (error) {
        console.error(error);

        gameCard.innerHTML = `
            <h3>Latest Dodgers Game</h3>
            <p>Could not load Dodgers game data.</p>
        `;

        promoList.innerHTML = `
            <p>Check your internet connection or open the browser console for details.</p>
        `;
    }
}


// Run when page loads
document.addEventListener("DOMContentLoaded", loadDodgersPromos);
