"""
Minimal Telegram Bot wrapper using direct HTTP requests to avoid package conflicts
"""
import json
import logging
import asyncio
import aiohttp
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class TelegramBot:
    def __init__(self, token: str):
        self.token = token
        self.base_url = f"https://api.telegram.org/bot{token}"
        
    async def send_message(self, chat_id: int, text: str, reply_markup: Optional[Dict] = None) -> bool:
        """Send a text message"""
        url = f"{self.base_url}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": text
        }
        if reply_markup:
            data["reply_markup"] = json.dumps(reply_markup)
            
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, data=data) as response:
                    if response.status == 200:
                        return True
                    else:
                        logger.error(f"Error sending message: {response.status}")
                        return False
        except Exception as e:
            logger.error(f"Exception in send_message: {e}")
            return False
    
    async def send_photo(self, chat_id: int, photo_path: str, caption: str = "") -> bool:
        """Send a photo"""
        url = f"{self.base_url}/sendPhoto"
        
        try:
            async with aiohttp.ClientSession() as session:
                with open(photo_path, 'rb') as photo_file:
                    data = aiohttp.FormData()
                    data.add_field('chat_id', str(chat_id))
                    data.add_field('caption', caption)
                    data.add_field('photo', photo_file, filename='image.png')
                    
                    async with session.post(url, data=data) as response:
                        if response.status == 200:
                            result = await response.json()
                            logger.info(f"Photo sent successfully: {result}")
                            return True
                        else:
                            error_text = await response.text()
                            logger.error(f"Error sending photo: {response.status} - {error_text}")
                            return False
        except Exception as e:
            logger.error(f"Exception in send_photo: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False
    
    async def set_webhook(self, webhook_url: str) -> bool:
        """Set webhook URL"""
        url = f"{self.base_url}/setWebhook"
        data = {"url": webhook_url}
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, data=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result.get('ok', False)
                    else:
                        logger.error(f"Error setting webhook: {response.status}")
                        return False
        except Exception as e:
            logger.error(f"Exception in set_webhook: {e}")
            return False

class Update:
    """Simple Update class to parse incoming updates"""
    def __init__(self, data: Dict[str, Any]):
        self.data = data
        self.message = None
        
        if 'message' in data:
            self.message = Message(data['message'])
    
    @classmethod
    def from_json(cls, data: Dict[str, Any]):
        return cls(data)

class Message:
    """Simple Message class"""
    def __init__(self, data: Dict[str, Any]):
        self.data = data
        self.text = data.get('text', '')
        self.chat = Chat(data.get('chat', {}))
        
class Chat:
    """Simple Chat class"""
    def __init__(self, data: Dict[str, Any]):
        self.data = data
        self.id = data.get('id', 0)
        self.type = data.get('type', '')

# Conversation states
CHOOSING_AYA, CHOOSING_BG, CHOOSING_RATIO = range(3)

# Global bot instance
bot = None
user_states = {}
user_data = {}

def init_bot(token: str):
    """Initialize the bot"""
    global bot
    bot = TelegramBot(token)
    return bot

async def process_update(update_data: Dict[str, Any]) -> bool:
    """Process incoming update"""
    try:
        update = Update.from_json(update_data)
        
        if not update.message:
            return True
            
        chat_id = update.message.chat.id
        text = update.message.text.strip()
        
        # Initialize user data if not exists
        if chat_id not in user_states:
            user_states[chat_id] = None
        if chat_id not in user_data:
            user_data[chat_id] = {}
        
        # Handle commands and conversation flow
        if text.startswith('/start') or text.lower() == 'start':
            await handle_start(chat_id)
        elif user_states[chat_id] == CHOOSING_AYA:
            await handle_ayah_input(chat_id, text)
        elif user_states[chat_id] == CHOOSING_BG:
            await handle_background(chat_id, text)
        elif user_states[chat_id] == CHOOSING_RATIO:
            await handle_ratio(chat_id, text)
        else:
            await handle_start(chat_id)
            
        return True
        
    except Exception as e:
        logger.error(f"Error processing update: {e}")
        return False

async def handle_start(chat_id: int):
    """Handle start command"""
    user_states[chat_id] = CHOOSING_AYA
    user_data[chat_id] = {}
    
    text = ("🕌 Assalamu Alaikum! Main aapke liye Quran ki Ayah ka beautiful post bana sakta hoon.\n\n"
            "📖 Kripya Surah aur Ayah number dalein (jaise: 1,1)\n"
            "❌ Cancel karne ke liye 'cancel' type karein.")
    
    await bot.send_message(chat_id, text)

async def handle_ayah_input(chat_id: int, text: str):
    """Handle ayah input"""
    if text.lower() == 'cancel':
        user_states[chat_id] = None
        await bot.send_message(chat_id, 'Operation cancelled. /start karke dobara shuru kar sakte hain.')
        return
    
    # Parse surah and ayah
    import re
    match = re.match(r'^(\d+)[,:;\-\s]+(\d+)$', text)
    
    if match:
        surah, ayah = map(int, match.groups())
        
        # Validate
        if surah < 1 or surah > 114:
            await bot.send_message(chat_id, "❌ Surah number 1 se 114 ke beech hona chahiye. Dobara try karein.")
            return
            
        if ayah < 1:
            await bot.send_message(chat_id, "❌ Ayah number 1 se zyada hona chahiye. Dobara try karein.")
            return
        
        user_data[chat_id]['surah'] = surah
        user_data[chat_id]['ayah'] = ayah
        user_states[chat_id] = CHOOSING_BG
        
        reply_markup = {
            "keyboard": [["🤍 White BG", "🖤 Black BG"]],
            "one_time_keyboard": True,
            "resize_keyboard": True
        }
        
        await bot.send_message(
            chat_id, 
            f"✅ Surah {surah}, Ayah {ayah} selected!\n\n🎨 Kripya background choose karein:",
            reply_markup
        )
    else:
        await bot.send_message(
            chat_id,
            "❌ Format galat hai!\n\n"
            "✅ Sahi format: 'surah,ayah' (jaise: 1,1 ya 2:5 ya 3-10)\n"
            "🔄 Dobara try karein:"
        )

async def handle_background(chat_id: int, text: str):
    """Handle background selection"""
    bg_choice = text.lower()
    
    if 'white' in bg_choice:
        user_data[chat_id]['background'] = 'white'
    elif 'black' in bg_choice:
        user_data[chat_id]['background'] = 'black'
    else:
        await bot.send_message(chat_id, "❌ Invalid choice! Kripya button use karein ya 'White BG' / 'Black BG' type karein.")
        return
    
    user_states[chat_id] = CHOOSING_RATIO
    
    reply_markup = {
        "keyboard": [["📱 1:1 (Instagram Post)", "📲 4:5 (Instagram Story)"]],
        "one_time_keyboard": True,
        "resize_keyboard": True
    }
    
    await bot.send_message(
        chat_id,
        f"✅ {user_data[chat_id]['background'].title()} background selected!\n\n"
        "📐 Kripya image ka aspect ratio choose karein:",
        reply_markup
    )

async def handle_ratio(chat_id: int, text: str):
    """Handle ratio selection and generate image"""
    ratio_choice = text.lower()
    
    if '1:1' in ratio_choice:
        user_data[chat_id]['ratio'] = '1:1'
    elif '4:5' in ratio_choice:
        user_data[chat_id]['ratio'] = '4:5'
    else:
        await bot.send_message(chat_id, "❌ Invalid choice! Kripya button use karein ya '1:1' / '4:5' type karein.")
        return
    
    # Get user data
    surah = user_data[chat_id].get('surah', 1)
    ayah = user_data[chat_id].get('ayah', 1)
    background = user_data[chat_id].get('background', 'white')
    ratio = user_data[chat_id].get('ratio', '1:1')
    
    # Remove keyboard
    reply_markup = {"remove_keyboard": True}
    await bot.send_message(
        chat_id,
        "🎨 Post taiyar ho raha hai...\n⏳ Kripya thoda intezar karein...",
        reply_markup
    )
    
    # Import here to avoid circular imports
    from data_fetcher import get_ayah_data
    from image_generator import generate_quran_image
    
    # Fetch ayah data
    ayah_data = await get_ayah_data(surah, ayah)
    
    if ayah_data:
        # Generate image
        image_path = generate_quran_image(ayah_data, background, ratio)
        
        if image_path:
            import os
            if os.path.exists(image_path):
                caption = (f"🕌 Surah {surah}, Ayah {ayah}\n"
                          f"🎨 {background.title()} background, {ratio} ratio\n\n"
                          f"✨ /start karke naya post banayiye!")
                
                success = await bot.send_photo(chat_id, image_path, caption)
                
                if success:
                    logger.info(f"Image sent successfully to chat {chat_id}")
                    # Clean up after successful send
                    try:
                        os.remove(image_path)
                        logger.info(f"Cleaned up image file: {image_path}")
                    except:
                        pass
                else:
                    await bot.send_message(chat_id, "❌ Image send nahi ho payi. Dobara try karein.")
            else:
                await bot.send_message(chat_id, "❌ Image generate nahi ho payi. Dobara try karein.")
        else:
            await bot.send_message(chat_id, "❌ Image generate nahi ho payi. Dobara try karein.")
    else:
        await bot.send_message(
            chat_id,
            "❌ Ayah data fetch nahi ho paya.\n"
            "🔍 Kripya Surah aur Ayah number check karein.\n\n"
            "🔄 /start karke dobara try karein."
        )
    
    # Reset state
    user_states[chat_id] = None