"""Offline checks: discord.py and yt-dlp are replaced with small fakes,
so these run without a bot token, network or voice connection."""
import importlib
import sys
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def _fake_libraries(monkeypatch, extract_result):
    discord = types.ModuleType("discord")

    class Intents:
        message_content = False

        @classmethod
        def default(cls):
            return cls()

    discord.Intents = Intents
    discord.utils = types.SimpleNamespace(get=lambda items, **kw: None)
    discord.FFmpegPCMAudio = lambda url, **kw: ("audio", url, kw)

    ext = types.ModuleType("discord.ext")
    commands = types.ModuleType("discord.ext.commands")

    class Bot:
        def __init__(self, command_prefix, intents):
            self.command_prefix = command_prefix
            self.intents = intents
            self.commands = {}
            self.voice_clients = []

        def event(self, fn):
            return fn

        def command(self):
            def register(fn):
                self.commands[fn.__name__] = fn
                return fn
            return register

    commands.Bot = Bot
    ext.commands = commands
    discord.ext = ext

    yt_dlp = types.ModuleType("yt_dlp")

    class YoutubeDL:
        def __init__(self, opts):
            self.opts = opts

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def extract_info(self, query, download=False):
            return extract_result

    yt_dlp.YoutubeDL = YoutubeDL
    for name, mod in {"discord": discord, "discord.ext": ext,
                      "discord.ext.commands": commands, "yt_dlp": yt_dlp}.items():
        monkeypatch.setitem(sys.modules, name, mod)
    sys.modules.pop("musicbot", None)
    return importlib.import_module("musicbot")


def test_imports_and_registers_every_command(monkeypatch):
    bot = _fake_libraries(monkeypatch, {"url": "x"})
    assert set(bot.client.commands) == {"join", "play", "pause", "resume", "stop", "leave", "yt", "extract"}
    assert bot.client.intents.message_content is True


def test_search_results_are_unwrapped(monkeypatch):
    bot = _fake_libraries(monkeypatch, {"entries": [{"id": "abc123", "url": "u", "title": "Song"}]})
    info = bot._extract("ytsearch1:song", {})
    assert info["id"] == "abc123"
