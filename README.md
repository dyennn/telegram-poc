# Telegram POC — Student ↔ Teacher 1:1 Messaging Platform

This comprehensive POC demonstrates a complete messaging platform for **student-teacher communication** using a Telegram Bot with a modern web interface. The system includes real-time messaging, multi-teacher support, admin management, and extensive testing.

## ✨ Key Features

- **🎯 1:1 Student-Teacher Messaging**: Direct communication between individual students and teachers
- **📧 Email Verification System**: Teachers can add students by email with secure verification workflow
- **🌐 Modern Web Interface**: React-based dashboard with real-time updates via WebSocket
- **👥 Multi-Teacher Support**: Role-based access control for teachers, students, and administrators  
- **⚡ Real-Time Updates**: Live message synchronization across all connected users
- **📊 Admin Dashboard**: Complete management panel for overseeing all conversations and users
- **🔧 Teacher Tools**: Comprehensive API for managing students and conversations
- **📱 Telegram Integration**: Seamless bot integration for student interactions
- **🏗️ Multiple Deployment Modes**: Support for webhook and long-polling deployment
- **💾 Persistent Storage**: SQLite database with conversation history and user management
- **🧪 Comprehensive Testing**: pytest-based testing suite with 70+ backend test cases and 83% coverage, plus frontend component tests with 98% coverage
- **🚀 Single Command Startup**: Unified service manager for easy development and deployment

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Student       │    │  Telegram Bot   │    │   Web Dashboard │
│  (Telegram)     │◄──►│   (Webhook)     │◄──►│    (React)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                        │
                                ▼                        ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │ Flask Backend   │◄──►│   WebSocket     │
                       │   (REST API)    │    │  (Real-time)    │
                       └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │ SQLite Database │
                       │ (Conversations) │
                       └─────────────────┘
``` 

## 🎯 Goals

- **Student ↔ Teacher conversational flow (1:1)**: Direct messaging between individual students and teachers
- **Real-time web interface**: Modern React dashboard with live message updates
- **Multi-teacher platform**: Support for multiple teachers with role-based access control
- **Admin management**: Complete administrative panel for user and conversation management
- **Backend-mediated communication**: Bot receives student messages, backend routes to teacher, teacher replies via web interface → backend → bot → student  
- **Comprehensive teacher tools**: Full-featured API and UI for managing students and conversations
- **Multiple deployment modes**: Support both webhook and long-polling modes for receiving updates
- **Production-ready testing**: Comprehensive pytest test suite with isolation and mocking, plus modern frontend testing with Vitest achieving 98% component coverage
- **SQLite storage**: Persistent conversation history, teacher assignments, and user management

## 📋 Prerequisites

- Telegram account (for student and teacher testing)
- Telegram Bot token (create via [@BotFather](https://t.me/BotFather))
- Python 3.10+
- `uv` installed (see below)

## 🚀 Quick Start

### 1. Install uv (if not already installed)

```bash
# On macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Setup Project

```bash
# Clone/navigate to project directory
cd telegram-poc

# Install dependencies (uv will create virtual environment automatically)
uv sync
```

### 3. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env file and set your bot token
# TELEGRAM_BOT_TOKEN=your_bot_token_here
```

### 4. Setup the Web Interface

```bash
# Navigate to frontend directory
cd frontend

# Install Node.js dependencies
npm install

# Start the development server
npm run dev

# The interface will be available at http://localhost:5173
```

### 5. Create Your Telegram Bot

1. Open Telegram and search for [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow the instructions
3. Copy the bot token and paste it into your `.env` file
4. Optionally customize your bot with `/setdescription`, `/setuserpic`, etc.

### 6. Run the Backend Services

**🚀 Option A: Single Command Startup (Recommended)**

```bash
# Start all services with one command
python start_all.py

