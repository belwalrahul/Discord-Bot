# Discord-Bot
Creating Discord bots

## musicbot.py

### Installation
```bash
pip install -r requirements.txt
```
Also install [FFmpeg](https://ffmpeg.org/download.html) and make sure `ffmpeg` is on your PATH.

In the [Discord Developer Portal](https://discord.com/developers/applications), open your bot and turn on **Message Content Intent** (Bot → Privileged Gateway Intents).

Then set your token and run the bot:
```bash
export DISCORD_TOKEN=your-bot-token      # Windows: set DISCORD_TOKEN=your-bot-token
python musicbot.py
```

### Usage
Follow the above installation and run the script just like any other python script.
Below are some commands that the bot listens to (the prefix for the bot commands is "."):
#### join
- Makes the bot join the voice channel of the user typing the command.
 - Syntax: .join
#### play
- Plays a YouTube link, or the top search result for some words.
 - Syntax: .play <youtube_link or search words>
#### pause
- Pause the music if playing.
 - Syntax: .pause
#### resume
- Resume the music if paused.
 - Syntax: .resume
#### stop
- Stops the music, how is it different from pause? You cannot resume it, it just removes the song from the queue.
 - Syntax: .stop
#### leave
- Makes the bot leave the voice channel.
 - Syntax: .leave
#### yt
- Searches youtube for the passed argument string and returns the link of top search result (you can give spaces i.e. there can be multiple words).
 - Syntax: .yt <your_search_string>
#### extract
- Extracts audio from the youtube link passed as an argument and saves it as MP3 in the `downloads` folder (or the folder in the `DOWNLOAD_DIR` environment variable).
 - Syntax: .extract <youtube_link>
### Tests
```bash
pytest
```
The tests use small fakes for discord.py and yt-dlp, so they need no token or network.
