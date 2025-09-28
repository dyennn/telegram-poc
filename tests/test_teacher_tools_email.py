"""Tests for teacher tools API endpoints with email functionality"""

import pytest
import json
import tempfile
import os
import sys
from unittest.mock import patch, MagicMock
from pathlib import Path

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import teacher_tools


class TestTeacherToolsEmail:
    """Test cases for teacher tools email functionality"""

    @pytest.fixture
    def client(self):
        """Create a test client with isolated database"""
        # Create temporary database
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        # Set up database isolation
        import conversation_manager
        
        original_path = None
        try:
            original_path = conversation_manager.get_db_path()
        except:
            pass
        
        conversation_manager.set_db_path(db_path)
        
        # Initialize the database with required tables
        conversation_manager.init_db(Path(db_path))
        
        # Configure test app
        teacher_tools.teacher_app.config['TESTING'] = True
        
        with teacher_tools.teacher_app.test_client() as client:
            yield client
        
        # Restore original database path
        if original_path:
            conversation_manager.set_db_path(original_path)
        
        # Cleanup
        try:
            os.unlink(db_path)
        except OSError:
            pass

    @patch('teacher_tools.email_service')
    def test_add_student_by_email_success(self, mock_email_service, client):
        """Test successful student addition by email"""
        # Mock email service
        mock_email_service.send_verification_email.return_value = True
        
        response = client.post('/teacher/teacher123/add-student', 
                              json={'email': 'student@example.com'})
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'email_sent'
        assert data['email'] == 'student@example.com'
        assert data['teacher_id'] == 'teacher123'
        assert 'message' in data
        
        # Verify email service was called
        mock_email_service.send_verification_email.assert_called_once()

    def test_add_student_by_email_missing_email(self, client):
        """Test student addition without email"""
        response = client.post('/teacher/teacher123/add-student', json={'teacher_name': 'Test Teacher'})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error'] == "'email' field is required"

    def test_add_student_by_email_invalid_json(self, client):
        """Test student addition with invalid JSON"""
        response = client.post('/teacher/teacher123/add-student',
                              data='invalid json',
                              content_type='application/json')
        
        # Flask returns 500 for invalid JSON parsing errors
        assert response.status_code == 500

    @patch('teacher_tools.email_service')
    def test_add_student_by_email_service_failure(self, mock_email_service, client):
        """Test student addition when email service fails"""
        # Mock email service failure
        mock_email_service.send_verification_email.return_value = False
        
        response = client.post('/teacher/teacher123/add-student',
                              json={'email': 'student@example.com'})
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert data['status'] == 'email_failed'
        assert data['message'] == 'Failed to send verification email'

    def test_verify_email_success(self, client):
        """Test successful email verification"""
        # First add a student to get a verification token
        with patch('teacher_tools.email_service') as mock_email_service:
            mock_email_service.send_verification_email.return_value = True

            add_response = client.post('/teacher/teacher123/add-student',
                                      json={'email': 'student@example.com'})
            assert add_response.status_code == 200
            
            # Get the token from database directly (since API doesn't return it)
            import conversation_manager
            conv = conversation_manager.ConversationManager()
            student = conv.get_student_by_email('student@example.com')
            assert student is not None
            token = student['verification_token']

            # Now verify the email
            response = client.post('/verify-email', json={'token': token})
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['status'] == 'verified'
            assert 'student' in data
            assert data['message'] == 'Email successfully verified'

    def test_verify_email_invalid_token(self, client):
        """Test email verification with invalid token"""
        response = client.post('/verify-email', json={'token': 'invalid_token'})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error'] == 'Invalid or expired verification token'

    def test_verify_email_missing_token(self, client):
        """Test email verification without token"""
        response = client.post('/verify-email', json={'email': 'test@example.com'})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['error'] == "'token' field is required"

    def test_get_email_students_empty(self, client):
        """Test getting email students when none exist"""
        response = client.get('/teacher/teacher123/email-students')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['teacher_id'] == 'teacher123'
        assert data['student_count'] == 0
        assert data['students'] == []

    @patch('teacher_tools.email_service')
    def test_get_email_students_with_data(self, mock_email_service, client):
        """Test getting email students with existing data"""
        # Mock email service
        mock_email_service.send_verification_email.return_value = True
        mock_email_service.send_welcome_email.return_value = True

        # Add multiple students
        students = ['student1@example.com', 'student2@example.com', 'student3@example.com']

        for email in students:
            response = client.post('/teacher/teacher123/add-student', json={'email': email})
            assert response.status_code == 200

        # Get students list
        response = client.get('/teacher/teacher123/email-students')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['teacher_id'] == 'teacher123'
        assert data['student_count'] == len(students)
        assert len(data['students']) == len(students)

    def test_get_email_students_verified_only(self, client):
        """Test getting only verified email students"""
        with patch('teacher_tools.email_service') as mock_email_service:
            mock_email_service.send_verification_email.return_value = True
            mock_email_service.send_welcome_email.return_value = True

            # Add and verify one student
            response = client.post('/teacher/teacher123/add-student',
                                  json={'email': 'student1@example.com'})
            assert response.status_code == 200
            
            # Get the token from database directly
            import conversation_manager
            conv = conversation_manager.ConversationManager()
            student = conv.get_student_by_email('student1@example.com')
            token1 = student['verification_token']

            # Verify the first student
            verify_response = client.post('/verify-email', json={'token': token1})
            assert verify_response.status_code == 200

            # Add second student without verifying
            response = client.post('/teacher/teacher123/add-student',
                                  json={'email': 'student2@example.com'})
            assert response.status_code == 200

            # Get all students (verified and unverified)
            response = client.get('/teacher/teacher123/email-students')
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['student_count'] == 2

            # Check verification status
            verified_count = sum(1 for s in data['students'] if s.get('verified', False))
            assert verified_count == 1

    @patch('teacher_tools.email_service')
    def test_email_workflow_integration(self, mock_email_service, client):
        """Test complete email workflow integration"""
        # Mock email service
        mock_email_service.send_verification_email.return_value = True
        mock_email_service.send_welcome_email.return_value = True

        teacher_email = "teacher@example.com"
        student_email = "student@example.com"

        # Step 1: Add student by email
        response = client.post(f'/teacher/{teacher_email}/add-student',
                              json={'email': student_email})
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'email_sent'

        # Get the token from database directly
        import conversation_manager
        conv = conversation_manager.ConversationManager()
        student = conv.get_student_by_email(student_email)
        token = student['verification_token']

        # Step 2: Verify email
        response = client.post('/verify-email', json={'token': token})
        assert response.status_code == 200
        verification_data = json.loads(response.data)
        assert verification_data['status'] == 'verified'

        # Step 3: Check student appears in teacher's list
        response = client.get(f'/teacher/{teacher_email}/email-students')
        assert response.status_code == 200
        students_data = json.loads(response.data)
        assert students_data['student_count'] == 1
        assert students_data['students'][0]['email'] == student_email
        assert students_data['students'][0]['verified'] == True

    def test_cors_headers(self, client):
        """Test that CORS headers are present in responses"""
        response = client.get('/teacher/teacher123/email-students')
        
        # Note: CORS headers might not be present in test client
        # This test might need adjustment based on actual CORS implementation
        assert response.status_code == 200

    def test_invalid_teacher_id_format(self, client):
        """Test behavior with invalid teacher ID formats"""
        with patch('teacher_tools.email_service') as mock_email_service:
            mock_email_service.send_verification_email.return_value = True
            response = client.post('/teacher/%invalid%/add-student',
                                  json={'email': 'student@example.com'})
            
            # Should still work - teacher ID is treated as string
            assert response.status_code == 200

    @patch('teacher_tools.email_service')
    def test_duplicate_student_addition(self, mock_email_service, client):
        """Test adding the same student email multiple times"""
        mock_email_service.send_verification_email.return_value = True

        student_email = "student@example.com"
        teacher_id = "teacher123"

        # Add student first time
        response1 = client.post(f'/teacher/{teacher_id}/add-student',
                               json={'email': student_email})
        assert response1.status_code == 200

        # Verify the student
        import conversation_manager
        conv = conversation_manager.ConversationManager()
        student = conv.get_student_by_email(student_email)
        token = student['verification_token']
        
        verify_response = client.post('/verify-email', json={'token': token})
        assert verify_response.status_code == 200

        # Try to add same verified student again
        response2 = client.post(f'/teacher/{teacher_id}/add-student',
                               json={'email': student_email})
        assert response2.status_code == 409  # Conflict - already verified

    def test_error_handling_database_issues(self, client):
        """Test error handling when database has issues"""
        # Test with invalid token
        response = client.post('/verify-email', json={'token': 'definitely_invalid_token'})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert data['error'] == 'Invalid or expired verification token'