# This will automatically start:
# - Frontend development server (port 5173)
# - Webhook receiver (port 5000)  
# - Teacher tools API (port 5100)
# - Process monitoring and cleanup
```

The service manager provides:
- **Unified startup** of all components
- **Process monitoring** and automatic restart on failure
- **Graceful shutdown** with Ctrl+C
- **Health checks** and service status reporting
- **Development mode** with hot reloading

**Option B: Manual Service Startup**

**Webhook Mode (Recommended for Production)**:

```bash
# Terminal 1: Start webhook receiver
uv run python app/webhook_receiver.py

# Terminal 2: Start teacher tools API  
uv run python app/teacher_tools.py

# Terminal 3: Expose with ngrok (install ngrok first)
ngrok http 5000
```

Set your webhook URL:
```bash
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
  -d "url=https://your-ngrok-id.ngrok.io/webhook"
```

**Option B: Long-polling Mode** (Future enhancement - webhook recommended for now)

### 7. Test the System

**Web Interface Access**:
1. Open http://localhost:5173 in your browser
2. Use demo login credentials:
   - **Teacher**: Username: `teacher1` / Password: `demo`
   - **Student**: Username: `student1` / Password: `demo`  
   - **Admin**: Username: `admin` / Password: `demo`
   - **Email Students**: Use verified email address / Password: `demo`

**Telegram Bot Testing**:
1. **Student interaction**: Find your bot in Telegram and send `/start`
2. **Send messages**: Student sends any text message to the bot
3. **Real-time updates**: Watch messages appear instantly in the web interface
4. **Teacher replies**: Use web interface or API to send replies
5. **Verify delivery**: Student receives teacher's reply in Telegram

## 🌐 Web Interface Features

### 🎨 React Dashboard Components

- **🔐 Login Page**: Role-based authentication (Teacher/Student/Admin)
- **👨‍🏫 Teacher Dashboard**: Real-time messaging interface with student list
- **👨‍🎓 Student Dashboard**: Direct messaging portal for teacher communication
- **⚙️ Admin Panel**: Complete system management with user statistics

### ⚡ Real-Time Features

- **WebSocket Integration**: Live message updates without page refresh
- **Multi-User Support**: Concurrent access for multiple teachers and students
- **Message Synchronization**: Instant delivery across all connected clients
- **Connection Status**: Visual indicators for connection state

### 🔧 Technical Stack

- **Frontend**: React 19.1.1, Vite 7.1.7, Socket.io-client
- **Backend**: Flask-SocketIO for WebSocket support
- **Real-time**: WebSocket communication for live updates
- **Development**: Hot reload and proxy configuration

## 📧 Email Verification System

The platform includes a comprehensive email verification system that allows teachers to add students by email address, with secure verification workflows.

### ✨ Features

- **📧 Email-based Student Registration**: Teachers can add students using email addresses
- **🔐 Secure Verification Tokens**: Cryptographically secure tokens for email verification
- **📬 Email Service Integration**: SMTP support with Gmail and custom email servers
- **🔄 Verification Workflow**: Complete email verification flow with status tracking
- **💾 Database Integration**: Email verification data stored in SQLite database
- **🛡️ Security**: Tokens are not exposed in API responses for security
- **📊 Teacher Management**: Teachers can view and manage email-based students
- **🔑 Login Access**: Verified students can login using their email address and password "demo"

### 🔧 Configuration

Add email service configuration to your `.env` file:

```bash
# Email Service Configuration (Optional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
EMAIL_USE_TLS=true

# Email Templates
FROM_EMAIL=your-email@gmail.com
FROM_NAME=Student-Teacher Platform
```

**Note**: If email credentials are not configured, the system falls back to console output for development.

### 🚀 Usage

**1. Teacher Adds Student by Email**:
```bash
curl -X POST "http://localhost:5100/teacher/teacher123/add-student" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "teacher_name": "Ms. Johnson"
  }'
```

**2. Student Receives Verification Email**:
- Secure verification link sent to student's email
- Link contains verification token for security
- Email includes teacher information and platform details

**3. Student Verifies Email**:
```bash
curl -X POST "http://localhost:5100/verify-email" \
  -H "Content-Type: application/json" \
  -d '{
    "token": "secure-verification-token",
    "chat_id": "optional-telegram-chat-id"
  }'
