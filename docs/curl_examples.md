# API Testing Examples

This document provides comprehensive curl examples and testing scenarios for the Telegram Student-Teacher POC.

## Prerequisites

- Both webhook receiver (`localhost:5000`) and teacher tools (`localhost:5100`) should be running
- Your bot token should be configured in the `.env` file
- At least one student should have messaged the bot to have test data

## Health Checks

### Check Webhook Receiver Status
```bash
curl -X GET "http://localhost:5000/health"
```

**Expected Response:**
```json
{
  "status": "ok",
  "service": "telegram-webhook"
}
```

### Check Teacher Tools Status
```bash
curl -X GET "http://localhost:5100/health"
```

**Expected Response:**
```json
{
  "status": "ok", 
  "service": "teacher-tools"
}
```

## Service Information

### Get Webhook Service Info
```bash
curl -X GET "http://localhost:5000/"
```

### Get Teacher API Documentation
```bash
curl -X GET "http://localhost:5100/"
```

## Student Management

### List All Students
```bash
curl -X GET "http://localhost:5100/students"
```

**Expected Response:**
```json
{
  "total_students": 2,
  "students": [
    {
      "chat_id": "123456789",
      "assigned_teacher": "teacher1",
      "message_count": 3,
      "last_message": {
        "sender": "student",
        "text": "Hello, I need help with homework",
        "ts": 1698765432
      }
    }
  ]
}
```

### Assign Student to Teacher
```bash
curl -X POST "http://localhost:5100/teacher/teacher1/assign" \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": "123456789"
  }'
```

**Expected Response:**
```json
{
  "status": "assigned",
  "teacher_id": "teacher1",
  "chat_id": "123456789"
}
```

## Teacher Operations

### List Students for a Teacher
```bash
curl -X GET "http://localhost:5100/teacher/teacher1/students"
```

**Expected Response:**
```json
{
  "teacher_id": "teacher1",
  "student_count": 2,
  "students": [
    {
      "chat_id": "123456789",
      "message_count": 3,
      "last_message": {
        "sender": "student", 
        "text": "I need help with math",
        "ts": 1698765432
      }
    }
  ]
}
```

### Get Conversation with Student
```bash
curl -X GET "http://localhost:5100/teacher/teacher1/messages/123456789"
```

**Expected Response:**
```json
{
  "teacher_id": "teacher1",
  "chat_id": "123456789", 
  "message_count": 4,
  "messages": [
    {
      "sender": "student",
      "text": "Hello!",
      "ts": 1698765400
    },
    {
      "sender": "teacher:teacher1",
      "text": "Hi! How can I help you?", 
      "ts": 1698765420
    },
    {
      "sender": "student",
      "text": "I need help with my math homework",
      "ts": 1698765430
    }
  ]
}
```

### Send Reply to Student
```bash
curl -X POST "http://localhost:5100/teacher/teacher1/reply" \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": "123456789",
    "text": "I would be happy to help you with your math homework! What specific topic are you struggling with?"
  }'
```

**Expected Response:**
```json
{
  "status": "sent",
  "teacher_id": "teacher1", 
  "chat_id": "123456789",
  "message": "I would be happy to help you with your math homework! What specific topic are you struggling with?",
  "telegram_result": {
    "ok": true,
    "result": {
      "message_id": 123,
      "from": {...},
      "chat": {...},
      "date": 1698765440,
      "text": "I would be happy to help you with your math homework! What specific topic are you struggling with?"
    }
  }
}
```

## Error Scenarios

### Invalid Teacher Access
```bash
curl -X GET "http://localhost:5100/teacher/teacher2/messages/123456789"
```

**Expected Response (403):**
```json
{
  "error": "Access denied - student not assigned to this teacher"
}
```

### Missing Required Fields
```bash
curl -X POST "http://localhost:5100/teacher/teacher1/reply" \
  -H "Content-Type: application/json" \
  -d '{
    "chat_id": "123456789"
  }'
```

**Expected Response (400):**
```json
{
  "error": "Both 'chat_id' and 'text' fields are required"
}
```

### Invalid JSON
```bash
curl -X POST "http://localhost:5100/teacher/teacher1/reply" \
  -H "Content-Type: application/json" \
  -d 'invalid json'
```

