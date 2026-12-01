import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone


def required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise SystemExit(f"Missing required environment variable: {name}")
    return value


def fetch_game(universe_id: str) -> dict:
    url = f"https://games.roblox.com/v1/games?universeIds={universe_id}"
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "RobloxStatsDiscordBot/1.0"},
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"Roblox API returned HTTP {exc.code}") from None

    games = payload.get("data", [])
    if not games:
        raise SystemExit("Roblox returned no game data; check the universe ID.")
    return games[0]


def format_count(value: object) -> str:
    if isinstance(value, int) and not isinstance(value, bool):
        return f"{value:,}"
    return "غير متاح"


def send_report(token: str, channel_id: str, game: dict) -> None:
    game_name = str(game.get("name") or "لعبتي")
    embed = {
        "author": {"name": "ROBLOX EXPERIENCE REPORT"},
        "title": game_name,
        "description": "📈 **Live experience stats**\nA quick snapshot of your game's performance.",
        "color": 10695423,
        "fields": [
            {"name": "👥 Players Online", "value": f"**{format_count(game.get('playing'))}**", "inline": True},
            {"name": "🎮 Total Visits", "value": f"**{format_count(game.get('visits'))}**", "inline": True},
            {"name": "⭐ Favorites", "value": f"**{format_count(game.get('favoritedCount'))}**", "inline": True},
        ],
        "footer": {"text": "Roblox public data • Refreshes every 15 minutes"},
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    root_place_id = game.get("rootPlaceId")
    if root_place_id:
        embed["url"] = f"https://www.roblox.com/games/{root_place_id}"

    payload = json.dumps(
        {"embeds": [embed], "allowed_mentions": {"parse": []}},
        ensure_ascii=False,
    ).encode("utf-8")
    request = urllib.request.Request(
        f"https://discord.com/api/v10/channels/{channel_id}/messages",
        data=payload,
        headers={
            "Authorization": f"Bot {token}",
            "Content-Type": "application/json",
            "User-Agent": "RobloxStatsDiscordBot/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            if response.status not in (200, 201):
                raise SystemExit(f"Discord API returned HTTP {response.status}")
    except urllib.error.HTTPError as exc:
        raise SystemExit(f"Discord API returned HTTP {exc.code}") from None


if __name__ == "__main__":
    bot_token = required_env("DISCORD_TOKEN")
    channel = required_env("DISCORD_CHANNEL_ID")
    universe = required_env("ROBLOX_UNIVERSE_ID")
    if not channel.isdecimal() or not universe.isdecimal():
        raise SystemExit("Channel ID and universe ID must contain digits only.")
    game_stats = fetch_game(universe)
    send_report(bot_token, channel, game_stats)
    print("Roblox stats report sent.")
