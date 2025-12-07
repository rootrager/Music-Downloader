# Madison Music Archiver - Telegram Bot

A production-ready Telegram bot that downloads YouTube audio and archives it to a Telegram channel. Designed for lightweight deployment with automatic cleanup.

## Features

✅ **YouTube Audio Download** - Downloads best quality audio (.m4a format)  
✅ **Automatic Cleanup** - Deletes temp files to prevent storage issues  
✅ **Error Handling** - Graceful error messages for all failure scenarios  
✅ **Smart Headers** - Bypasses YouTube bot detection  
✅ **Cookie Support** - Optional cookies.txt for better compatibility  
✅ **Single File** - Everything in one file for easy deployment  
✅ **Production Ready** - Comprehensive logging and error handling  

## Prerequisites

- Python 3.7+
- FFmpeg (for audio conversion)
- Telegram Bot Token from [@BotFather](https://t.me/botfather)
- PythonAnywhere, VPS, or any free hosting

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/madison-music-archiver.git
   cd madison-music-archiver
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install FFmpeg**
   ```bash
   # Ubuntu/Debian
   sudo apt-get install ffmpeg
   
   # macOS
   brew install ffmpeg
   
   # Windows
   # Download from https://ffmpeg.org/download.html
   ```

4. **Configure credentials**
   
   Edit `bot.py` and add your credentials:
   ```python
   TELEGRAM_TOKEN = 'YOUR_BOT_TOKEN'
   ARCHIVE_CHANNEL_ID = 'YOUR_CHANNEL_ID'
   ```
   
   **OR** set environment variables:
   ```bash
   export TELEGRAM_TOKEN="your_token"
   export ARCHIVE_CHANNEL_ID="your_channel_id"
   ```

5. **(Optional) Add YouTube cookies**
   
   To avoid "Sign in to confirm you're not a bot" errors:
   
   - Install "Get cookies.txt LOCALLY" extension in Chrome/Firefox
   - Go to youtube.com and log in
   - Click extension → Export
   - Save as `cookies.txt` in the bot directory
   
   The bot will automatically use cookies.txt if present.

## Usage

Run the bot:
```bash
python3 bot.py
```

Send commands via Telegram:
- `/start` - Get welcome message
- Send any YouTube link - Bot will download and archive audio

## Configuration

The bot uses hardcoded credentials by default but also supports environment variables:

```python
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', 'your_token_here')
ARCHIVE_CHANNEL_ID = os.getenv('ARCHIVE_CHANNEL_ID', 'your_channel_id')
```

### Setting Environment Variables on PythonAnywhere

1. Go to Web tab
2. Edit WSGI file
3. Add:
   ```python
   import os
   os.environ['TELEGRAM_TOKEN'] = 'your_token'
   os.environ['ARCHIVE_CHANNEL_ID'] = 'your_channel_id'
   ```

## Troubleshooting

**"Sign in to confirm you're not a bot" error:**
- Add cookies.txt file (see Installation step 5)
- Update yt-dlp: `pip install --upgrade yt-dlp`

**Proxy errors:**
- Already handled in the code (proxies are disabled)

**File too large:**
- Videos must be under 50MB when converted to audio

**FFmpeg not found:**
- Make sure FFmpeg is in your PATH
- For PythonAnywhere VPS, install FFmpeg

## How It Works

1. User sends YouTube link to bot
2. Bot downloads best quality audio using yt-dlp
3. Bot uploads audio to archive channel
4. Bot deletes temporary file (critical for storage management)
5. User receives confirmation

## Security Notes

⚠️ **Never commit these files to GitHub:**
- `cookies.txt` - Contains your YouTube session
- Any files with your bot token

The `.gitignore` file already protects these files.

## Deployment

### PythonAnywhere
```bash
# Upload bot.py
# Set environment variables in WSGI file
# Install dependencies
pip3.10 install --user python-telegram-bot yt-dlp
# Run bot
```

### VPS
```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/madison-music-archiver.git
cd madison-music-archiver
pip install -r requirements.txt
python3 bot.py
```

## License

MIT License - Feel free to use, modify, and distribute!

## Contributing

Contributions welcome! Please feel free to submit a Pull Request.

## Support

If you encounter any issues, please open an issue on GitHub.

---

**Made with ❤️ for the Madison Music community**

