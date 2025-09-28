"""Tests for send_message module"""

import os
import pytest
from unittest.mock import patch, Mock, MagicMock
import requests
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))


class TestSendMessage:
    
    @patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'test_token_123'})
    @patch('send_message.requests.post')
    def test_send_text_message_success(self, mock_post):
        """Test successful message sending"""
        from send_message import send_text_message
        
        # Mock successful response
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "ok": True,
            "result": {
                "message_id": 123,
                "from": {"id": 123456, "is_bot": True},
                "chat": {"id": 987654321, "type": "private"},
                "date": 1698765432,
                "text": "Test message"
            }
        }
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        chat_id = 987654321
        text = "Test message"
        
        result = send_text_message(chat_id, text)
        
        # Verify API call
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        
        # Check URL
        expected_url = "https://api.telegram.org/bottest_token_123/sendMessage"
        assert call_args[0][0] == expected_url
        
        # Check payload
        payload = call_args[1]['json']
        assert payload['chat_id'] == chat_id
        assert payload['text'] == text
        
        # Check return value is the JSON response
        assert result == mock_response.json.return_value

    @patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'test_token_123'})
    @patch('send_message.requests.post')
    def test_send_text_message_api_error(self, mock_post):
        """Test API error handling"""
        from send_message import send_text_message
        
        # Mock API error response that raises HTTPError
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.HTTPError("API Error")
        mock_post.return_value = mock_response
        
        # Should raise HTTPError
        with pytest.raises(requests.HTTPError):
            send_text_message(999999, "Test message")

    def test_missing_bot_token(self):
        """Test behavior when bot token is not set"""
        from token_manager import get_bot_token

        # Clear environment variable if it exists
        if 'TELEGRAM_BOT_TOKEN' in os.environ:
            del os.environ['TELEGRAM_BOT_TOKEN']
            
        # This should raise an exception when trying to get token
        with pytest.raises(RuntimeError, match="TELEGRAM_BOT_TOKEN not set"):
            get_bot_token()

    @patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'test_token_789'})
    @patch('send_message.requests.post')
    def test_send_message_with_special_characters(self, mock_post):
        """Test sending messages with special characters"""
        from send_message import send_text_message
        
        # Mock successful response
        mock_response = MagicMock()
        mock_response.json.return_value = {"ok": True}
        mock_response.status_code = 200
        mock_post.return_value = mock_response
        
        special_text = "Hello! 👋 Testing émojis & spéçial çharactërs: <b>bold</b>"
        result = send_text_message(123456, special_text)
        
        assert result == mock_response.json.return_value
        # Verify the special text was passed correctly
        call_args = mock_post.call_args
        payload = call_args[1]['json']
        assert payload['text'] == special_text

    @patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'test_token_999'})
    @patch('send_message.requests.post')
    def test_send_message_timeout(self, mock_post):
        """Test request timeout handling"""
        from send_message import send_text_message
        
        # Mock timeout exception
        mock_post.side_effect = requests.Timeout("Request timeout")
        
        # Should raise the timeout exception
        with pytest.raises(requests.Timeout):
            send_text_message(123456, "Test timeout")


class TestTokenManager:
    
    @patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': 'test_token_successful'})
    def test_get_bot_token_success(self):
        """Test successful token retrieval"""
        from token_manager import get_bot_token
        
        token = get_bot_token()
        assert token == 'test_token_successful'

    def test_get_bot_token_missing(self):
        """Test behavior when token is missing"""
        from token_manager import get_bot_token
        
        # Clear environment variable
        if 'TELEGRAM_BOT_TOKEN' in os.environ:
            del os.environ['TELEGRAM_BOT_TOKEN']
            
        with pytest.raises(RuntimeError, match="TELEGRAM_BOT_TOKEN not set"):
            get_bot_token()

    @patch.dict(os.environ, {'TELEGRAM_BOT_TOKEN': ''})
    def test_get_bot_token_empty(self):
        """Test behavior when token is empty"""
        from token_manager import get_bot_token
        
        with pytest.raises(RuntimeError, match="TELEGRAM_BOT_TOKEN not set"):
            get_bot_token()