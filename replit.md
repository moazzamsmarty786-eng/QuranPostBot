# Quran Verse Generator Bot

## Overview

This is a Telegram bot that generates beautiful Islamic verse images from the Quran. The bot allows users to specify a Surah and Ayah number, then creates visually appealing images containing the Arabic text alongside English translations. The system is built with Flask for webhook handling and uses the python-telegram-bot library for Telegram integration. It fetches authentic Quranic content from the Al-Quran Cloud API and generates customizable images with different background options and aspect ratios suitable for social media sharing.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Web Framework Architecture
- **Flask Application**: Serves as the main web server handling webhook endpoints and health checks
- **Blueprint Structure**: Webhook handling is modularized using Flask blueprints for better organization
- **ProxyFix Middleware**: Configured to handle proxy headers properly for deployment environments
- **Template Engine**: Uses Jinja2 templates for rendering the web interface

### Bot Architecture
- **Telegram Bot Integration**: Built using python-telegram-bot library with webhook-based message handling
- **Conversation Handler Pattern**: Implements a state machine with three conversation states (CHOOSING_AYA, CHOOSING_BG, CHOOSING_RATIO)
- **Asynchronous Processing**: Uses asyncio for non-blocking API calls and image generation
- **Thread-based Bot Initialization**: Bot runs in a separate thread with its own event loop to avoid blocking the Flask server

### Data Processing Architecture
- **API Integration Layer**: Fetches authentic Quranic content from Al-Quran Cloud API
- **Dual Language Support**: Retrieves both Arabic text (ar.alafasy) and English translation (en.asad)
- **Error Handling**: Implements graceful degradation when translation services are unavailable
- **Data Validation**: Validates Surah (1-114) and Ayah number ranges before API calls

### Image Generation Architecture
- **PIL-based Image Processing**: Uses Python Imaging Library for creating custom verse images
- **Font Management System**: Implements fallback font loading with multiple path resolution
- **Text Wrapping Engine**: Custom Arabic text wrapping algorithm that respects RTL text flow
- **Responsive Design**: Supports multiple aspect ratios (1:1, 4:5) and background options (white/black)
- **Typography Handling**: Manages different font sizes and styles for Arabic text, translations, and metadata

### Configuration Management
- **Environment Variables**: Uses environment-based configuration for sensitive data (bot tokens, webhook URLs)
- **Logging System**: Structured logging across all modules with configurable log levels
- **Health Monitoring**: Dedicated health check endpoint for service monitoring

## External Dependencies

### APIs
- **Al-Quran Cloud API**: Primary source for authentic Quranic text and translations
  - Arabic text endpoint: `https://api.alquran.cloud/v1/ayah/{surah}:{ayah}/ar.alafasy`
  - English translation endpoint: `https://api.alquran.cloud/v1/ayah/{surah}:{ayah}/en.asad`

### Third-party Services
- **Telegram Bot API**: Core messaging platform integration requiring bot token authentication
- **Webhook Infrastructure**: Requires external webhook URL for receiving Telegram updates

### Python Libraries
- **Flask**: Web framework for handling HTTP requests and webhooks
- **python-telegram-bot**: Official Telegram bot API wrapper with async support
- **Pillow (PIL)**: Image processing library for generating verse graphics
- **aiohttp**: Async HTTP client for API calls
- **Werkzeug**: WSGI utilities including ProxyFix middleware

### Font Dependencies
- **Custom Font System**: Expects Islamic/Arabic fonts in `/fonts/` directory
- **Fallback Mechanism**: Gracefully degrades to system fonts when custom fonts unavailable

### Deployment Requirements
- **Environment Variables**: TELEGRAM_BOT_TOKEN, WEBHOOK_URL, SESSION_SECRET, PORT
- **Static Assets**: CSS and font files served through Flask's static file system
- **Template Files**: HTML templates for web interface rendering