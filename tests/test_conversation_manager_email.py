"""Tests for conversation manager email functionality"""

import pytest
import sqlite3
import tempfile
import os
import sys
import uuid
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from conversation_manager import ConversationManager


class TestConversationManagerEmail:
    """Test cases for email functionality in ConversationManager"""
    
    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing"""
        with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as f:
            db_path = f.name
        
        # Import the functions to set the database path
        from conversation_manager import set_db_path, ConversationManager
        
        # Set the temporary database path
        set_db_path(db_path)
        
        # Initialize the database with schema
        manager = ConversationManager()
        yield manager, db_path
        
        # Cleanup
        try:
            os.unlink(db_path)
        except OSError:
            pass

    def test_add_student_by_email_success(self, temp_db):
        """Test successful addition of student by email"""
        manager, _ = temp_db
        teacher_id = "teacher@example.com"
        student_email = "student@example.com"
        
        token = manager.add_student_by_email(teacher_id, student_email)
        
        assert token is not None
        assert len(token) == 43  # URL-safe base64 token length for 32 bytes
        
        # Verify student can be retrieved
        student = manager.get_student_by_email(student_email)
        assert student is not None
        assert student['email'] == student_email
        assert student['teacher_id'] == teacher_id
        assert student['verified'] is False

    def test_add_student_by_email_duplicate(self, temp_db):
        """Test adding duplicate student email"""
        manager, _ = temp_db
        teacher_id = "teacher@example.com"
        student_email = "student@example.com"
        
        # Add first time
        token1 = manager.add_student_by_email(teacher_id, student_email)
        assert token1 is not None
        
        # Add second time - should return new token
        token2 = manager.add_student_by_email(teacher_id, student_email)
        assert token2 is not None
        assert token2 != token1  # New token generated
        
        # Verify student exists (should be replaced/updated)
        student = manager.get_student_by_email(student_email)
        assert student is not None

    def test_verify_student_email_success(self, temp_db):
        """Test successful email verification"""
        manager, _ = temp_db
        teacher_id = "teacher@example.com"
        student_email = "student@example.com"
        
        # Add student first
        token = manager.add_student_by_email(teacher_id, student_email)
        
        # Verify the email
        result = manager.verify_student_email(token)
        
        assert result is not None
        assert result['email'] == student_email
        assert result['teacher_id'] == teacher_id
        
        # Check student is now verified
        student = manager.get_student_by_email(student_email)
        assert student['verified'] is True

    def test_verify_student_email_invalid_token(self, temp_db):
        """Test email verification with invalid token"""
        manager, _ = temp_db
        
        result = manager.verify_student_email("invalid_token_123")
        
        assert result is None

    def test_verify_student_email_already_verified(self, temp_db):
        """Test verification of already verified email"""
        manager, _ = temp_db
        teacher_id = "teacher@example.com"
        student_email = "student@example.com"
        
        # Add and verify student
        token = manager.add_student_by_email(teacher_id, student_email)
        manager.verify_student_email(token)
        
        # Try to verify again (should return None since already verified)
        result = manager.verify_student_email(token)
        
        assert result is None  # Already verified, so returns None

    def test_get_student_by_email_success(self, temp_db):
        """Test retrieving student by email"""
        manager, _ = temp_db
        teacher_id = "teacher@example.com"
        student_email = "student@example.com"
        
        # Add student
        token = manager.add_student_by_email(teacher_id, student_email)
        
        result = manager.get_student_by_email(student_email)
        
        assert result is not None
        assert result['teacher_id'] == teacher_id
        assert result['email'] == student_email
        assert result['verified'] is False
        assert result['created_at'] is not None

    def test_get_student_by_email_not_found(self, temp_db):
        """Test retrieving non-existent student by email"""
        manager, _ = temp_db
        
        result = manager.get_student_by_email("nonexistent@example.com")
        
        assert result is None

    def test_get_students_by_teacher_email_empty(self, temp_db):
        """Test retrieving students for teacher with no students"""
        manager, _ = temp_db
        
        result = manager.get_students_by_teacher_email("teacher@example.com")
        
        assert result == []

    def test_get_students_by_teacher_email_multiple(self, temp_db):
        """Test retrieving multiple students for a teacher"""
        manager, _ = temp_db
        teacher_id = "teacher@example.com"
        
        # Add multiple students
        students = [
            "student1@example.com",
            "student2@example.com",
            "student3@example.com"
        ]
        
        tokens = []
        for student_email in students:
            token = manager.add_student_by_email(teacher_id, student_email)
            tokens.append(token)
        
        # Verify one student
        manager.verify_student_email(tokens[0])
        
        result = manager.get_students_by_teacher_email(teacher_id)
        
        assert len(result) == 3
        
        # Check first student (verified)
        student1 = next(s for s in result if s['email'] == 'student1@example.com')
        assert student1['verified'] is True
        
        # Check other students (not verified)
        student2 = next(s for s in result if s['email'] == 'student2@example.com')
        assert student2['verified'] is False

    def test_get_students_by_teacher_email_only_verified(self, temp_db):
        """Test retrieving students and filtering verified ones"""
        manager, _ = temp_db
        teacher_id = "teacher@example.com"
        
        # Add students
        token1 = manager.add_student_by_email(teacher_id, "student1@example.com")
        token2 = manager.add_student_by_email(teacher_id, "student2@example.com")
        
        # Verify only first student
        manager.verify_student_email(token1)
        
        result = manager.get_students_by_teacher_email(teacher_id)
        verified_students = [s for s in result if s['verified']]
        
        assert len(result) == 2  # Total students
        assert len(verified_students) == 1  # Only one verified
        assert verified_students[0]['email'] == 'student1@example.com'
        assert verified_students[0]['verified'] is True

    def test_database_schema_student_emails_table(self, temp_db):
        """Test that student_emails table exists and works"""
        manager, _ = temp_db
        
        # Test that we can add a student (which verifies table exists)
        teacher_id = "teacher@example.com"
        student_email = "student@example.com"
        
        token = manager.add_student_by_email(teacher_id, student_email)
        assert token is not None
        
        # Test that we can retrieve the student (verifies schema)
        student = manager.get_student_by_email(student_email)
        assert student is not None
        assert 'email' in student
        assert 'teacher_id' in student
        assert 'verified' in student

    def test_token_uniqueness(self, temp_db):
        """Test that verification tokens are unique"""
        manager, _ = temp_db
        
        tokens = set()
        for i in range(10):
            token = manager.add_student_by_email(f"teacher{i}@example.com", f"student{i}@example.com")
            assert token not in tokens
            tokens.add(token)

    def test_concurrent_email_operations(self, temp_db):
        """Test concurrent email operations on same database"""
        manager, db_path = temp_db
        
        # Create another manager instance using same database
        from conversation_manager import ConversationManager
        manager2 = ConversationManager()
        
        # Add student with first manager
        token1 = manager.add_student_by_email("teacher@example.com", "student1@example.com")
        
        # Add different student with second manager
        token2 = manager2.add_student_by_email("teacher@example.com", "student2@example.com")
        
        # Verify both students exist
        students = manager.get_students_by_teacher_email("teacher@example.com")
        assert len(students) == 2

    def test_email_validation_edge_cases(self, temp_db):
        """Test edge cases for email handling"""
        manager, _ = temp_db
        
        # Test with empty strings
        token = manager.add_student_by_email("", "")
        assert token is not None
        
        # Test with very long emails
        long_email = "a" * 100 + "@example.com"
        token = manager.add_student_by_email("teacher@example.com", long_email)
        assert token is not None
        
        # Test with special characters in email
        special_email = "test+special@example.com"
        token = manager.add_student_by_email("teacher@example.com", special_email)
        assert token is not None