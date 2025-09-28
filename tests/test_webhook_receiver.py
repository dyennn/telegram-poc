import pytest
import json
from unittest.mock import patch, MagicMock

class TestWebhookReceiver:
    """Test cases for Webhook Receiver"""
    
    def test_health_endpoint(self, webhook_client):
        """Test health check endpoint"""
        response = webhook_client.get('/health')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'ok'
        assert data['service'] == 'telegram-webhook'
    
    def test_root_endpoint(self, webhook_client):
        """Test root endpoint"""
        response = webhook_client.get('/')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'service' in data
        assert 'status' in data
    
    @patch('webhook_receiver.send_text_message')
    @patch('webhook_receiver.broadcast_message')
    def test_webhook_start_command(self, mock_broadcast, mock_send, webhook_client, conversation_manager):
        """Test /start command handling"""
        mock_send.return_value = {"ok": True}
        
        payload = {
            "message": {
                "message_id": 123,
                "from": {
                    "id": 987654321,
                    "first_name": "TestUser",
                    "username": "testuser"
                },
                "chat": {
                    "id": 987654321,
                    "type": "private"
                },
                "date": 1698765432,
                "text": "/start"
            }
        }
        
        response = webhook_client.post(
            '/webhook',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['action'] == 'start_handled'
        
        # Verify welcome message was sent
        mock_send.assert_called_once()
        call_args = mock_send.call_args[0]
        assert call_args[0] == 987654321
        assert 'Welcome' in call_args[1]
    
    @patch('webhook_receiver.send_text_message')
    @patch('webhook_receiver.broadcast_message')
    def test_webhook_regular_message(self, mock_broadcast, mock_send, webhook_client, conversation_manager):
        """Test regular message handling"""
        mock_send.return_value = {"ok": True}
        
        payload = {
            "message": {
                "message_id": 124,
                "from": {
                    "id": 987654321,
                    "first_name": "TestUser",
                    "username": "testuser"
                },
                "chat": {
                    "id": 987654321,
                    "type": "private"
                },
                "date": 1698765433,
                "text": "I need help with math homework"
            }
        }
        
        response = webhook_client.post(
            '/webhook',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['action'] == 'message_processed'
        
        # Verify acknowledgment was sent
        mock_send.assert_called_once()
        call_args = mock_send.call_args[0]
        assert call_args[0] == 987654321
        assert 'received' in call_args[1]
        
        # Verify broadcast was called
        mock_broadcast.assert_called_once()
    
    def test_webhook_empty_message(self, webhook_client):
        """Test handling of empty messages"""
        payload = {
            "message": {
                "message_id": 125,
                "from": {
                    "id": 987654321,
                    "first_name": "TestUser",
                    "username": "testuser"
                },
                "chat": {
                    "id": 987654321,
                    "type": "private"
                },
                "date": 1698765434,
                "text": ""
            }
        }
        
        response = webhook_client.post(
            '/webhook',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['action'] == 'empty_message_ignored'
    
    def test_webhook_edited_message(self, webhook_client):
        """Test handling of edited messages"""
        payload = {
            "edited_message": {
                "message_id": 126,
                "from": {
                    "id": 987654321,
                    "first_name": "TestUser",
                    "username": "testuser"
                },
                "chat": {
                    "id": 987654321,
                    "type": "private"
                },
                "date": 1698765435,
                "text": "Edited message"
            }
        }
        
        response = webhook_client.post(
            '/webhook',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['action'] == 'edited_message_ignored'
    
    def test_webhook_invalid_payload(self, webhook_client):
        """Test handling of invalid JSON payload"""
        response = webhook_client.post(
            '/webhook',
            data='invalid json',
            content_type='application/json'
        )
        
        assert response.status_code == 500  # Flask returns 500 for unhandled JSON errors
    
    def test_webhook_missing_chat_id(self, webhook_client):
        """Test handling of message without chat_id"""
        payload = {
            "message": {
                "message_id": 127,
                "from": {
                    "id": 987654321,
                    "first_name": "TestUser",
                    "username": "testuser"
                },
                "date": 1698765436,
                "text": "Message without chat"
            }
        }
        
        response = webhook_client.post(
            '/webhook',
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'No chat_id found' in data['error']