**Expected Response (400):**
```json
{
  "error": "JSON body required"
}
```

## Telegram Bot Setup

### Set Webhook URL
```bash
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/setWebhook" \
  -d "url=https://your-ngrok-id.ngrok.io/webhook"
```

### Verify Webhook Info
```bash
curl -X GET "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getWebhookInfo"
```

### Delete Webhook (for long-polling)
```bash
curl -X POST "https://api.telegram.org/bot<YOUR_BOT_TOKEN>/deleteWebhook"
```

## Testing Scenarios

### End-to-End Flow Test

1. **Setup**: Ensure webhook is configured and services are running
2. **Student Action**: Send message to bot in Telegram
3. **Verify Storage**: Check message appears in teacher's student list
4. **Teacher Reply**: Send reply via API
5. **Verify Delivery**: Confirm student receives message in Telegram

### Multiple Teacher Test

1. **Create Teachers**: Use different teacher IDs (teacher1, teacher2, etc.)
2. **Assign Students**: Assign different students to different teachers
3. **Verify Isolation**: Ensure teachers only see their assigned students
4. **Cross-Access Test**: Verify access controls work correctly

### Error Handling Test

1. **Invalid Tokens**: Test with incorrect bot token
2. **Network Issues**: Test behavior when Telegram API is unreachable  
3. **Database Issues**: Test with read-only database permissions
4. **Malformed Data**: Test with invalid JSON and missing fields

## Load Testing

### Basic Load Test with curl
```bash
# Send multiple messages rapidly (be mindful of rate limits)
for i in {1..10}; do
  curl -X POST "http://localhost:5100/teacher/teacher1/reply" \
    -H "Content-Type: application/json" \
    -d "{\"chat_id\": \"123456789\", \"text\": \"Test message $i\"}"
  sleep 1
done
```

### Rate Limit Testing
```bash
# Test Telegram API rate limits (30 messages per second max)
# This should be done carefully to avoid hitting Telegram's limits
```

## Postman Collection

If you prefer using Postman, you can import the following collection:

### Collection Structure
```
Telegram POC/
├── Health Checks/
│   ├── Webhook Health
│   └── Teacher Tools Health
├── Student Management/
│   ├── List All Students
│   └── Assign Student to Teacher
├── Teacher Operations/
│   ├── List Teacher Students
│   ├── Get Conversation
│   └── Send Reply
└── Error Cases/
    ├── Invalid Access
    ├── Missing Fields
    └── Invalid JSON
```

### Postman Environment Variables
```json
{
  "webhook_base": "http://localhost:5000",
  "teacher_base": "http://localhost:5100", 
  "teacher_id": "teacher1",
  "test_chat_id": "123456789"
}
```

## Debugging Tips

### Check Webhook Logs
Monitor the webhook receiver console output for incoming messages and errors.

### Verify Database State
```bash
# Check if SQLite database exists and has data
ls -la secrets/conversations.db

# View database contents (requires sqlite3)
sqlite3 secrets/conversations.db "SELECT * FROM messages LIMIT 10;"
sqlite3 secrets/conversations.db "SELECT * FROM assignment;"
```

### Test Individual Components
```bash
# Test send_message module directly
uv run python app/send_message.py 123456789 "Direct test message"
```

### Monitor Network Traffic
```bash
# Use tools like tcpdump or Wireshark to monitor HTTP traffic
# Useful for debugging webhook delivery issues
```

## Common Issues and Solutions

### Issue: Webhook not receiving updates
**Solution**: 
- Check ngrok tunnel is active
- Verify webhook URL is set correctly
- Confirm bot token is valid

### Issue: Teacher API returns 500 errors
**Solution**:
- Check database permissions
- Verify all environment variables are set
- Monitor console logs for stack traces

### Issue: Messages not being delivered to Telegram
**Solution**:
- Ensure student has started the bot
- Check for Telegram API rate limiting
- Verify chat_id format and validity

### Issue: Database locked errors
**Solution**:
- Ensure only one process is writing to SQLite
- Check file permissions on secrets/ directory
- Consider using connection pooling for high load

---

**Pro Tip**: Always test the happy path first, then systematically test error conditions and edge cases.