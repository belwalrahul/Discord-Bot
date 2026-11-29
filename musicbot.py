import asyncio
import os

import discord
from discord.ext import commands
from yt_dlp import YoutubeDL

# discord.py 2.x needs intents; reading ".play ..." commands needs message content.
intents = discord.Intents.default()
intents.message_content = True

client = commands.Bot(command_prefix=".", intents=intents)

YDL_STREAM_OPTS = {"format": "bestaudio/best", "noplaylist": True, "quiet": True}
# Let FFmpeg reconnect if the audio stream drops for a moment.
FFMPEG_OPTS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}
DOWNLOAD_DIR = os.environ.get("DOWNLOAD_DIR", "downloads")


def _extract(query, opts, download=False):
    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(query, download=download)
    # "ytsearch1:" returns a playlist with one entry.
    if "entries" in info:
        info = info["entries"][0]
    return info


async def extract_info(query, opts=YDL_STREAM_OPTS, download=False):
    """Run yt-dlp in a thread so the bot keeps responding while it works."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(None, lambda: _extract(query, opts, download))


def voice_for(ctx):
    return discord.utils.get(client.voice_clients, guild=ctx.guild)


async def ensure_voice(ctx):
    """Join the caller's voice channel, or move there if already connected elsewhere."""
    if not ctx.author.voice:
        await ctx.send(f"{ctx.author.name}, you must be connected to a voice channel!")
        return None
    channel = ctx.author.voice.channel
    voice = voice_for(ctx)
    if voice is None:
        return await channel.connect()
    if voice.channel != channel:
        await voice.move_to(channel)
    return voice


@client.event
async def on_ready():
    print(f"Ready and listening as {client.user}")


@client.command()
async def join(ctx):
    await ensure_voice(ctx)


@client.command()
async def play(ctx, *, query: str):
    """Play a YouTube link, or the first search result for some words."""
    voice = await ensure_voice(ctx)
    if voice is None:
        return
    if not query.startswith("http"):
        query = f"ytsearch1:{query}"
    async with ctx.typing():
        info = await extract_info(query)
    if voice.is_playing() or voice.is_paused():
        voice.stop()
    voice.play(discord.FFmpegPCMAudio(info["url"], **FFMPEG_OPTS))
    await ctx.send(f"Now playing: {info.get('title', 'audio')}")


@client.command()
async def pause(ctx):
    voice = voice_for(ctx)
    if voice and voice.is_playing():
        voice.pause()
    else:
        await ctx.send("Music is paused or either not playing!")


@client.command()
async def resume(ctx):
    voice = voice_for(ctx)
    if voice and voice.is_paused():
        voice.resume()
    else:
        await ctx.send("Music is already playing!")


@client.command()
async def stop(ctx):
    voice = voice_for(ctx)
    if voice:
        voice.stop()


@client.command()
async def leave(ctx):
    voice = voice_for(ctx)
    if voice:
        await voice.disconnect()
    else:
        await ctx.send("I'm not connected to any voice channel")


@client.command()
async def yt(ctx, *, search_string):
    """Reply with the link to the first YouTube result."""
    info = await extract_info(f"ytsearch1:{search_string}", {**YDL_STREAM_OPTS, "extract_flat": True})
    video_id = info.get("id")
    if not video_id:
        await ctx.send("No results found.")
        return
    await ctx.send(f"https://www.youtube.com/watch?v={video_id}")


@client.command()
async def extract(ctx, url: str):
    """Save a video's audio as MP3 into DOWNLOAD_DIR (needs FFmpeg)."""
    opts = {
        "format": "bestaudio/best",
        "noplaylist": True,
        "quiet": True,
        "outtmpl": os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s"),
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }
    async with ctx.typing():
        info = await extract_info(url, opts, download=True)
    await ctx.send(f"Saved: {info.get('title', 'audio')}")


if __name__ == "__main__":
    token = os.environ.get("DISCORD_TOKEN")
    if not token:
        raise SystemExit("Set the DISCORD_TOKEN environment variable to your bot token.")
    client.run(token)
