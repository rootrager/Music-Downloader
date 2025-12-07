#!/usr/bin/env python3
"""
Madison Music Archiver - Telegram Bot
A production-ready YouTube audio archiver bot for Telegram.

This bot downloads YouTube videos as audio files and archives them to a specified channel.
Designed for lightweight deployment with automatic cleanup of temporary files.

Environment Variables Required:
- TELEGRAM_TOKEN: Your bot token from @BotFather
- ARCHIVE_CHANNEL_ID: The channel ID where audio files will be archived

How to set environment variables:
- PythonAnywhere: Go to Web tab -> Edit WSGI file -> Add os.environ['KEY'] = 'value'
- VPS/Local: Export before running: export TELEGRAM_TOKEN='your_token'
- Docker: Use -e flags or .env file
"""

import os
import logging
import tempfile
from pathlib import Path
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Read environment variables with hardcoded fallback values
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', '8408913553:AAFBgSvekUzbD75zGuWEPMcV_gj33oQBitc')
ARCHIVE_CHANNEL_ID = os.getenv('ARCHIVE_CHANNEL_ID', '-1001802757733')

# Validate credentials
if not TELEGRAM_TOKEN or TELEGRAM_TOKEN == '':
    raise ValueError("TELEGRAM_TOKEN is not set")
if not ARCHIVE_CHANNEL_ID or ARCHIVE_CHANNEL_ID == '':
    raise ValueError("ARCHIVE_CHANNEL_ID is not set")

# Convert channel ID to integer if it's a string
try:
    ARCHIVE_CHANNEL_ID = int(ARCHIVE_CHANNEL_ID)
except ValueError:
    logger.error(f"Invalid ARCHIVE_CHANNEL_ID: {ARCHIVE_CHANNEL_ID}")
    raise

# YouTube URL patterns
YOUTUBE_PATTERNS = [
    'youtube.com/watch',
    'youtu.be/',
    'youtube.com/shorts',
    'youtube.com/embed'
]

# File size limit for Telegram (50MB in bytes)
MAX_FILE_SIZE = 50 * 1024 * 1024


def is_youtube_url(text: str) -> bool:
    """Check if the text contains a valid YouTube URL."""
    text_lower = text.lower()
    return any(pattern in text_lower for pattern in YOUTUBE_PATTERNS)


