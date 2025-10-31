import asyncio
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import aiohttp
import urllib.parse

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot token
TOKEN = '7974736764:AAH_0OTLQ6ErGJOuBLCAPZ21LJHnnx3AFgY'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send a message when the command /start is issued."""
    await update.message.reply_text("👋 Hi! I am a bot that can download TikTok videos without watermark.")
    await asyncio.sleep(0.5)
    await update.message.reply_text("✨ Please send your TikTok video link")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming messages."""
    chat_id = update.effective_chat.id
    text = update.message.text

    if not text:
        return

    if text == '/start':
        await start(update, context)
    elif 'tiktok.com' in text:
        await update.message.reply_text("⏳ Please wait...")
        
        api_url = f"https://www.tikwm.com/api/?url={urllib.parse.quote(text)}&hd=1"
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(api_url) as response:
                    if response.status != 200:
                        await update.message.reply_text("😔 Sorry, I can't download this video right now. Please try again later.")
                        return
                    
                    data = await response.json()
                    
                    if not data or not data.get('data') or not data['data'].get('hdplay'):
                        await update.message.reply_text("😔 Sorry, I can't download this video right now. Please try again later.")
                        return
                    
                    title = data['data'].get('title', "TikTok Video")
                    video_url = data['data']['hdplay']
                    thumbnail_url = data['data'].get('cover') or data['data'].get('origin_cover')
                    
                    # First send the thumbnail image if available
                    if thumbnail_url:
                        await update.message.reply_photo(thumbnail_url, caption=f"📸 Thumbnail for: {title}")
                        await asyncio.sleep(0.5)
                    
                    # Then send the video with title as caption
                    await update.message.reply_video(video_url, caption=f"🎬 {title}")
                    
        except Exception as error:
            logger.error(f'Error fetching video: {error}')
            await update.message.reply_text("❌ There was an error downloading the video. Please try again.")
    else:
        await update.message.reply_text("🧐 Please send a valid TikTok video link.")

def main() -> None:
    """Start the bot."""
    # Create the Application
    application = Application.builder().token(TOKEN).build()

    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Start the Bot
    print("Bot is running...")
    application.run_polling()

if __name__ == '__main__':
    main()