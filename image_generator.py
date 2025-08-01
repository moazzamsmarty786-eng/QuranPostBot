import os
import logging
from PIL import Image, ImageDraw, ImageFont
import textwrap
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_font_path(font_name, fallback_font=None):
    """Get font path with fallback options"""
    font_paths = [
        f"fonts/{font_name}",
        f"/app/fonts/{font_name}",
        f"./{font_name}"
    ]
    
    for path in font_paths:
        if os.path.exists(path):
            return path
    
    # Try fallback font
    if fallback_font:
        for path in font_paths:
            fallback_path = path.replace(font_name, fallback_font)
            if os.path.exists(fallback_path):
                return fallback_path
    
    logger.warning(f"Font {font_name} not found, using default")
    return None

def wrap_arabic_text(text, font, max_width):
    """Wrap Arabic text properly"""
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = font.getbbox(test_line)
        width = bbox[2] - bbox[0]
        
        if width <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
                current_line = [word]
            else:
                # Word is too long, force it
                lines.append(word)
    
    if current_line:
        lines.append(' '.join(current_line))
    
    return lines

def wrap_english_text(text, width):
    """Wrap English text"""
    return textwrap.wrap(text, width=width)

def generate_quran_image(ayah_data, background='white', ratio='1:1'):
    """
    Generate a beautiful Quranic verse image
    """
    try:
        # Set dimensions based on ratio
        if ratio == '4:5':
            width, height = 1080, 1350  # Instagram Story
        else:
            width, height = 1080, 1080  # Instagram Post (1:1)
        
        # Create image
        if background.lower() == 'white':
            bg_color = '#FFFFFF'
            text_color = '#2C3E50'
            accent_color = '#34495E'
        else:
            bg_color = '#1A1A1A'
            text_color = '#FFFFFF'
            accent_color = '#BDC3C7'
        
        image = Image.new('RGB', (width, height), bg_color)
        draw = ImageDraw.Draw(image)
        
        # Load fonts
        try:
            # Arabic font
            arabic_font_path = get_font_path('Amiri-Regular.ttf', 'NotoSansArabic-Regular.ttf')
            if arabic_font_path:
                arabic_font = ImageFont.truetype(arabic_font_path, 48)
                arabic_font_small = ImageFont.truetype(arabic_font_path, 36)
            else:
                arabic_font = ImageFont.load_default()
                arabic_font_small = ImageFont.load_default()
            
            # English font
            try:
                english_font = ImageFont.truetype("arial.ttf", 32)
                english_font_small = ImageFont.truetype("arial.ttf", 24)
                title_font = ImageFont.truetype("arial.ttf", 40)
            except:
                english_font = ImageFont.load_default()
                english_font_small = ImageFont.load_default()
                title_font = ImageFont.load_default()
                
        except Exception as e:
            logger.warning(f"Font loading error: {e}")
            arabic_font = arabic_font_small = english_font = english_font_small = title_font = ImageFont.load_default()
        
        # Margins and spacing
        margin = 80
        line_spacing = 20
        
        # Current Y position
        y_pos = margin
        
        # Add decorative header
        header_text = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ"
        bbox = draw.textbbox((0, 0), header_text, font=arabic_font_small)
        header_width = bbox[2] - bbox[0]
        header_x = (width - header_width) // 2
        
        draw.text((header_x, y_pos), header_text, fill=accent_color, font=arabic_font_small)
        y_pos += bbox[3] - bbox[1] + 40
        
        # Add decorative line
        line_y = y_pos
        draw.line([(margin, line_y), (width - margin, line_y)], fill=accent_color, width=2)
        y_pos += 40
        
        # Arabic text
        arabic_text = ayah_data['arabic_text']
        max_text_width = width - (2 * margin)
        
        # Wrap Arabic text
        arabic_lines = wrap_arabic_text(arabic_text, arabic_font, max_text_width)
        
        # Draw Arabic text (right-aligned)
        for line in arabic_lines:
            bbox = draw.textbbox((0, 0), line, font=arabic_font)
            line_width = bbox[2] - bbox[0]
            line_height = bbox[3] - bbox[1]
            
            # Right align for Arabic
            x_pos = width - margin - line_width
            draw.text((x_pos, y_pos), line, fill=text_color, font=arabic_font)
            y_pos += line_height + line_spacing
        
        y_pos += 30
        
        # Add another decorative line
        draw.line([(margin, y_pos), (width - margin, y_pos)], fill=accent_color, width=1)
        y_pos += 40
        
        # English translation
        english_text = ayah_data['english_text']
        english_lines = wrap_english_text(english_text, 40)  # Approximate character width
        
        for line in english_lines:
            bbox = draw.textbbox((0, 0), line, font=english_font)
            line_width = bbox[2] - bbox[0]
            line_height = bbox[3] - bbox[1]
            
            # Center align for English
            x_pos = (width - line_width) // 2
            draw.text((x_pos, y_pos), line, fill=text_color, font=english_font)
            y_pos += line_height + line_spacing
        
        y_pos += 40
        
        # Reference
        reference = ayah_data['reference']
        bbox = draw.textbbox((0, 0), reference, font=english_font_small)
        ref_width = bbox[2] - bbox[0]
        ref_x = (width - ref_width) // 2
        
        draw.text((ref_x, y_pos), reference, fill=accent_color, font=english_font_small)
        
        # Add bottom decorative element
        footer_y = height - margin - 40
        draw.line([(margin, footer_y), (width - margin, footer_y)], fill=accent_color, width=2)
        
        # Add Islamic pattern or decoration (simple geometric design)
        center_x = width // 2
        decoration_y = footer_y + 20
        
        # Simple decorative dots
        for i in range(5):
            x = center_x - 40 + (i * 20)
            draw.ellipse([x-3, decoration_y-3, x+3, decoration_y+3], fill=accent_color)
        
        # Save image
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"quran_verse_{timestamp}.png"
        
        # Create output directory if it doesn't exist
        os.makedirs("generated_images", exist_ok=True)
        filepath = os.path.join("generated_images", filename)
        
        image.save(filepath, "PNG", quality=95)
        logger.info(f"Image saved: {filepath}")
        
        return filepath
        
    except Exception as e:
        logger.error(f"Error generating image: {e}")
        return None

def test_image_generation():
    """Test function for image generation"""
    test_data = {
        'arabic_text': 'بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ',
        'english_text': 'In the name of Allah, the Entirely Merciful, the Especially Merciful.',
        'surah': 1,
        'ayah': 1,
        'surah_name_arabic': 'الفاتحة',
        'surah_name_english': 'Al-Fatihah',
        'reference': 'Surah Al-Fatihah (1:1)'
    }
    
    return generate_quran_image(test_data, 'white', '1:1')

if __name__ == "__main__":
    # Test the image generation
    test_path = test_image_generation()
    if test_path:
        print(f"Test image generated: {test_path}")
    else:
        print("Failed to generate test image")
