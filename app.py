import os
import logging
from flask import Flask, render_template
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "your-secret-key-here")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Import and register webhook handler
from webhook_handler import webhook_bp
app.register_blueprint(webhook_bp)

@app.route('/')
def home():
    """Home page showing bot status"""
    return render_template('index.html')

@app.route('/health')
def health_check():
    """Health check endpoint for monitoring"""
    return {"status": "healthy", "service": "quran-bot"}, 200

# Initialize webhook on startup
def initialize_webhook():
    """Set up webhook when the app starts"""
    from webhook_handler import setup_webhook
    try:
        setup_webhook()
        logger.info("Webhook initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize webhook: {e}")

# Call initialization after app setup
with app.app_context():
    initialize_webhook()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