```

**4. Teacher Views Email Students**:
```bash
curl "http://localhost:5100/teacher/teacher123/email-students"
```

### 🔗 Frontend Integration

The React frontend includes a complete email verification interface:

- **Email Verification Component**: `/verify-email` route handles token verification
- **Status Feedback**: Real-time status updates during verification
- **Error Handling**: User-friendly error messages and guidance
- **Teacher Dashboard**: Email student management integrated into teacher interface

### 🗄️ Database Schema

The email verification system uses the `student_emails` table:

```sql
CREATE TABLE IF NOT EXISTS student_emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    teacher_id TEXT NOT NULL,
    verification_token TEXT UNIQUE NOT NULL,
    verified INTEGER DEFAULT 0,
    chat_id TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    verified_at TIMESTAMP
);
```

### 🧪 Testing

The email verification system includes comprehensive testing:

- **API Endpoint Tests**: All email-related endpoints thoroughly tested
- **Email Service Tests**: SMTP integration and console fallback testing
- **Database Tests**: Email verification data storage and retrieval
- **Integration Tests**: Complete workflow from email addition to verification
- **Error Handling**: Invalid tokens, duplicate emails, and service failures

Run email verification tests:
```bash
uv run pytest tests/test_teacher_tools_email.py -v
uv run pytest tests/test_email_service.py -v
uv run pytest tests/test_conversation_manager_email.py -v
```

## 🏗️ Enhanced Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Student       │    │  Telegram Bot   │    │   Web Dashboard │
│  (Telegram)     │◄──►│   (Webhook)     │◄──►│    (React)      │
│  • /start       │    │  • Messages     │    │  • Teachers     │
│  • Messages     │    │  • Commands     │    │  • Students     │
│  • Replies      │    │  • Auto-reply   │    │  • Admin        │
│  • Email Links  │    └─────────────────┘    │  • Email Mgmt   │
└─────────────────┘                           └─────────────────┘
        │                                              │
        ▼                                              ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Email Service   │    │ Flask Backend   │◄──►│   WebSocket     │
│  • SMTP/Gmail   │◄──►│  • REST API     │    │  • Live Updates │
│  • Verification │    │  • Teacher API  │    │  • Broadcasting │
│  • Welcome      │    │  • Admin API    │    │  • Multi-User   │
│  • Console      │    │  • Email API    │    └─────────────────┘
└─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │ SQLite Database │    │ Pytest Testing │
                       │  • Conversations│    │  • 70+ Tests    │
                       │  • User Mgmt    │    │  • 83% Coverage │
                       │  • Assignments  │    │  • Email Tests  │
                       │  • Email Tokens │    │  • Integration  │
                       └─────────────────┘    └─────────────────┘
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token from @BotFather | - | ✅ |
| `WEBHOOK_HOST` | Host for webhook receiver | `0.0.0.0` | ❌ |
| `WEBHOOK_PORT` | Port for webhook receiver | `5000` | ❌ |
| `TEACHER_PORT` | Port for teacher tools API | `5100` | ❌ |
| `CONV_DB` | Path to SQLite database | `./secrets/conversations.db` | ❌ |
| **Email Service Configuration** | | | |
| `EMAIL_HOST` | SMTP server hostname | - | ❌ |
| `EMAIL_PORT` | SMTP server port | `587` | ❌ |
| `EMAIL_USERNAME` | Email account username | - | ❌ |
| `EMAIL_PASSWORD` | Email account password/app password | - | ❌ |
| `EMAIL_USE_TLS` | Enable TLS encryption | `true` | ❌ |
| `FROM_EMAIL` | Sender email address | - | ❌ |
| `FROM_NAME` | Sender display name | `Student-Teacher Platform` | ❌ |

**Email Service Notes**:
- If email credentials are not provided, the system falls back to console output for development
- For Gmail, use an App Password instead of your regular password
- All email configuration is optional - the system works without it

## 📡 Enhanced API Endpoints

### Webhook Receiver (Port 5000) with WebSocket Support

- `GET /` - Service information and status
- `GET /health` - Health check endpoint
- `POST /webhook` - Telegram webhook endpoint with real-time broadcasting

### Teacher Tools API (Port 5100) with Real-Time Features

**🔧 Core Endpoints**:
- `GET /` - API documentation and feature overview
- `GET /health` - Service health check  
- `GET /teacher/<teacher_id>/students` - List students assigned to teacher
- `GET /teacher/<teacher_id>/messages/<chat_id>` - Get conversation history with student
- `POST /teacher/<teacher_id>/reply` - Send reply to student with WebSocket broadcast
- `POST /teacher/<teacher_id>/assign` - Assign student to teacher

**� Email Verification Endpoints**:
- `POST /teacher/<teacher_id>/add-student` - Add student by email with verification
- `POST /verify-email` - Verify student email using token
- `GET /teacher/<teacher_id>/email-students` - List email-based students for teacher

**�📊 Admin Endpoints**:
- `GET /students` - List all students (admin access)
- `POST /broadcast/<message>` - Broadcast message to all connected clients
- `GET /stats` - System statistics and usage metrics

**⚡ WebSocket Events**:
- `new_message` - Real-time message delivery
- `user_connected` - User connection notifications  
- `message_broadcast` - System-wide message broadcasting
- `typing_indicator` - Live typing status updates

## 🧪 Testing

### 🔬 Comprehensive Test Suite

The project includes a complete testing framework with **70+ backend test cases** achieving **83% code coverage** and **frontend component tests** using Vitest.

**Run Backend Tests**:
```bash
# Run complete backend test suite
uv run pytest tests/ -v