def download_audio(url: str, output_path: str) -> str:
    """
    Download audio from YouTube URL using yt-dlp.
    
    Args:
        url: YouTube URL
        output_path: Path where the file should be saved (without extension)
    
    Returns:
        str: Path to the downloaded audio file
    
    Raises:
        Exception: If download fails
    """
    # Temporarily disable proxy environment variables to avoid 403 errors
    original_proxy_vars = {}
    proxy_vars = ['HTTP_PROXY', 'HTTPS_PROXY', 'http_proxy', 'https_proxy', 'ALL_PROXY']
    for var in proxy_vars:
        if var in os.environ:
            original_proxy_vars[var] = os.environ[var]
            del os.environ[var]
    
    # Check if cookies.txt exists in the bot's directory
    cookiefile_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cookies.txt')
    
    ydl_opts = {
        'format': 'bestaudio/best',  # Get best quality audio
        'outtmpl': f'{output_path}.%(ext)s',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'm4a',  # Prefer m4a format
            'preferredquality': '192',  # 192 kbps quality
        }],
        'quiet': True,  # Quiet mode
        'no_warnings': True,
        'noplaylist': True,  # Download only single video, not playlists
        'proxy': '',  # Explicitly disable proxy
        'nocheckcertificate': False,  # Verify certificates
        # Add headers to avoid bot detection
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'referer': 'https://www.youtube.com/',
        # Try to use cookies if available (helps avoid bot detection)
        'cookiefile': cookiefile_path if os.path.exists(cookiefile_path) else None,
        # Additional headers
        'http_headers': {
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Charset': 'ISO-8859-1,utf-8;q=0.7,*;q=0.7',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            logger.info(f"Downloading audio from: {url}")
            ydl.download([url])
        # Return the path with .m4a extension
        return f'{output_path}.m4a'
    except Exception as e:
        logger.error(f"Download failed: {str(e)}")
        raise Exception(f"Failed to download audio: {str(e)}")
    finally:
        # Restore original proxy variables
        for var, value in original_proxy_vars.items():
            os.environ[var] = value


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the /start command."""
    welcome_message = (
        "🎵 **Welcome to Madison Music Archiver!**\n\n"
        "📥 Send me any YouTube link and I'll archive the best quality audio for you in the Madison channel.\n\n"
        "🔗 Just paste your YouTube URL and I'll take care of the rest!"
    )
    await update.message.reply_text(
        welcome_message,
        parse_mode='Markdown'
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle incoming messages containing YouTube links."""
    user_message = update.message.text
    chat_id = update.message.chat_id
    
    # Check if message contains a YouTube URL
    if not is_youtube_url(user_message):
        await update.message.reply_text(
            "❌ Please send me a valid YouTube link (youtube.com or youtu.be)"
        )
        return
    
    # Send confirmation message immediately
    status_message = await update.message.reply_text(
        "✅ Link received! 🚀\n📥 Downloading and processing...\n⏳ Please wait."
    )
    
    # Create temporary file path
    temp_file = None
    
    try:
        # Generate temporary file path without extension (yt-dlp will add it)
        temp_dir = tempfile.gettempdir()
        temp_filename = os.path.join(temp_dir, f"madison_audio_{os.getpid()}")
        temp_file = temp_filename
        
        logger.info(f"Processing YouTube URL: {user_message}")
        
        # Download audio
        downloaded_file = download_audio(user_message, temp_file)
        
        # Check if file exists and get size
        if not os.path.exists(downloaded_file):
            raise Exception("Downloaded file not found")
        
        file_size = os.path.getsize(downloaded_file)
        logger.info(f"Downloaded file size: {file_size} bytes")
        
        # Check file size limit
        if file_size > MAX_FILE_SIZE:
            raise Exception(
                f"File too large ({file_size / (1024*1024):.2f}MB). "
                f"Telegram limit is 50MB."
            )
        
        # Update status
        await status_message.edit_text(
            "✅ Download complete!\n📤 Uploading to archive channel..."
        )
        
        # Send audio to archive channel
        with open(downloaded_file, 'rb') as audio_file:
            await context.bot.send_audio(
                chat_id=ARCHIVE_CHANNEL_ID,
                audio=audio_file,
                caption=f"🎵 Archived from: {user_message}",
                parse_mode='Markdown'
            )
        
        # Update temp_file to the actual downloaded file for cleanup
        temp_file = downloaded_file
        
        # Success message
        await update.message.reply_text(
            "✅ Success! The audio has been archived to the Madison channel."
        )
        
        logger.info(f"Successfully archived audio from: {user_message}")
        
    except Exception as e:
        error_msg = f"❌ Error: {str(e)}\n\nPlease check that:\n• The YouTube link is valid\n• The video is available\n• The file size is under 50MB"
        await update.message.reply_text(error_msg)
        logger.error(f"Error processing {user_message}: {str(e)}")
        
    finally:
        # CRITICAL: Always delete temporary files to prevent storage overflow
        # Clean up the base temp file and any .m4a file that was created
        if temp_file:
            # Try to remove the base file
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                    logger.info(f"Cleaned up temporary file: {temp_file}")
                except Exception as cleanup_error:
                    logger.error(f"Failed to clean up {temp_file}: {str(cleanup_error)}")
            
            # Try to remove the .m4a file (the actual downloaded file)
            m4a_file = f"{temp_file}.m4a"
            if os.path.exists(m4a_file):
                try:
                    os.remove(m4a_file)
                    logger.info(f"Cleaned up temporary file: {m4a_file}")
                except Exception as cleanup_error:
                    logger.error(f"Failed to clean up {m4a_file}: {str(cleanup_error)}")
        
        # Also clean up any other files that might have been created in the temp directory
        try:
            temp_dir = tempfile.gettempdir()
            for file in os.listdir(temp_dir):
                if file.startswith("madison_audio_"):
                    full_path = os.path.join(temp_dir, file)
                    try:
                        os.remove(full_path)
                        logger.info(f"Cleaned up orphaned file: {full_path}")
                    except:
                        pass
        except:
            pass


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors gracefully."""
    logger.error(f"Exception while handling an update: {context.error}")
    
    if isinstance(update, Update) and update.message:
        await update.message.reply_text(
            "❌ An unexpected error occurred. Please try again later."
        )


def main():
    """Main function to start the bot."""
    logger.info("Starting Madison Music Archiver Bot...")
    
    # Create application with explicit parameters for better compatibility
    try:
        # Try modern API first (for version 22+)
        application = Application.builder().token(TELEGRAM_TOKEN).build()
    except Exception as e:
        logger.warning(f"Modern API failed: {e}, trying alternative method")
        # Fallback for older versions
        from telegram import Bot
        bot = Bot(token=TELEGRAM_TOKEN)
        application = Application.builder().bot(bot).build()
    
    # Register handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )
    application.add_error_handler(error_handler)
    
    # Start the bot
    logger.info("Bot is running and waiting for messages...")
    try:
        application.run_polling(drop_pending_updates=True)
    except TypeError:
        # Fallback for older versions that don't support drop_pending_updates
        application.run_polling()


if __name__ == '__main__':
    main()

