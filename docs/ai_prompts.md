# AI Development Prompts

This document contains ready-to-use AI prompts for extending the Telegram POC project.

## 🤖 Core Development Prompts

### Create Telegram Bot Steps
```
List exact steps to create a Telegram bot using @BotFather and get BOT_TOKEN. Include how to set webhook URL and test /start.
```

### Token Manager Enhancement
```
Create token_manager.py that loads TELEGRAM_BOT_TOKEN from env and validates presence; include helper to securely rotate token (document manual steps).
```

### Webhook Receiver Enhancement
```
Create webhook_receiver.py (Flask) that accepts Telegram updates on /webhook, extracts text messages and chat_id, and calls conversation_manager.new_message(chat_id, 'student', text). Include verification note for webhook (HTTPS/ngrok).
```

### Send Message Module
```
Create send_message.py implementing send_text_message(chat_id, text) using Telegram sendMessage endpoint with error handling.
```

### Conversation Manager  
```
Create conversation_manager.py that stores/retrieves messages in SQLite and supports assign_teacher, get_messages, teacher_reply.
```

### Teacher Tools
```
Create a small teacher_tools Flask app with endpoints to list students and send replies. Include minimal input validation.
```

## 🚀 Feature Enhancement Prompts

### Add Image Support
```
Extend the Telegram bot to handle image messages from students. Modify webhook_receiver.py to process photo updates, store image file_ids in the database, and allow teachers to view images through the API. Include error handling for unsupported formats.
```

### Long-Polling Implementation
```
Create a long-polling alternative to webhook_receiver.py that uses Telegram's getUpdates endpoint. Include proper offset management, error handling, and graceful shutdown. Make it configurable via environment variables.
```

### Message Status Tracking
```
Add message delivery and read status tracking to the conversation system. Extend the database schema to include message status (sent, delivered, read) and timestamps. Create API endpoints for teachers to see message status.
```

### Teacher Authentication
```
Add JWT-based authentication to teacher_tools.py. Create login endpoints, protect all teacher routes with token validation, and add user management for multiple teachers. Include password hashing and secure session management.
```

### Group/Class Broadcasting
```
Extend the system to support teacher broadcasting messages to multiple students (class mode). Add endpoints for creating student groups, assigning groups to teachers, and sending broadcast messages with individual delivery tracking.
```

### Real-time Web Dashboard  
```
Create a React-based web dashboard for teachers that shows real-time message updates using WebSocket connection. Include chat-style interface, student list with unread indicators, and typing notifications.
```

### Message Scheduling
```
Add scheduled message functionality allowing teachers to compose messages and schedule them for future delivery. Include a background job system using APScheduler, persistence for scheduled messages, and cancellation capabilities.
```

### Analytics and Reporting
```
Create analytics endpoints that provide insights into conversation patterns. Include message volume statistics, response time metrics, most active students, and conversation sentiment analysis using basic NLP.
```

## 🔧 Technical Enhancement Prompts

### Production Docker Setup
```
Create Docker configuration for the Telegram POC including multi-stage Dockerfile, docker-compose.yml with PostgreSQL database, Nginx reverse proxy, and environment-specific configurations for development and production.
```

### Database Migration System  
```
Implement a database migration system for SQLite/PostgreSQL that handles schema changes gracefully. Include version tracking, rollback capabilities, and automated migration running on application startup.
```

### Rate Limiting and Throttling
```
Add comprehensive rate limiting to both Telegram API calls and teacher endpoints. Implement exponential backoff for Telegram API, request throttling for teachers, and proper error handling for rate limit exceeded scenarios.
```

### Comprehensive Error Handling
```
Enhance error handling throughout the application with custom exception classes, structured logging, error reporting to external services (Sentry), and user-friendly error messages in API responses.
```

### API Documentation with OpenAPI
```
Generate comprehensive API documentation using FastAPI and OpenAPI/Swagger. Include request/response schemas, authentication requirements, example payloads, and interactive API explorer.
```

### Testing Suite
```
Create a comprehensive test suite including unit tests for all modules, integration tests for API endpoints, mock Telegram API for testing, and automated end-to-end testing scenarios.
```

### Health Monitoring and Metrics
```
Add comprehensive health monitoring with metrics collection using Prometheus, custom health checks for database and Telegram API connectivity, alerting for system issues, and performance monitoring dashboards.
```

### Security Hardening
```
Implement security best practices including request validation, SQL injection prevention, XSS protection, CSRF tokens for web endpoints, secure headers, and webhook signature verification.
```

## 🔄 Integration Prompts

### Slack Integration
```
Create a parallel Slack bot integration that works alongside the Telegram bot, allowing teachers to receive student messages in Slack and reply through Slack commands. Maintain conversation history across both platforms.
```

### Email Notification System
```
Add email notifications for teachers when new student messages arrive. Include configurable notification preferences, message digest emails, and HTML templates for professional-looking notifications.
```

### Google Classroom Integration  
```
Integrate with Google Classroom API to automatically sync student rosters, match Telegram users with classroom participants, and provide context about assignments when students ask questions.
```

### Learning Management System (LMS) Integration
```
Create webhook integrations with popular LMS platforms (Canvas, Moodle, etc.) to sync student information, pull assignment data, and provide contextual help based on current coursework.
```

### AI-Powered Response Suggestions
```
Integrate with OpenAI GPT API to provide teachers with suggested responses based on student questions, conversation context, and subject matter expertise. Include response customization and approval workflows.
```

## 📊 Analytics and AI Prompts

### Sentiment Analysis
```
Add sentiment analysis to student messages using NLTK or spaCy to help teachers identify students who may be struggling emotionally or academically. Include dashboard visualization and alert thresholds.
```

### Conversation Categorization
```
Implement automatic categorization of student questions (homework help, technical issues, administrative questions, etc.) using machine learning classification to help teachers prioritize responses.
```

### Response Time Analytics
```
Create detailed analytics on teacher response times, including average response time by teacher, time of day patterns, subject matter correlation, and student satisfaction metrics based on response speed.
```

### Predictive Student Engagement
```
Build a predictive model to identify students who are at risk of disengagement based on messaging patterns, response times, sentiment trends, and conversation frequency.
```

## 🎯 Meta-Sync Prompt

### Comprehensive Update
```
Read README.md first. After applying any changes, update README.md, env.example and code files to stay consistent, and output a diff-style summary.
```

### Architecture Review
```
Review the entire codebase architecture, identify potential improvements in code organization, suggest design patterns that would improve maintainability, and provide refactoring recommendations with implementation steps.
```

### Performance Optimization
```
Analyze the current implementation for performance bottlenecks, suggest optimizations for database queries, API response times, and memory usage. Include benchmarking strategies and performance testing approaches.
```

### Security Audit
```
Conduct a comprehensive security review of the codebase, identify potential vulnerabilities, suggest security improvements, and provide implementation guidelines for secure coding practices.
```

---

**Usage Instructions:**
1. Copy any prompt that matches your development need
2. Provide additional context about your specific requirements  
3. Include relevant code snippets if modifying existing functionality
4. Specify your preferred implementation approach (if any)

**Pro Tips:**
- Combine multiple prompts for complex features
- Always test prompts on a feature branch first
- Include error handling requirements in your prompts
- Specify coding standards and conventions to maintain consistency