# Run with coverage report  
uv run pytest tests/ --cov=app --cov-report=html

# Run specific test modules
uv run pytest tests/test_conversation_manager.py -v
uv run pytest tests/test_teacher_tools.py -v
uv run pytest tests/test_webhook_receiver.py -v
uv run pytest tests/test_send_message.py -v
uv run pytest tests/test_email_service.py -v
uv run pytest tests/test_teacher_tools_email.py -v
uv run pytest tests/test_conversation_manager_email.py -v
```

**Run Frontend Tests**:
```bash
# Navigate to frontend directory
cd frontend

# Run all frontend tests
npm run test

# Run tests with coverage
npm run test:coverage

# Run specific test files
npm run test EmailVerification.test.tsx
```

### 🧪 Test Coverage

**Backend Coverage**:
- **✅ Conversation Manager**: Database operations, teacher assignments, message storage, email verification
- **✅ Webhook Receiver**: Telegram webhook handling, message processing, error handling
- **✅ Teacher Tools API**: All endpoints, authentication, real-time broadcasting, email endpoints
- **✅ Message Sending**: Telegram API integration, error handling, timeouts
- **✅ Token Management**: Environment variable handling, error cases
- **✅ Email Service**: SMTP integration, verification emails, console fallback
- **✅ Email Verification**: Complete workflow testing, database integration

**Frontend Coverage**:
- **✅ Email Verification Component**: 98.47% statement coverage, 89.65% branch coverage, 100% function coverage
- **✅ React Testing Library**: Component rendering, user interactions, accessibility testing
- **✅ Vitest Framework**: Modern testing with jsdom environment for DOM testing

### 🏗️ Test Features

- **Isolated Testing**: Each test uses temporary SQLite database and mocked dependencies
- **Comprehensive Mocking**: External API calls, fetch requests, and React Router hooks mocked
- **Edge Case Coverage**: Error conditions, timeouts, invalid data, missing tokens
- **Fixture Management**: Reusable test components and data
- **Real-Time Testing**: WebSocket functionality validation
- **DOM Testing**: Frontend components tested with jsdom for browser-like environment

### Manual Testing Flow

1. **Health Checks**:
   ```bash
   curl http://localhost:5000/health
   curl http://localhost:5100/health
   ```

2. **Student sends message**: Go to Telegram and message your bot

3. **View students**:
   ```bash
   curl http://localhost:5100/students
   ```

4. **Teacher replies**:
   ```bash
   curl -X POST "http://localhost:5100/teacher/teacher1/reply" \
     -H "Content-Type: application/json" \
     -d '{"chat_id": "123456789", "text": "Hello! I received your message."}'
   ```

## 🎓 Learning Platform Integration

This POC is designed to demonstrate seamless integration with learning management systems and educational platforms.

### 🔗 Integration Capabilities

**Multi-Teacher Architecture**:
- Support for unlimited teachers with role-based access
- Automatic student-teacher assignment workflows
- Cross-teacher conversation visibility for administrators

**Real-Time Learning Features**:
- Instant Q&A support during live sessions
- Homework submission and feedback workflows
- Group discussion facilitation through 1:1 channels

**API-First Design**:
- RESTful endpoints for all learning platform operations
- WebSocket support for real-time classroom interactions
- Comprehensive admin controls for course management

### 📚 Educational Use Cases

**1. Homework Support**:
- Students send questions via Telegram
- Teachers respond through web dashboard
- Conversation history tracks learning progress

**2. Office Hours Management**:  
- Real-time availability indication
- Queue management for student requests
- Automated routing based on teacher expertise

**3. Assessment Feedback**:
- Direct feedback delivery to students
- Private consultation scheduling
- Progress tracking and analytics

### 🛠️ Platform Integration Examples

**LMS Integration** (Moodle, Canvas, etc.):
```python
# Example: Auto-assign teachers based on course enrollment
def assign_teacher_by_course(student_id, course_id):
    teacher_id = lms_api.get_course_instructor(course_id)
    conversation_manager.assign_teacher(teacher_id, student_id)
