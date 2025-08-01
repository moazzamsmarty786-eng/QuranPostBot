import logging
import aiohttp
import asyncio

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def get_ayah_data(surah, ayah):
    """
    Fetch Quranic verse data from Al-Quran Cloud API
    Returns dict with Arabic text, translation, and metadata
    """
    try:
        # Al-Quran Cloud API endpoints
        arabic_url = f"https://api.alquran.cloud/v1/ayah/{surah}:{ayah}/ar.alafasy"
        english_url = f"https://api.alquran.cloud/v1/ayah/{surah}:{ayah}/en.asad"
        
        async with aiohttp.ClientSession() as session:
            # Fetch Arabic text
            async with session.get(arabic_url) as response:
                if response.status == 200:
                    arabic_data = await response.json()
                    if arabic_data.get('code') == 200:
                        arabic_text = arabic_data['data']['text']
                        surah_name = arabic_data['data']['surah']['name']
                        surah_name_en = arabic_data['data']['surah']['englishName']
                    else:
                        logger.error(f"Arabic API error: {arabic_data}")
                        return None
                else:
                    logger.error(f"Arabic API HTTP error: {response.status}")
                    return None
            
            # Fetch English translation
            async with session.get(english_url) as response:
                if response.status == 200:
                    english_data = await response.json()
                    if english_data.get('code') == 200:
                        english_text = english_data['data']['text']
                    else:
                        logger.warning(f"English API error: {english_data}")
                        english_text = "Translation not available"
                else:
                    logger.warning(f"English API HTTP error: {response.status}")
                    english_text = "Translation not available"
        
        # Return structured data
        return {
            'arabic_text': arabic_text,
            'english_text': english_text,
            'surah': surah,
            'ayah': ayah,
            'surah_name_arabic': surah_name,
            'surah_name_english': surah_name_en,
            'reference': f"Surah {surah_name_en} ({surah}:{ayah})"
        }
        
    except asyncio.TimeoutError:
        logger.error("Timeout while fetching ayah data")
        return None
    except Exception as e:
        logger.error(f"Error fetching ayah data: {e}")
        return None

async def get_random_ayah():
    """Get a random ayah from the Quran"""
    try:
        url = "https://api.alquran.cloud/v1/ayah/random/ar.alafasy"
        
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    if data.get('code') == 200:
                        ayah_data = data['data']
                        return await get_ayah_data(
                            ayah_data['surah']['number'], 
                            ayah_data['numberInSurah']
                        )
                        
        return None
    except Exception as e:
        logger.error(f"Error fetching random ayah: {e}")
        return None
