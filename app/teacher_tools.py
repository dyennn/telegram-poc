import os
from flask import Flask, request, jsonify, render_template_string
from flask_socketio import SocketIO, emit
from conversation_manager import ConversationManager
from send_message import send_text_message
from email_service import email_service
import threading
import time

teacher_app = Flask(__name__)
teacher_app.config['SECRET_KEY'] = 'telegram-poc-secret-key'
socketio = SocketIO(teacher_app, cors_allowed_origins="*")
conv = ConversationManager()

@teacher_app.route("/", methods=["GET"])
def root():
    """Root endpoint with API documentation."""
    return jsonify({
        "service": "Teacher Tools API",
        "version": "1.0.0",
        "endpoints": {
            "login": "POST /login",
            "list_students": "GET /teacher/<teacher_id>/students",
            "get_messages": "GET /teacher/<teacher_id>/messages/<chat_id>",
            "send_reply": "POST /teacher/<teacher_id>/reply",
            "assign_student": "POST /teacher/<teacher_id>/assign",
            "add_student_by_email": "POST /teacher/<teacher_id>/add-student",
            "verify_email": "POST /verify-email",
            "get_email_students": "GET /teacher/<teacher_id>/email-students",
            "all_students": "GET /students"
        }
    })

@teacher_app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "ok", "service": "teacher-tools"}), 200

