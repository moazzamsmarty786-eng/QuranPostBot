import os
import logging
import asyncio
from flask import Blueprint, request, jsonify
from telegram import Update
from telegram.ext import Application
import threading
from quran_bot import setup_bot_handlers

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create blueprint
webhook_bp = Blueprint('webhook', __name__)

# Environment variables
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
WEBHOOK_URL = os.getenv('WEBHOOK_URL')

if not BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN environment variable is not set!")
    raise ValueError("TELEGRAM_BOT_TOKEN is required.")

if not WEBHOOK_URL:
    logger.error("WEBHOOK_URL environment variable is not set!")
    raise ValueError("WEBHOOK_URL is required.")

# Global application object
application = None
loop = None

def init_bot():
    """Initialize the bot application in a separate thread"""
    global application, loop
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Create application
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Setup handlers
        setup_bot_handlers(application)
        
        logger.info("Bot application initialized successfully")
        
        # Keep the loop running
        loop.run_forever()
        
    except Exception as e:
        logger.error(f"Error initializing bot: {e}")

# Start bot in background thread
bot_thread = threading.Thread(target=init_bot, daemon=True)
bot_thread.start()

def setup_webhook():
    """Set up webhook URL"""
    if not application:
        logger.error("Bot application not initialized")
        return False
        
    webhook_url = f"{WEBHOOK_URL.rstrip('/')}/{BOT_TOKEN}"
    
    def _setup():
        try:
            future = asyncio.run_coroutine_threadsafe(
                application.bot.set_webhook(url=webhook_url), 
                loop
            )
            future.result(timeout=10)
            logger.info(f"Webhook set successfully to {webhook_url}")
            return True
        except Exception as e:
            logger.error(f"Error setting webhook: {e}")
            return False
    
    return _setup()

@webhook_bp.route(f"/{BOT_TOKEN}", methods=["POST"])
def webhook():
    """Receive and process updates from Telegram"""
    try:
        if not application:
            logger.error("Bot application not initialized")
            return jsonify({"status": "error", "message": "Bot not ready"}), 503
            
        update_data = request.get_json()
        if update_data:
            update = Update.de_json(update_data, application.bot)
            
            # Process update in the bot's event loop
            future = asyncio.run_coroutine_threadsafe(
                application.process_update(update), 
                loop
            )
            future.result(timeout=30)
            
            return jsonify({"status": "ok"})
        
        return jsonify({"status": "no data"}), 400
        
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500

@webhook_bp.route('/set_webhook')
def set_webhook_route():
    """Manual webhook setup endpoint"""
    if setup_webhook():
        return "Webhook set successfully"
    else:
        return "Error setting webhook", 500
