"""Tests for email service functionality"""

import pytest
import os
from unittest.mock import patch, MagicMock
import tempfile
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from email_service import EmailService


class TestEmailService:
    """Test cases for EmailService"""

    def test_init_with_environment_variables(self):
        """Test EmailService initialization with environment variables"""
        with patch.dict(os.environ, {
            'EMAIL_SMTP_SERVER': 'smtp.test.com',
            'EMAIL_SMTP_PORT': '465',
            'EMAIL_SENDER': 'test@example.com',
            'EMAIL_PASSWORD': 'testpass',
            'APP_URL': 'https://test.example.com'
        }):
            service = EmailService()
            assert service.smtp_server == 'smtp.test.com'
            assert service.smtp_port == 465
            assert service.sender_email == 'test@example.com'
            assert service.sender_password == 'testpass'
            assert service.app_url == 'https://test.example.com'

    def test_init_with_defaults(self):
        """Test EmailService initialization with default values"""
        # Mock environment to not have the variables set
        with patch.dict(os.environ, {}, clear=True):
            service = EmailService()
            assert service.smtp_server == 'smtp.gmail.com'
            assert service.smtp_port == 587
            assert service.sender_email is None
            assert service.sender_password is None
            assert service.app_url == 'http://localhost:5173'

    def test_send_verification_email_no_credentials(self):
        """Test verification email sending without credentials (development mode)"""
        service = EmailService()
        service.sender_email = None
        service.sender_password = None
        
        result = service.send_verification_email(
            "student@example.com", 
            "test_token_123", 
            "Mr. Smith"
        )
        
        assert result is True

    @patch('email_service.smtplib.SMTP')
    def test_send_verification_email_with_credentials(self, mock_smtp):
        """Test verification email sending with SMTP credentials"""
        # Setup mock SMTP
        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server
        
        service = EmailService()
        service.sender_email = "teacher@example.com"
        service.sender_password = "password123"
        service.app_url = "https://test.example.com"
        
        result = service.send_verification_email(
            "student@example.com", 
            "test_token_123", 
            "Mr. Smith"
        )
        
        assert result is True
        mock_smtp.assert_called_once_with('smtp.gmail.com', 587)
        mock_server.starttls.assert_called_once()
        mock_server.login.assert_called_once_with("teacher@example.com", "password123")
        mock_server.send_message.assert_called_once()

    @patch('email_service.smtplib.SMTP')
    def test_send_verification_email_smtp_error(self, mock_smtp):
        """Test verification email with SMTP error"""
        # Setup mock to raise exception
        mock_smtp.side_effect = Exception("SMTP connection failed")
        
        service = EmailService()
        service.sender_email = "teacher@example.com"
        service.sender_password = "password123"
        
        result = service.send_verification_email(
            "student@example.com", 
            "test_token_123", 
            "Mr. Smith"
        )
        
        # Should fallback to console output and return True
        assert result is True

    def test_console_verification_output(self):
        """Test console verification output method"""
        service = EmailService()
        
        result = service._console_verification_output(
            "student@example.com",
            "test_token_123",
            "Mr. Smith"
        )
        
        assert result is True

    @patch('email_service.smtplib.SMTP')
    def test_send_welcome_email_success(self, mock_smtp):
        """Test welcome email sending"""
        # Setup mock SMTP
        mock_server = MagicMock()
        mock_smtp.return_value.__enter__.return_value = mock_server
        
        service = EmailService()
        service.sender_email = "teacher@example.com"
        service.sender_password = "password123"
        
        result = service.send_welcome_email("student@example.com", "Mr. Smith")
        
        assert result is True
        mock_server.send_message.assert_called_once()

    def test_send_welcome_email_no_credentials(self):
        """Test welcome email without credentials"""
        service = EmailService()
        service.sender_email = None
        service.sender_password = None
        
        result = service.send_welcome_email("student@example.com", "Mr. Smith")
        
        assert result is True

    @patch('email_service.smtplib.SMTP')
    def test_send_welcome_email_error(self, mock_smtp):
        """Test welcome email with error"""
        mock_smtp.side_effect = Exception("SMTP error")
        
        service = EmailService()
        service.sender_email = "teacher@example.com"
        service.sender_password = "password123"
        
        result = service.send_welcome_email("student@example.com", "Mr. Smith")
        
        assert result is False

    def test_verification_email_content(self):
        """Test that verification email contains expected content"""
        service = EmailService()
        service.app_url = "https://test.example.com"
        
        # Mock the email creation to capture content
        with patch('email_service.MIMEMultipart') as mock_mime:
            mock_msg = MagicMock()
            mock_mime.return_value = mock_msg
            
            with patch('email_service.smtplib.SMTP'):
                service.sender_email = "teacher@example.com"
                service.sender_password = "password123"
                
                service.send_verification_email(
                    "student@example.com",
                    "test_token_123",
                    "Mr. Smith"
                )
                
                # Check that email was constructed
                mock_msg.__setitem__.assert_any_call('To', 'student@example.com')
                mock_msg.__setitem__.assert_any_call('Subject', 'Verify your email - Telegram Learning Platform')

    def test_email_service_global_instance(self):
        """Test that global email service instance is created"""
        from email_service import email_service
        assert email_service is not None
        assert isinstance(email_service, EmailService)