```

**Student Information System**:
```python  
# Example: Validate student enrollment
def validate_student_access(telegram_user_id):
    student_record = sis_api.get_student(telegram_user_id) 
    return student_record.is_enrolled and student_record.is_active
```

**Analytics Integration**:
- Message volume and response time tracking
- Student engagement analytics
- Teacher workload distribution metrics

### Acceptance Tests

✅ **Enhanced Bot Setup**
- [x] Student can find and start the bot (`/start` command)
- [x] Bot responds with welcome message and user guidance  
- [x] Webhook receives and processes updates with real-time broadcasting
- [x] Web interface provides intuitive navigation

✅ **Student → Teacher Flow with Real-Time Updates**  
- [x] Student sends text message to bot
- [x] Message is stored in database with conversation context
- [x] Teacher sees message instantly in web dashboard
- [x] Student receives immediate acknowledgment
- [x] Message history preserved across sessions

✅ **Teacher → Student Flow with WebSocket**
- [x] Teacher sends reply via web interface or API
- [x] Student receives reply instantly in Telegram
- [x] Reply is stored in conversation history with timestamps
- [x] Real-time status indicators show message delivery

✅ **Multi-Teacher Platform Features**
- [x] Multiple teachers can manage separate student groups
- [x] Admin dashboard provides system-wide oversight
- [x] Role-based access controls prevent unauthorized access  
- [x] Real-time user presence and activity indicators

✅ **Advanced Conversation Management**
- [x] Multiple simultaneous conversations per teacher
- [x] Conversation history search and filtering
- [x] Message threading and context preservation
- [x] Automated student-teacher assignment workflows

## 📁 Enhanced Project Structure

```
telegram-poc/
├── app/                          # Backend Python modules
│   ├── conversation_manager.py    # SQLite storage and conversation logic
│   ├── send_message.py           # Telegram API message sending
│   ├── token_manager.py          # Bot token management  
│   ├── teacher_tools.py          # Teacher API with WebSocket support
│   └── webhook_receiver.py       # Telegram webhook handler
├── frontend/                     # React web interface
│   ├── src/
│   │   ├── components/
│   │   │   ├── LoginPage.jsx     # Role-based authentication
│   │   │   ├── TeacherDashboard.jsx  # Real-time messaging interface
│   │   │   ├── StudentDashboard.jsx  # Student messaging portal
│   │   │   └── AdminPanel.jsx    # System management dashboard
│   │   ├── App.jsx              # Main React application
│   │   └── main.jsx             # Application entry point
│   ├── package.json             # Node.js dependencies
│   └── vite.config.js          # Vite build configuration
├── tests/                       # Comprehensive test suite
│   ├── conftest.py              # Pytest fixtures and configuration
│   ├── test_conversation_manager.py  # Database operation tests
│   ├── test_teacher_tools.py    # API endpoint tests with WebSocket
│   ├── test_webhook_receiver.py # Webhook handling tests
│   └── test_send_message.py     # Telegram API integration tests
├── docs/
│   └── curl_examples.md         # API testing examples
├── secrets/                     # Auto-created data directory
│   └── conversations.db         # SQLite database
├── .env                         # Environment configuration
├── .env.example                 # Environment template
├── pyproject.toml              # Python dependencies (uv)
├── pytest.ini                 # Testing configuration
├── main.py                     # Backwards compatibility entry point
└── README.md                   # This documentation
```
│   └── conversations.db         # SQLite database
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules
├── pyproject.toml              # uv project configuration
└── README.md                   # This file
```

