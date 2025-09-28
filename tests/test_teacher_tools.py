import pytest
import json
from unittest.mock import patch, MagicMock

class TestTeacherTools:
    """Test cases for Teacher Tools API"""
    
    def test_health_endpoint(self, client):
        """Test health check endpoint"""
        response = client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'ok'
        assert data['service'] == 'teacher-tools'
    
    def test_root_endpoint(self, client):
        """Test API documentation endpoint"""
        response = client.get('/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'service' in data
        assert 'endpoints' in data
    
    def test_list_students_for_teacher(self, client, conversation_manager):
        """Test listing students assigned to a teacher"""
        # Setup test data
        teacher_id = "teacher1"
        chat_id = "test_student_123"
        
        conversation_manager.assign_teacher(teacher_id, chat_id)
        conversation_manager.new_message(chat_id, "student", "Test message")
        
        response = client.get(f'/teacher/{teacher_id}/students')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'students' in data
        assert data['teacher_id'] == teacher_id
    
    def test_get_messages_for_student(self, client, conversation_manager):
        """Test retrieving messages for a specific student"""
        teacher_id = "teacher1"
        chat_id = "test_student_456"
        
        # Setup test data
        conversation_manager.assign_teacher(teacher_id, chat_id)
        conversation_manager.new_message(chat_id, "student", "Hello teacher!")
        conversation_manager.new_message(chat_id, f"teacher:{teacher_id}", "Hi student!")
        
        response = client.get(f'/teacher/{teacher_id}/messages/{chat_id}')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'messages' in data
        assert data['chat_id'] == chat_id
        assert len(data['messages']) == 2
    
    def test_get_messages_access_denied(self, client, conversation_manager):
        """Test access control for messages"""
        teacher1_id = "teacher1"
        teacher2_id = "teacher2"
        chat_id = "test_student_789"
        
        # Assign student to teacher1
        conversation_manager.assign_teacher(teacher1_id, chat_id)
        conversation_manager.new_message(chat_id, "student", "Test message")
        
        # Try to access as teacher2
        response = client.get(f'/teacher/{teacher2_id}/messages/{chat_id}')
        assert response.status_code == 403
        
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Access denied' in data['error']
    
    @patch('teacher_tools.send_text_message')
    def test_teacher_reply_success(self, mock_send, client, conversation_manager):
        """Test successful teacher reply"""
        mock_send.return_value = {"ok": True, "result": {"message_id": 123}}
        
        teacher_id = "teacher1"
        chat_id = "test_student_reply"
        
        # Setup test data
        conversation_manager.assign_teacher(teacher_id, chat_id)
        
        reply_data = {
            "chat_id": chat_id,
            "text": "Thanks for your question!"
        }
        
        response = client.post(
            f'/teacher/{teacher_id}/reply',
            data=json.dumps(reply_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'sent'
        assert data['teacher_id'] == teacher_id
        assert data['chat_id'] == chat_id
        
        # Verify message was stored
        messages = conversation_manager.get_messages(chat_id)
        assert len(messages) > 0
        assert messages[-1]['sender'] == f"teacher:{teacher_id}"
        assert messages[-1]['text'] == reply_data['text']
    
    def test_teacher_reply_missing_fields(self, client):
        """Test teacher reply with missing required fields"""
        teacher_id = "teacher1"
        
        # Missing 'text' field
        reply_data = {"chat_id": "123456"}
        
        response = client.post(
            f'/teacher/{teacher_id}/reply',
            data=json.dumps(reply_data),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_assign_student_success(self, client, conversation_manager):
        """Test successful student assignment"""
        teacher_id = "teacher1"
        chat_id = "new_student_123"
        
        assign_data = {"chat_id": chat_id}
        
        response = client.post(
            f'/teacher/{teacher_id}/assign',
            data=json.dumps(assign_data),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'assigned'
        assert data['teacher_id'] == teacher_id
        assert data['chat_id'] == chat_id
        
        # Verify assignment in database
        assigned_teacher = conversation_manager.get_teacher_for(chat_id)
        assert assigned_teacher == teacher_id
    
    def test_all_students_endpoint(self, client, conversation_manager):
        """Test endpoint for listing all students"""
        # Setup test data
        students_data = [
            ("student1", "teacher1", "Hello from student 1"),
            ("student2", "teacher1", "Hello from student 2"),  
            ("student3", "teacher2", "Hello from student 3")
        ]
        
        for chat_id, teacher_id, message in students_data:
            conversation_manager.assign_teacher(teacher_id, chat_id)
            conversation_manager.new_message(chat_id, "student", message)
        
        response = client.get('/students')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'students' in data
        assert 'total_students' in data
        assert len(data['students']) >= len(students_data)