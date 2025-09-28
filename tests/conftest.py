import pytest
import sys
from pathlib import Path

# Add app directory to path for imports
app_dir = Path(__file__).parent.parent / "app"
sys.path.insert(0, str(app_dir))

@pytest.fixture
def app():
    """Create application for testing."""
    from teacher_tools import teacher_app
    teacher_app.config['TESTING'] = True
    teacher_app.config['WTF_CSRF_ENABLED'] = False
    return teacher_app

@pytest.fixture
def webhook_app():
    """Create webhook application for testing."""
    from webhook_receiver import app
    app.config['TESTING'] = True
    return app

@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()

@pytest.fixture
def webhook_client(webhook_app):
    """Create webhook test client."""
    return webhook_app.test_client()

@pytest.fixture
def conversation_manager():
    """Create conversation manager for testing."""
    from conversation_manager import ConversationManager, set_db_path, get_db_path, DEFAULT_DB_PATH
    import tempfile
    import os
    
    # Create temporary database for each test
    temp_file = tempfile.NamedTemporaryFile(delete=False)
    temp_file.close()
    
    # Store original db path
    original_path = get_db_path()
    
    # Set temporary path for testing
    set_db_path(temp_file.name)
    
    manager = ConversationManager()
    
    yield manager
    
    # Cleanup
    try:
        os.unlink(temp_file.name)
    except:
        pass
    
    # Restore original db path
    set_db_path(original_path)

# Mock data fixtures
@pytest.fixture
def sample_telegram_message():
    """Sample Telegram message payload."""
    return {
        "message": {
            "message_id": 123,
            "from": {
                "id": 987654321,
                "first_name": "Test",
                "username": "testuser"
            },
            "chat": {
                "id": 987654321,
                "type": "private"
            },
            "date": 1698765432,
            "text": "Hello, I need help with my homework!"
        }
    }

@pytest.fixture
def sample_teacher_reply():
    """Sample teacher reply data."""
    return {
        "chat_id": "987654321",
        "text": "Hi! I'd be happy to help you with your homework."
    }