import pytest
import json
from unittest.mock import patch, MagicMock

class TestConversationManager:
    """Test cases for ConversationManager"""
    
    def test_new_message(self, conversation_manager):
        """Test storing a new message"""
        chat_id = "test_chat_123"
        sender = "student" 
        text = "Hello teacher!"
        
        conversation_manager.new_message(chat_id, sender, text)
        
        # Verify message was stored
        messages = conversation_manager.get_messages(chat_id)
        assert len(messages) > 0
        assert messages[-1]['sender'] == sender
        assert messages[-1]['text'] == text
    
    def test_assign_teacher(self, conversation_manager):
        """Test teacher assignment"""
        teacher_id = "teacher1"
        chat_id = "test_chat_new_assignment"  # Use different chat_id to avoid conflicts
        
        conversation_manager.assign_teacher(teacher_id, chat_id)
        
        # Verify assignment
        assigned_teacher = conversation_manager.get_teacher_for(chat_id)
        assert assigned_teacher == teacher_id
    
    def test_get_students_for_teacher(self, conversation_manager):
        """Test retrieving students for a teacher"""
        teacher_id = "teacher1"
        chat_ids = ["chat1", "chat2", "chat3"]
        
        # Assign multiple students to teacher
        for chat_id in chat_ids:
            conversation_manager.assign_teacher(teacher_id, chat_id)
        
        # Get students
        students = conversation_manager.get_students_for_teacher(teacher_id)
        
        # Verify all students are assigned
        for chat_id in chat_ids:
            assert chat_id in students
    
    def test_get_messages_empty(self, conversation_manager):
        """Test getting messages for chat with no messages"""
        chat_id = "empty_chat"
        messages = conversation_manager.get_messages(chat_id)
        assert messages == []
    
    def test_multiple_messages_order(self, conversation_manager):
        """Test message ordering"""
        chat_id = "order_test"
        messages_data = [
            ("student", "First message"),
            ("teacher:teacher1", "Teacher reply"),
            ("student", "Second student message")
        ]
        
        for sender, text in messages_data:
            conversation_manager.new_message(chat_id, sender, text)
        
        # Retrieve messages
        messages = conversation_manager.get_messages(chat_id)
        
        # Verify order and content
        assert len(messages) == 3
        for i, (expected_sender, expected_text) in enumerate(messages_data):
            assert messages[i]['sender'] == expected_sender
            assert messages[i]['text'] == expected_text