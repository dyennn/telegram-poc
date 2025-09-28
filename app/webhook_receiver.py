import os
import requests
from flask import Flask, request, jsonify
from conversation_manager import ConversationManager
from send_message import send_text_message

app = Flask(__name__)
conv = ConversationManager()

# Import socketio from teacher_tools for broadcasting
def broadcast_message(chat_id, message):
    """Broadcast new message to WebSocket clients"""
    try:
        # Send to teacher tools WebSocket
        response = requests.post('http://localhost:5100/broadcast_message', 
                               json={'chat_id': chat_id, 'message': message},
                               timeout=1)
    except:
        pass  # Ignore if teacher tools is not running

# Health check endpoint
@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint for monitoring."""
    return jsonify({"status": "ok", "service": "telegram-webhook"}), 200

# Telegram webhook endpoint
@app.route("/webhook", methods=["POST"])
def webhook():
    """
    Handle incoming Telegram webhook updates.
    
    Processes incoming messages from students and stores them in the conversation manager.
    Sends an acknowledgment message back to the student.
    """
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No JSON data received"}), 400
        
        # Handle message updates
        if "message" in data:
            msg = data["message"]
            chat = msg.get("chat", {})
            chat_id = chat.get("id")
            from_user = msg.get("from", {})
            sender_name = from_user.get("username") or from_user.get("first_name") or str(from_user.get("id"))
            text = msg.get("text", "")
            
            if not chat_id:
                return jsonify({"error": "No chat_id found"}), 400
            
            # Handle /start command
            if text == "/start":
                welcome_msg = (
                    f"Hello {sender_name}! Welcome to the Student-Teacher messaging system. "
                    "Send me any message and I'll make sure your teacher receives it."
                )
                send_text_message(chat_id, welcome_msg)
                conv.new_message(chat_id=str(chat_id), sender="system", text="/start command received")
                return jsonify({"status": "ok", "action": "start_handled"}), 200
            
            # Skip empty messages
            if not text.strip():
                return jsonify({"status": "ok", "action": "empty_message_ignored"}), 200
            
            # Store the student message
            conv.new_message(chat_id=str(chat_id), sender="student", text=text)
            
            # Broadcast new message for real-time updates
            message_data = {
                'sender': 'student',
                'text': text,
                'ts': int(__import__('time').time())
            }
            broadcast_message(str(chat_id), message_data)
            
            # Check if student has an assigned teacher
            teacher_id = conv.get_teacher_for(str(chat_id))
            if teacher_id:
                print(f"📩 New message from student {chat_id} (assigned to teacher {teacher_id}): {text}")
            else:
                print(f"📩 New message from unassigned student {chat_id}: {text}")
                # For POC, auto-assign to teacher1
                conv.assign_teacher("teacher1", str(chat_id))
                print(f"📋 Auto-assigned student {chat_id} to teacher1")
            
            # Send acknowledgment to student
            ack_message = "Thanks — your message has been received. A teacher will reply shortly."
            send_text_message(chat_id, ack_message)
            
            return jsonify({"status": "ok", "action": "message_processed"}), 200
        
        # Handle other update types (edited messages, etc.)
        elif "edited_message" in data:
            print("📝 Received edited message (ignored for POC)")
            return jsonify({"status": "ok", "action": "edited_message_ignored"}), 200
        
        else:
            print(f"🤔 Received unknown update type: {list(data.keys())}")
            return jsonify({"status": "ok", "action": "unknown_update_ignored"}), 200
            
    except Exception as e:
        print(f"❌ Error processing webhook: {e}")
        return jsonify({"error": "Internal server error"}), 500

@app.route("/", methods=["GET"])
def root():
    """Root endpoint with basic info."""
    return jsonify({
        "service": "Telegram Student-Teacher Bot",
        "status": "running",
        "endpoints": {
            "health": "/health",
            "webhook": "/webhook"
        }
    })

if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    host = os.getenv("WEBHOOK_HOST", "0.0.0.0")
    port = int(os.getenv("WEBHOOK_PORT", "5000"))
    
    print(f"🚀 Starting Telegram webhook receiver on {host}:{port}")
    print(f"📡 Webhook endpoint: http://{host}:{port}/webhook")
    print(f"❤️  Health check: http://{host}:{port}/health")
    
    app.run(host=host, port=port, debug=True)