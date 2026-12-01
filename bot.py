import logging
import os
from datetime import datetime, timezone

import aiohttp
import discord
from discord.ext import commands, tasks
from dotenv import load_dotenv

load_dotenv()

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "").strip()
CHANNEL_ID_RAW = os.getenv("DISCORD_CHANNEL_ID", "").strip()
UNIVERSE_ID = os.getenv("ROBLOX_UNIVERSE_ID", "").strip()

if not DISCORD_TOKEN or not CHANNEL_ID_RAW or not UNIVERSE_ID:
    raise SystemExit(
        "Set DISCORD_TOKEN, DISCORD_CHANNEL_ID, and ROBLOX_UNIVERSE_ID in your .env file."
    )

try:
    CHANNEL_ID = int(CHANNEL_ID_RAW)
except ValueError as exc:
    raise SystemExit("DISCORD_CHANNEL_ID must be a number.") from exc

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
log = logging.getLogger("roblox_stats_bot")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


async def fetch_game_stats() -> dict:
    url = "https://games.roblox.com/v1/games"
    timeout = aiohttp.ClientTimeout(total=20)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.get(url, params={"universeIds": UNIVERSE_ID}) as response:
            response.raise_for_status()
            payload = await response.json()

    games = payload.get("data", [])
    if not games:
        raise ValueError("Roblox returned no game data. Check ROBLOX_UNIVERSE_ID.")
    return games[0]


async def post_stats() -> None:
    channel = bot.get_channel(CHANNEL_ID)
    if channel is None:
        channel = await bot.fetch_channel(CHANNEL_ID)

    stats = await fetch_game_stats()
    game_name = stats.get("name", "لعبتي")
    embed = discord.Embed(
        title=game_name,
        description="📈 **Live experience stats**\nA quick snapshot of your game's performance.",
        url=f"https://www.roblox.com/games/{stats.get('rootPlaceId', '')}",
        color=discord.Color.from_rgb(0, 162, 255),
        timestamp=datetime.now(timezone.utc),
    )
    embed.set_author(name="ROBLOX EXPERIENCE REPORT")
    embed.add_field(name="👥 Players Online", value=f"**{stats.get('playing'):,}**" if isinstance(stats.get("playing"), int) else "**—**", inline=True)
    embed.add_field(name="🎮 Total Visits", value=f"**{stats.get('visits'):,}**" if isinstance(stats.get("visits"), int) else "**—**", inline=True)
    embed.add_field(name="⭐ Favorites", value=f"**{stats.get('favoritedCount'):,}**" if isinstance(stats.get("favoritedCount"), int) else "**—**", inline=True)
    embed.set_footer(text="Roblox public data • Refreshes every 15 minutes")
    await channel.send(embed=embed)
    log.info("Posted stats for universe %s", UNIVERSE_ID)


@tasks.loop(minutes=15)
async def stats_loop() -> None:
    try:
        await post_stats()
    except Exception:
        log.exception("Could not fetch or post Roblox stats; will try again next interval.")


@stats_loop.before_loop
async def before_stats_loop() -> None:
    await bot.wait_until_ready()


@bot.event
async def on_ready() -> None:
    log.info("Signed in as %s", bot.user)
    if not stats_loop.is_running():
        stats_loop.start()


bot.run(DISCORD_TOKEN)