@teacher_app.route("/login", methods=["POST"])
def login():
    """
    Authenticate a user (teacher, student, or admin).
    
    Expected JSON body:
        {
            "username": "username_or_email",
            "password": "password",
            "role": "teacher|student|admin"
        }
        
    Returns:
        JSON: User information if authentication successful
    """
    try:
        body = request.get_json()
        
        if not body:
            return jsonify({"error": "JSON body required"}), 400
        
        username = body.get("username")
        password = body.get("password")
        role = body.get("role", "student")
        
        if not username or not password:
            return jsonify({"error": "Username and password are required"}), 400
        
        # Demo users for POC
        demo_users = {
            "teacher": [
                {"username": "teacher1", "password": "demo", "name": "Alice Johnson"},
                {"username": "teacher2", "password": "demo", "name": "Bob Smith"}
            ],
            "student": [
                {"username": "student1", "password": "demo", "name": "Charlie Brown", "chat_id": "5757551007"},
                {"username": "student2", "password": "demo", "name": "Diana Wilson", "chat_id": "987654321"}
            ],
            "admin": [
                {"username": "admin", "password": "demo", "name": "System Admin"}
            ]
        }
        
        # Check demo users first
        if role in demo_users:
            user = next((u for u in demo_users[role] if u["username"] == username and u["password"] == password), None)
            if user:
                return jsonify({
                    "id": user["username"],
                    "name": user["name"],
                    "role": role,
                    "chat_id": user.get("chat_id"),
                    "authenticated": True
                }), 200
        
        # For students, also check verified email students
        if role == "student" and password == "demo":
            # Check if username is a verified email
            student_info = conv.get_student_by_email(username)
            if student_info and student_info["verified"]:
                return jsonify({
                    "id": student_info["email"],
                    "name": student_info["email"].split("@")[0],  # Use email prefix as name
                    "role": "student",
                    "chat_id": student_info.get("chat_id"),
                    "email_verified": True,
                    "authenticated": True
                }), 200
        
        return jsonify({"error": "Invalid credentials"}), 401
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@teacher_app.route("/teacher/<teacher_id>/students", methods=["GET"])
def list_students(teacher_id):
    """
    List all students assigned to a teacher.
    
    Args:
        teacher_id (str): The teacher identifier
        
    Returns:
        JSON: List of students with their chat IDs and recent message info
    """
    try:
        students = conv.get_students_for_teacher(teacher_id)
        student_info = []
        
        for chat_id in students:
            messages = conv.get_messages(chat_id)
            last_message = messages[-1] if messages else None
            
            student_info.append({
                "chat_id": chat_id,
                "message_count": len(messages),
                "last_message": last_message
            })
        
        return jsonify({
            "teacher_id": teacher_id,
            "student_count": len(students),
            "students": student_info
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@teacher_app.route("/teacher/<teacher_id>/messages/<chat_id>", methods=["GET"])
def get_messages(teacher_id, chat_id):
    """
    Get all messages for a specific student.
    
    Args:
        teacher_id (str): The teacher identifier (for authorization)
        chat_id (str): The student's chat ID
        
    Returns:
        JSON: All messages in the conversation
    """
    try:
        # Verify teacher has access to this student
        assigned_teacher = conv.get_teacher_for(chat_id)
        if assigned_teacher != teacher_id:
            return jsonify({"error": "Access denied - student not assigned to this teacher"}), 403
        
        messages = conv.get_messages(chat_id)
        
        return jsonify({
            "teacher_id": teacher_id,
            "chat_id": chat_id,
            "message_count": len(messages),
            "messages": messages
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@teacher_app.route("/teacher/<teacher_id>/reply", methods=["POST"])
def teacher_reply(teacher_id):
    """
    Send a reply from teacher to student.
    
    Expected JSON body:
    {
        "chat_id": "123456789",
        "text": "Your reply message here"
    }
    
    Args:
        teacher_id (str): The teacher identifier
        
    Returns:
        JSON: Status of the reply operation
    """
    try:
        body = request.get_json()
        
        if not body:
            return jsonify({"error": "JSON body required"}), 400
        
        chat_id = body.get("chat_id")
        text = body.get("text")
        
        if not chat_id or not text:
            return jsonify({"error": "Both 'chat_id' and 'text' fields are required"}), 400
        
        # Verify teacher has access to this student
        assigned_teacher = conv.get_teacher_for(str(chat_id))
        if assigned_teacher != teacher_id:
            return jsonify({"error": "Access denied - student not assigned to this teacher"}), 403
        
        # Send message to student via Telegram
        telegram_result = send_text_message(chat_id, text)
        
        # Store message in conversation history
        conv.new_message(chat_id=str(chat_id), sender=f"teacher:{teacher_id}", text=text)
        
        # Emit real-time update to connected clients
        socketio.emit('new_message', {
            'chat_id': str(chat_id),
            'message': {
                'sender': f"teacher:{teacher_id}",
                'text': text,
                'ts': int(time.time())
            }
        })
        
        return jsonify({
            "status": "sent",
            "teacher_id": teacher_id,
            "chat_id": str(chat_id),
            "message": text,
            "telegram_result": telegram_result
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@teacher_app.route("/teacher/<teacher_id>/assign", methods=["POST"])
def assign_student(teacher_id):
    """
    Assign a student to a teacher.
    
    Expected JSON body:
    {
        "chat_id": "123456789"
    }
    
    Args:
        teacher_id (str): The teacher identifier
        
    Returns:
        JSON: Status of the assignment operation
    """
    try:
        body = request.get_json()
        
        if not body:
            return jsonify({"error": "JSON body required"}), 400
        
        chat_id = body.get("chat_id")
        
        if not chat_id:
            return jsonify({"error": "'chat_id' field is required"}), 400
        
        # Assign student to teacher
        conv.assign_teacher(teacher_id, str(chat_id))
        
        return jsonify({
            "status": "assigned",
            "teacher_id": teacher_id,
            "chat_id": str(chat_id)
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@teacher_app.route("/teacher/<teacher_id>/add-student", methods=["POST"])
def add_student_by_email(teacher_id):
    """
    Add a student by email address with email verification.
    
    Args:
        teacher_id (str): The teacher identifier
        
    Expected JSON body:
        {
            "email": "student@example.com",
            "teacher_name": "Mr. Smith" (optional)
        }
        
    Returns:
        JSON: Status of the email sending operation
    """
    try:
        body = request.get_json()
        
        if not body:
            return jsonify({"error": "JSON body required"}), 400
        
        email = body.get("email")
        teacher_name = body.get("teacher_name", f"Teacher {teacher_id}")
        
        if not email:
            return jsonify({"error": "'email' field is required"}), 400
        
        # Validate email format (basic validation)
        import re
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            return jsonify({"error": "Invalid email format"}), 400
        
        # Check if email already exists
        existing_student = conv.get_student_by_email(email)
        if existing_student and existing_student["verified"]:
            return jsonify({
                "error": "Student email already verified and registered"
            }), 409
        
        # Add student and get verification token
        verification_token = conv.add_student_by_email(teacher_id, email)
        
        # Send verification email
        email_sent = email_service.send_verification_email(
            email, 
            verification_token, 
            teacher_name
        )
        
        if email_sent:
            return jsonify({
                "status": "email_sent",
                "email": email,
                "teacher_id": teacher_id,
                "message": "Verification email sent to student"
            }), 200
        else:
            return jsonify({
                "status": "email_failed",
                "email": email,
                "teacher_id": teacher_id,
                "message": "Failed to send verification email"
            }), 500
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@teacher_app.route("/verify-email", methods=["POST"])
def verify_student_email():
    """
    Verify a student's email using verification token.
    
    Expected JSON body:
        {
            "token": "verification_token",
            "chat_id": "optional_telegram_chat_id"
        }
        
    Returns:
        JSON: Verification status and student information
    """
    try:
        body = request.get_json()
        
        if not body:
            return jsonify({"error": "JSON body required"}), 400
        
        token = body.get("token")
        chat_id = body.get("chat_id")
        
        if not token:
            return jsonify({"error": "'token' field is required"}), 400
        
        # Verify email
        verification_result = conv.verify_student_email(token, chat_id)
        
        if not verification_result:
            return jsonify({
                "error": "Invalid or expired verification token"
            }), 400
        
        # Send welcome email
        if verification_result.get("email"):
            email_service.send_welcome_email(verification_result["email"])
        
        return jsonify({
            "status": "verified",
            "student": verification_result,
            "message": "Email successfully verified"
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@teacher_app.route("/teacher/<teacher_id>/email-students", methods=["GET"])
def get_email_students(teacher_id):
    """
    Get all students (by email) assigned to a teacher.
    
    Args:
        teacher_id (str): The teacher identifier
        
    Returns:
        JSON: List of students with email verification status
    """
    try:
        students = conv.get_students_by_teacher_email(teacher_id)
        
        return jsonify({
            "teacher_id": teacher_id,
            "student_count": len(students),
            "students": students
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@teacher_app.route("/students", methods=["GET"])
def all_students():
    """
    Get all students who have sent messages (for admin/assignment purposes).
    
    Returns:
        JSON: List of all students with assignment status
    """
    try:
        all_student_chats = conv.get_all_students()
        students = []
        
        for chat_id in all_student_chats:
            assigned_teacher = conv.get_teacher_for(chat_id)
            messages = conv.get_messages(chat_id)
            last_message = messages[-1] if messages else None
            
            students.append({
                "chat_id": chat_id,
                "assigned_teacher": assigned_teacher,
                "message_count": len(messages),
                "last_message": last_message
            })
        
        return jsonify({
            "total_students": len(students),
            "students": students
        }), 200
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@teacher_app.route("/broadcast_message", methods=["POST"])
def broadcast_message_endpoint():
    """Internal endpoint for broadcasting WebSocket messages"""
    try:
        data = request.get_json()
        chat_id = data.get('chat_id')
        message = data.get('message')
        
        if chat_id and message:
            socketio.emit('new_message', {
                'chat_id': str(chat_id),
                'message': message
            })
            return jsonify({"status": "broadcasted"}), 200
        else:
            return jsonify({"error": "Missing chat_id or message"}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# WebSocket event handlers
@socketio.on('connect')
def handle_connect():
    print('Client connected to WebSocket')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected from WebSocket')

@socketio.on('join_teacher')
def handle_join_teacher(data):
    teacher_id = data.get('teacher_id')
    print(f'Teacher {teacher_id} joined WebSocket room')

@socketio.on('join_student')
def handle_join_student(data):
    chat_id = data.get('chat_id')
    print(f'Student {chat_id} joined WebSocket room')

# Function to broadcast new messages to all connected clients
def broadcast_new_message(chat_id, message):
    socketio.emit('new_message', {
        'chat_id': str(chat_id),
        'message': message
    })

if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    port = int(os.getenv("TEACHER_PORT", "5100"))
    host = "0.0.0.0"
    
    print(f"🎓 Starting Teacher Tools API with WebSocket on {host}:{port}")
    print(f"📚 API Documentation: http://{host}:{port}/")
    print(f"❤️  Health check: http://{host}:{port}/health")
    print(f"🔌 WebSocket available for real-time updates")
    
    socketio.run(teacher_app, host=host, port=port, debug=True)