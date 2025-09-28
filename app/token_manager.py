import os

def get_bot_token():
    """
    Load and validate Telegram bot token from environment variables.
    
    Returns:
        str: The bot token
        
    Raises:
        RuntimeError: If TELEGRAM_BOT_TOKEN is not set
    """
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN not set")
    return token