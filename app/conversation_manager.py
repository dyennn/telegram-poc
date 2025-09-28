import time
import sqlite3
from pathlib import Path
from collections import defaultdict

# Default database path - can be overridden
DEFAULT_DB_PATH = Path("./secrets/conversations.db")

def get_db_path():
    """Get the current database path"""
    return getattr(get_db_path, 'path', DEFAULT_DB_PATH)

def set_db_path(path):
    """Set a custom database path"""
    get_db_path.path = Path(path)

def init_db(db_path=None):
    """Initialize the SQLite database with required tables."""
    if db_path is None:
        db_path = get_db_path()
    
    # Ensure parent directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(get_db_path())
    c = conn.cursor()
    
    # Messages table
    c.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id TEXT,
        sender TEXT,
        text TEXT,
        ts INTEGER
    )""")
    
    # Teacher assignments table
    c.execute("""
    CREATE TABLE IF NOT EXISTS assignment (
        teacher_id TEXT,
        chat_id TEXT,
        UNIQUE(teacher_id, chat_id)
    )""")
    
    # Student email verification table
    c.execute("""
    CREATE TABLE IF NOT EXISTS student_emails (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT UNIQUE,
        teacher_id TEXT,
        verification_token TEXT,
        verified BOOLEAN DEFAULT 0,
        chat_id TEXT,
        created_at INTEGER,
        verified_at INTEGER
    )""")
    
    conn.commit()
    conn.close()

# Initialize database on module import
init_db()

class ConversationManager:
    """Manages conversations between students and teachers."""
    
    def __init__(self):
        # in-memory cache (optional)
        self.cache = defaultdict(list)
        # Ensure database is initialized with current path
        init_db()

    def new_message(self, chat_id, sender, text):
        """
        Store a new message in the conversation.
        
        Args:
            chat_id (str): The chat ID where the message was sent
            sender (str): The sender identifier ('student' or 'teacher:teacher_id')
            text (str): The message text
        """
        ts = int(time.time())
        conn = sqlite3.connect(get_db_path())
        c = conn.cursor()
        c.execute("INSERT INTO messages (chat_id, sender, text, ts) VALUES (?, ?, ?, ?)",
                  (str(chat_id), sender, text, ts))
        conn.commit()
        conn.close()
        
        # Update cache
        self.cache[chat_id].append({"sender": sender, "text": text, "ts": ts})

    def get_messages(self, chat_id):
        """
        Retrieve all messages for a given chat.
        
        Args:
            chat_id (str): The chat ID to retrieve messages for
            
        Returns:
            list: List of message dictionaries with sender, text, and timestamp
        """
        conn = sqlite3.connect(get_db_path())
        c = conn.cursor()
        c.execute("SELECT sender, text, ts FROM messages WHERE chat_id = ? ORDER BY id ASC", 
                  (str(chat_id),))
        rows = c.fetchall()
        conn.close()
        return [{"sender": r[0], "text": r[1], "ts": r[2]} for r in rows]

    def assign_teacher(self, teacher_id, chat_id):
        """
        Assign a teacher to a student's chat.
        
        Args:
            teacher_id (str): The teacher identifier
            chat_id (str): The student's chat ID
        """
        conn = sqlite3.connect(get_db_path())
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO assignment (teacher_id, chat_id) VALUES (?, ?)", 
                  (teacher_id, str(chat_id)))
        conn.commit()
        conn.close()

    def get_teacher_for(self, chat_id):
        """
        Get the assigned teacher for a student's chat.
        
        Args:
            chat_id (str): The student's chat ID
            
        Returns:
            str|None: The teacher ID if assigned, None otherwise
        """
        conn = sqlite3.connect(get_db_path())
        c = conn.cursor()
        c.execute("SELECT teacher_id FROM assignment WHERE chat_id = ? LIMIT 1", 
                  (str(chat_id),))
        row = c.fetchone()
        conn.close()
        return row[0] if row else None

    def get_students_for_teacher(self, teacher_id):
        """
        Get all students assigned to a teacher.
        
        Args:
            teacher_id (str): The teacher identifier
            
        Returns:
            list: List of chat IDs assigned to the teacher
        """
        conn = sqlite3.connect(get_db_path())
        c = conn.cursor()
        c.execute("SELECT chat_id FROM assignment WHERE teacher_id = ?", (teacher_id,))
        rows = c.fetchall()
        conn.close()
        return [r[0] for r in rows]

    def get_all_students(self):
        """
        Get all students who have sent messages.
        
        Returns:
            list: List of unique chat IDs
        """
        conn = sqlite3.connect(get_db_path())
        c = conn.cursor()
        c.execute("SELECT DISTINCT chat_id FROM messages WHERE sender = 'student'")
        rows = c.fetchall()
        conn.close()
        return [r[0] for r in rows]

    def add_student_by_email(self, teacher_id, email):
        """
        Add a student by email address, requiring email verification.
        
        Args:
            teacher_id (str): The teacher identifier
            email (str): Student's email address
            
        Returns:
            str: Verification token for email confirmation
        """
        import secrets
        verification_token = secrets.token_urlsafe(32)
        ts = int(time.time())
        
        conn = sqlite3.connect(get_db_path())
        c = conn.cursor()
        c.execute("""
            INSERT OR REPLACE INTO student_emails 
            (email, teacher_id, verification_token, verified, created_at) 
            VALUES (?, ?, ?, 0, ?)
        """, (email, teacher_id, verification_token, ts))
        conn.commit()
        conn.close()
        
        return verification_token

    def verify_student_email(self, verification_token, chat_id=None):
        """
        Verify a student's email using the verification token.
        
        Args:
            verification_token (str): The verification token sent to email
            chat_id (str, optional): Telegram chat ID to associate
            
        Returns:
            dict: Student info if verification successful, None otherwise
        """
        ts = int(time.time())
        conn = sqlite3.connect(get_db_path())
        c = conn.cursor()
        
        # Get student info by verification token
        c.execute("""
            SELECT email, teacher_id, verified FROM student_emails 
            WHERE verification_token = ? AND verified = 0
        """, (verification_token,))
        row = c.fetchone()
        
        if not row:
            conn.close()
            return None
            
        email, teacher_id, verified = row
        
        # Mark as verified and optionally associate chat_id
        c.execute("""
            UPDATE student_emails 
            SET verified = 1, verified_at = ?, chat_id = ?
            WHERE verification_token = ?
        """, (ts, chat_id, verification_token))
        
        # If chat_id provided, create teacher assignment
        if chat_id:
            c.execute("INSERT OR REPLACE INTO assignment (teacher_id, chat_id) VALUES (?, ?)", 
                      (teacher_id, str(chat_id)))
        
        conn.commit()
        conn.close()
        
        return {
            "email": email,
            "teacher_id": teacher_id,
            "chat_id": chat_id,
            "verified_at": ts
        }

    def get_student_by_email(self, email):
        """
        Get student information by email address.
        
        Args:
            email (str): Student's email address
            
        Returns:
            dict: Student information if found, None otherwise
        """
        conn = sqlite3.connect(get_db_path())
        c = conn.cursor()
        c.execute("""
            SELECT email, teacher_id, verification_token, verified, chat_id, created_at, verified_at 
            FROM student_emails WHERE email = ?
        """, (email,))
        row = c.fetchone()
        conn.close()
        
        if not row:
            return None
            
        return {
            "email": row[0],
            "teacher_id": row[1],
            "verification_token": row[2],
            "verified": bool(row[3]),
            "chat_id": row[4],
            "created_at": row[5],
            "verified_at": row[6]
        }

    def get_students_by_teacher_email(self, teacher_id):
        """
        Get all students (by email) assigned to a teacher.
        
        Args:
            teacher_id (str): The teacher identifier
            
        Returns:
            list: List of student email information
        """
        conn = sqlite3.connect(get_db_path())
        c = conn.cursor()
        c.execute("""
            SELECT email, verified, chat_id, created_at, verified_at 
            FROM student_emails WHERE teacher_id = ?
        """, (teacher_id,))
        rows = c.fetchall()
        conn.close()
        
        return [
            {
                "email": row[0],
                "verified": bool(row[1]),
                "chat_id": row[2],
                "created_at": row[3],
                "verified_at": row[4]
            }
            for row in rows
        ]
