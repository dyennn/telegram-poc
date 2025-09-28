#!/usr/bin/env python3
"""
Setup and testing helper script for Telegram POC.
Run this after setting up your bot token to verify everything works.
"""

import os
import sys
import requests
import time
from pathlib import Path

# Add app directory to path so we can import modules
sys.path.append(str(Path(__file__).parent / 'app'))

try:
    from token_manager import get_bot_token
    from send_message import send_text_message
    from conversation_manager import ConversationManager
except ImportError as e:
    print(f"❌ Error importing modules: {e}")
    print("Make sure you're running this from the project root directory.")
    sys.exit(1)

def check_bot_token():
    """Verify bot token is configured and valid."""
    print("🔑 Checking bot token...")
    
    try:
        token = get_bot_token()
        print(f"✅ Bot token loaded (length: {len(token)})")
        
        # Test token validity
        url = f"https://api.telegram.org/bot{token}/getMe"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            bot_info = response.json()
            if bot_info.get('ok'):
                bot = bot_info['result']
                print(f"✅ Bot token is valid!")
                print(f"   Bot name: {bot['first_name']}")
                print(f"   Username: @{bot['username']}")
                return True
            else:
                print(f"❌ Bot API returned error: {bot_info}")
                return False
        else:
            print(f"❌ Failed to verify bot token (HTTP {response.status_code})")
            return False
            
    except Exception as e:
        print(f"❌ Error checking bot token: {e}")
        return False

def check_database():
    """Verify database setup works."""
    print("\n💾 Checking database setup...")
    
    try:
        conv = ConversationManager()
        
        # Test basic operations
        test_chat_id = "test_chat_123"
        test_teacher = "test_teacher"
        
        conv.new_message(test_chat_id, "student", "Test message")
        conv.assign_teacher(test_teacher, test_chat_id)
        
        messages = conv.get_messages(test_chat_id)
        teacher = conv.get_teacher_for(test_chat_id)
        students = conv.get_students_for_teacher(test_teacher)
        
        if messages and teacher == test_teacher and test_chat_id in students:
            print("✅ Database operations working correctly")
            return True
        else:
            print("❌ Database test failed")
            return False
            
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def check_services():
    """Check if webhook receiver and teacher tools are running."""
    print("\n🌐 Checking services...")
    
    services = [
        ("Webhook Receiver", "http://localhost:5000/health"),
        ("Teacher Tools", "http://localhost:5100/health")
    ]
    
    results = []
    for name, url in services:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {name} is running")
                results.append(True)
            else:
                print(f"❌ {name} returned HTTP {response.status_code}")
                results.append(False)
        except requests.exceptions.ConnectionError:
            print(f"❌ {name} is not running (connection refused)")
            results.append(False)
        except Exception as e:
            print(f"❌ Error checking {name}: {e}")
            results.append(False)
    
    return all(results)

def interactive_test():
    """Interactive test mode for sending messages."""
    print("\n🧪 Interactive Test Mode")
    print("Enter a chat ID to send a test message, or 'quit' to exit:")
    
    while True:
        chat_id = input("\nChat ID (or 'quit'): ").strip()
        if chat_id.lower() == 'quit':
            break
            
        if not chat_id:
            continue
            
        message = input("Message (or press Enter for default): ").strip()
        if not message:
            message = f"Test message from setup script at {time.strftime('%H:%M:%S')}"
        
        try:
            result = send_text_message(chat_id, message)
            print(f"✅ Message sent successfully! Message ID: {result['result']['message_id']}")
        except Exception as e:
            print(f"❌ Failed to send message: {e}")

def main():
    """Main setup verification function."""
    print("🚀 Telegram POC Setup Verification")
    print("=" * 50)
    
    # Check environment file
    env_file = Path(".env")
    if not env_file.exists():
        print("❌ .env file not found!")
        print("   Copy .env.example to .env and configure your bot token")
        return False
    else:
        print("✅ .env file found")
    
    # Load environment variables
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("✅ Environment variables loaded")
    except ImportError:
        print("⚠️  python-dotenv not installed, using system environment")
    except Exception as e:
        print(f"❌ Error loading environment: {e}")
    
    # Run checks
    all_good = True
    all_good &= check_bot_token()
    all_good &= check_database()
    
    # Optional service check
    services_running = check_services()
    if not services_running:
        print("\n⚠️  Services are not running. Start them with:")
        print("   Terminal 1: uv run python app/webhook_receiver.py")
        print("   Terminal 2: uv run python app/teacher_tools.py")
    
    # Summary
    print("\n" + "=" * 50)
    if all_good:
        print("🎉 Setup verification completed successfully!")
        
        if services_running:
            print("\n✅ All systems are ready!")
            print("📱 Your bot is ready to receive messages")
            print("🎓 Teacher tools are available at: http://localhost:5100")
            
            # Offer interactive testing
            test = input("\nWould you like to test sending a message? (y/n): ").strip().lower()
            if test == 'y':
                interactive_test()
        else:
            print("\n🔧 Start the services to complete setup")
            
    else:
        print("❌ Setup verification failed!")
        print("   Please check the errors above and fix them.")
        return False
    
    print("\n📖 For more information, see README.md")
    print("🔧 For API examples, see docs/curl_examples.md")
    
    return True

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Setup verification cancelled by user")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)