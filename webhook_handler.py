import os
import logging
import asyncio
from flask import Blueprint, request, jsonify
import threading
from telegram_wrapper import init_bot, process_update

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create blueprint
webhook_bp = Blueprint('webhook', __name__)

# Environment variables
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
WEBHOOK_URL = os.getenv('WEBHOOK_URL', f"https://{os.getenv('REPLIT_DOMAINS', 'localhost:5000')}")

if not BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN environment variable is not set!")
    raise ValueError("TELEGRAM_BOT_TOKEN is required.")

# Global bot object
bot = None
loop = None

def init_bot_thread():
    """Initialize the bot in a separate thread"""
    global bot, loop
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        # Initialize bot
        bot = init_bot(BOT_TOKEN)
        
        logger.info("Bot initialized successfully")
        
        # Keep the loop running
        loop.run_forever()
        
    except Exception as e:
        logger.error(f"Error initializing bot: {e}")

# Start bot in background thread
bot_thread = threading.Thread(target=init_bot_thread, daemon=True)
bot_thread.start()

def setup_webhook():
    """Set up webhook URL"""
    if not bot or not loop:
        logger.error("Bot not initialized")
        return False
        
    webhook_url = f"{WEBHOOK_URL.rstrip('/')}/{BOT_TOKEN}"
    
    def _setup():
        try:
            future = asyncio.run_coroutine_threadsafe(
                bot.set_webhook(webhook_url), 
                loop
            )
            result = future.result(timeout=10)
            if result:
                logger.info(f"Webhook set successfully to {webhook_url}")
                return True
            else:
                logger.error("Failed to set webhook")
                return False
        except Exception as e:
            logger.error(f"Error setting webhook: {e}")
            return False
    
    return _setup()

@webhook_bp.route(f"/{BOT_TOKEN}", methods=["POST"])
def webhook():
    """Receive and process updates from Telegram"""
    try:
        if not bot or not loop:
            logger.error("Bot not initialized")
            return jsonify({"status": "error", "message": "Bot not ready"}), 503
            
        update_data = request.get_json()
        if update_data:
            # Process update in the bot's event loop
            future = asyncio.run_coroutine_threadsafe(
                process_update(update_data), 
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