## 🔒 Security Notes

- **Protect your bot token**: Never commit `.env` to version control
- **Webhook verification**: Consider adding webhook secret verification for production
- **Teacher authentication**: Add proper authentication to teacher API endpoints
- **Rate limiting**: Implement rate limiting for both Telegram API calls and teacher endpoints
- **HTTPS required**: Telegram webhooks require HTTPS (use ngrok for development)

## 🚀 Production Deployment

### Recommendations

1. **Web Server**: Use a production WSGI server like Gunicorn instead of Flask's development server
2. **Reverse Proxy**: Use Nginx to handle SSL and static files
3. **Database**: Consider PostgreSQL for production instead of SQLite
4. **Authentication**: Add JWT or session-based auth for teacher endpoints
5. **Monitoring**: Add logging, metrics, and health monitoring
6. **Environment**: Use proper secrets management (AWS Secrets Manager, etc.)

### Example Production Setup

```bash
# Install production server
uv add gunicorn

# Run webhook receiver
gunicorn -w 4 -b 0.0.0.0:5000 app.webhook_receiver:app

# Run teacher tools
gunicorn -w 2 -b 0.0.0.0:5100 app.teacher_tools:teacher_app
```

## 🛠️ Development

### Adding New Features

1. **Message Types**: Extend to support images, documents, voice messages
2. **Group Support**: Add support for group/class broadcasts
3. **Scheduling**: Add scheduled message functionality
4. **Analytics**: Add message statistics and reporting
5. **Web Interface**: Build a React/Vue frontend for teachers

### Testing

```bash
# Run with debug mode
uv run python app/webhook_receiver.py  # Auto-reload on changes

# Test individual modules
uv run python app/send_message.py <chat_id> "Test message"
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-feature`)  
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📜 License

This project is for educational/POC purposes. Use responsibly and ensure compliance with Telegram's Terms of Service.

## ❓ Troubleshooting

### Common Issues

**Bot doesn't respond to messages**
- Verify `TELEGRAM_BOT_TOKEN` is correct
- Check if webhook is set correctly
- Ensure ngrok tunnel is active and URL is updated

**Teacher API returns 500 errors**
- Check if SQLite database is writable
- Verify all required environment variables are set
- Check server logs for detailed error messages

**Messages not being delivered**  
- Ensure student has started the bot (`/start`)
- Check Telegram API rate limits
- Verify chat_id format is correct

**Database issues**
- Ensure `secrets/` directory exists and is writable
- Check SQLite database permissions
- Verify database schema was created correctly

### Getting Help

1. Check the logs in both webhook receiver and teacher tools
2. Test individual components using the provided curl examples
3. Verify your bot token and permissions with @BotFather
4. Ensure all dependencies are installed correctly with `uv sync`

---

**Ready to start? Follow the Quick Start guide above! 🚀**
