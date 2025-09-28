import os
import requests
from urllib.parse import urljoin

BOT_TOKEN = None
BASE = "https://api.telegram.org/"

def _get_base_url():
    """
    Get the Telegram Bot API base URL with the bot token.
    
    Returns:
        str: The base URL for Telegram Bot API calls
        
    Raises:
        RuntimeError: If TELEGRAM_BOT_TOKEN is not set
    """
    global BOT_TOKEN
    if BOT_TOKEN is None:
        BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
        if not BOT_TOKEN:
            raise RuntimeError("TELEGRAM_BOT_TOKEN not set")
    return f"{BASE}bot{BOT_TOKEN}/"

def send_text_message(chat_id, text):
    """
    Send a text message via Telegram Bot API.
    
    Args:
        chat_id (int|str): The chat ID to send the message to
        text (str): The message text to send
        
    Returns:
        dict: The response JSON from Telegram API
        
    Raises:
        requests.HTTPError: If the API request fails
    """
    url = _get_base_url() + "sendMessage"
    payload = {"chat_id": chat_id, "text": text}
    resp = requests.post(url, json=payload, timeout=10)
    resp.raise_for_status()
    return resp.json()

# Optional main for quick testing:
if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python send_message.py <chat_id> [text]")
        sys.exit(1)
    
    chat_id = sys.argv[1]
    text = sys.argv[2] if len(sys.argv) > 2 else "Hello from bot"
    
    try:
        result = send_text_message(chat_id, text)
        print(f"Message sent successfully: {result}")
    except Exception as e:
        print(f"Error sending message: {e}")
        sys.exit(1)