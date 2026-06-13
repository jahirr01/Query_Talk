import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any
from auth_utils import hash_password, verify_password, generate_api_key
import os

class User:
    """User model for authentication and user management."""

    def __init__(self, id: int = None, email: str = "", password_hash: str = "",
                 role: str = "user", name: str = "", api_key: str = "",
                 created_at: str = "", last_login: str = "", is_active: bool = True):
        self.id = id
        self.email = email
        self.password_hash = password_hash
        self.role = role
        self.name = name
        self.api_key = api_key
        self.created_at = created_at
        self.last_login = last_login
        self.is_active = is_active

    @classmethod
    def create_table(cls, db_path: str = "users.db"):
        """Create the users table if it doesn't exist."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                name TEXT,
                api_key TEXT UNIQUE,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                last_login TEXT,
                is_active BOOLEAN DEFAULT 1
            )
        ''')

        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_users_api_key ON users(api_key)')

        conn.commit()
        conn.close()

    @classmethod
    def create_user(cls, email: str, password: str, role: str = "user", name: str = "",
                   db_path: str = "users.db") -> Optional['User']:
        """Create a new user."""
        try:
            password_hash = hash_password(password)
            api_key = generate_api_key()

            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO users (email, password_hash, role, name, api_key, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (email, password_hash, role, name, api_key, datetime.utcnow().isoformat()))

            user_id = cursor.lastrowid
            conn.commit()
            conn.close()

            return cls(id=user_id, email=email, password_hash=password_hash,
                      role=role, name=name, api_key=api_key,
                      created_at=datetime.utcnow().isoformat(), is_active=True)

        except sqlite3.IntegrityError:
            return None  # Email already exists

    @classmethod
    def authenticate(cls, email: str, password: str, db_path: str = "users.db") -> Optional['User']:
        """Authenticate a user with email and password."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, email, password_hash, role, name, api_key, created_at, last_login, is_active
            FROM users
            WHERE email = ? AND is_active = 1
        ''', (email,))

        row = cursor.fetchone()
        conn.close()

        if row and verify_password(password, row[2]):
            # Update last login
            cls.update_last_login(row[0], db_path)
            return cls(*row)

        return None

    @classmethod
    def get_by_id(cls, user_id: int, db_path: str = "users.db") -> Optional['User']:
        """Get user by ID."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, email, password_hash, role, name, api_key, created_at, last_login, is_active
            FROM users
            WHERE id = ?
        ''', (user_id,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return cls(*row)
        return None

    @classmethod
    def get_by_email(cls, email: str, db_path: str = "users.db") -> Optional['User']:
        """Get user by email."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, email, password_hash, role, name, api_key, created_at, last_login, is_active
            FROM users
            WHERE email = ?
        ''', (email,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return cls(*row)
        return None

    @classmethod
    def get_by_api_key(cls, api_key: str, db_path: str = "users.db") -> Optional['User']:
        """Get user by API key."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, email, password_hash, role, name, api_key, created_at, last_login, is_active
            FROM users
            WHERE api_key = ?
        ''', (api_key,))

        row = cursor.fetchone()
        conn.close()

        if row:
            return cls(*row)
        return None

    @classmethod
    def update_last_login(cls, user_id: int, db_path: str = "users.db"):
        """Update user's last login timestamp."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE users
            SET last_login = ?
            WHERE id = ?
        ''', (datetime.utcnow().isoformat(), user_id))

        conn.commit()
        conn.close()

    @classmethod
    def update_user(cls, user_id: int, updates: Dict[str, Any], db_path: str = "users.db") -> bool:
        """Update user information."""
        allowed_fields = ['email', 'role', 'name', 'is_active']
        update_fields = {k: v for k, v in updates.items() if k in allowed_fields}

        if not update_fields:
            return False

        set_clause = ', '.join([f"{field} = ?" for field in update_fields.keys()])
        values = list(update_fields.values()) + [user_id]

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(f'''
            UPDATE users
            SET {set_clause}
            WHERE id = ?
        ''', values)

        success = cursor.rowcount > 0
        conn.commit()
        conn.close()

        return success

    @classmethod
    def change_password(cls, user_id: int, new_password: str, db_path: str = "users.db") -> bool:
        """Change user's password."""
        password_hash = hash_password(new_password)

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE users
            SET password_hash = ?
            WHERE id = ?
        ''', (password_hash, user_id))

        success = cursor.rowcount > 0
        conn.commit()
        conn.close()

        return success

    @classmethod
    def regenerate_api_key(cls, user_id: int, db_path: str = "users.db") -> Optional[str]:
        """Regenerate user's API key."""
        new_api_key = generate_api_key()

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE users
            SET api_key = ?
            WHERE id = ?
        ''', (new_api_key, user_id))

        success = cursor.rowcount > 0
        conn.commit()
        conn.close()

        return new_api_key if success else None

    @classmethod
    def reset_password(cls, email: str, new_password: str, db_path: str = "users.db") -> bool:
        """Reset user's password using email verification."""
        password_hash = hash_password(new_password)

        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE users
            SET password_hash = ?
            WHERE email = ? AND is_active = 1
        ''', (password_hash, email))

        success = cursor.rowcount > 0
        conn.commit()
        conn.close()

        return success

    @classmethod
    def get_all_users(cls, db_path: str = "users.db") -> List['User']:
        """Get all users (admin function)."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, email, password_hash, role, name, api_key, created_at, last_login, is_active
            FROM users
            ORDER BY created_at DESC
        ''')

        rows = cursor.fetchall()
        conn.close()

        return [cls(*row) for row in rows]

    @classmethod
    def delete_user(cls, user_id: int, db_path: str = "users.db") -> bool:
        """Delete a user (admin function)."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))

        success = cursor.rowcount > 0
        conn.commit()
        conn.close()

        return success

class Session:
    """Session model for managing user sessions."""

    def __init__(self, id: int = None, user_id: int = None, token: str = "",
                 expires_at: str = "", created_at: str = ""):
        self.id = id
        self.user_id = user_id
        self.token = token
        self.expires_at = expires_at
        self.created_at = created_at

    @classmethod
    def create_table(cls, db_path: str = "users.db"):
        """Create the sessions table if it doesn't exist."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                token TEXT UNIQUE NOT NULL,
                expires_at TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')

        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_token ON sessions(token)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON sessions(user_id)')

        conn.commit()
        conn.close()

    @classmethod
    def create_session(cls, user_id: int, token: str, expires_at: datetime,
                      db_path: str = "users.db") -> Optional['Session']:
        """Create a new session."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO sessions (user_id, token, expires_at, created_at)
            VALUES (?, ?, ?, ?)
        ''', (user_id, token, expires_at.isoformat(), datetime.utcnow().isoformat()))

        session_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return cls(id=session_id, user_id=user_id, token=token,
                  expires_at=expires_at.isoformat(), created_at=datetime.utcnow().isoformat())

    @classmethod
    def get_by_token(cls, token: str, db_path: str = "users.db") -> Optional['Session']:
        """Get session by token."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, user_id, token, expires_at, created_at
            FROM sessions
            WHERE token = ? AND expires_at > ?
        ''', (token, datetime.utcnow().isoformat()))

        row = cursor.fetchone()
        conn.close()

        if row:
            return cls(*row)
        return None

    @classmethod
    def delete_expired_sessions(cls, db_path: str = "users.db"):
        """Delete expired sessions."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            DELETE FROM sessions
            WHERE expires_at <= ?
        ''', (datetime.utcnow().isoformat(),))

        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()

        return deleted_count

    @classmethod
    def delete_user_sessions(cls, user_id: int, db_path: str = "users.db"):
        """Delete all sessions for a user."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('DELETE FROM sessions WHERE user_id = ?', (user_id,))

        deleted_count = cursor.rowcount
        conn.commit()
        conn.close()

        return deleted_count

class UserQueryHistory:
    """Model for user-specific query history."""

    def __init__(self, id: int = None, user_id: int = None, question: str = "",
                 sql: str = "", timestamp: str = "", database_name: str = "",
                 table_name: str = "", model_used: str = ""):
        self.id = id
        self.user_id = user_id
        self.question = question
        self.sql = sql
        self.timestamp = timestamp
        self.database_name = database_name
        self.table_name = table_name
        self.model_used = model_used

    @classmethod
    def create_table(cls, db_path: str = "users.db"):
        """Create the user_query_history table if it doesn't exist."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_query_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                question TEXT NOT NULL,
                sql TEXT NOT NULL,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                database_name TEXT,
                table_name TEXT,
                model_used TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')

        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_query_history_user_id ON user_query_history(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_query_history_timestamp ON user_query_history(timestamp)')

        conn.commit()
        conn.close()

    @classmethod
    def save_query(cls, user_id: int, question: str, sql: str, database_name: str = "",
                  table_name: str = "", model_used: str = "", db_path: str = "users.db"):
        """Save a query to user's history."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO user_query_history
            (user_id, question, sql, timestamp, database_name, table_name, model_used)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, question, sql, datetime.utcnow().isoformat(),
              database_name, table_name, model_used))

        query_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return query_id

    @classmethod
    def get_user_history(cls, user_id: int, limit: int = 50, db_path: str = "users.db") -> List['UserQueryHistory']:
        """Get user's query history."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, user_id, question, sql, timestamp, database_name, table_name, model_used
            FROM user_query_history
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (user_id, limit))

        rows = cursor.fetchall()
        conn.close()

        return [cls(*row) for row in rows]

    @classmethod
    def delete_query(cls, query_id: int, user_id: int, db_path: str = "users.db") -> bool:
        """Delete a specific query from user's history."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            DELETE FROM user_query_history
            WHERE id = ? AND user_id = ?
        ''', (query_id, user_id))

        success = cursor.rowcount > 0
        conn.commit()
        conn.close()

        return success

class SavedQuery:
    """Model for saved queries."""

    def __init__(self, id: int = None, user_id: int = None, name: str = "",
                 question: str = "", sql: str = "", database_name: str = "",
                 table_name: str = "", created_at: str = ""):
        self.id = id
        self.user_id = user_id
        self.name = name
        self.question = question
        self.sql = sql
        self.database_name = database_name
        self.table_name = table_name
        self.created_at = created_at

    @classmethod
    def create_table(cls, db_path: str = "users.db"):
        """Create the saved_queries table if it doesn't exist."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS saved_queries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                question TEXT NOT NULL,
                sql TEXT NOT NULL,
                database_name TEXT,
                table_name TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')

        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_saved_queries_user_id ON saved_queries(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_saved_queries_name ON saved_queries(name)')

        conn.commit()
        conn.close()

    @classmethod
    def save_query(cls, user_id: int, name: str, question: str, sql: str,
                  database_name: str = "", table_name: str = "", db_path: str = "users.db") -> Optional[int]:
        """Save a query for the user."""
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO saved_queries
                (user_id, name, question, sql, database_name, table_name, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, name, question, sql, database_name, table_name, datetime.utcnow().isoformat()))

            query_id = cursor.lastrowid
            conn.commit()
            conn.close()

            return query_id

        except sqlite3.IntegrityError:
            return None  # Name already exists for this user

    @classmethod
    def get_user_saved_queries(cls, user_id: int, db_path: str = "users.db") -> List['SavedQuery']:
        """Get user's saved queries."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, user_id, name, question, sql, database_name, table_name, created_at
            FROM saved_queries
            WHERE user_id = ?
            ORDER BY created_at DESC
        ''', (user_id,))

        rows = cursor.fetchall()
        conn.close()

        return [cls(*row) for row in rows]

    @classmethod
    def delete_saved_query(cls, query_id: int, user_id: int, db_path: str = "users.db") -> bool:
        """Delete a saved query."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            DELETE FROM saved_queries
            WHERE id = ? AND user_id = ?
        ''', (query_id, user_id))

        success = cursor.rowcount > 0
        conn.commit()
        conn.close()

        return success

class ActivityLog:
    """Model for activity logging and audit trails."""

    def __init__(self, id: int = None, user_id: int = None, action: str = "",
                 details: str = "", timestamp: str = "", ip_address: str = ""):
        self.id = id
        self.user_id = user_id
        self.action = action
        self.details = details
        self.timestamp = timestamp
        self.ip_address = ip_address

    @classmethod
    def create_table(cls, db_path: str = "users.db"):
        """Create the activity_logs table if it doesn't exist."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                details TEXT,
                timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')

        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_activity_logs_user_id ON activity_logs(user_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_activity_logs_timestamp ON activity_logs(timestamp)')

        conn.commit()
        conn.close()

    @classmethod
    def log_activity(cls, user_id: int, action: str, details: str = "",
                    ip_address: str = "", db_path: str = "users.db"):
        """Log user activity."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO activity_logs (user_id, action, details, timestamp, ip_address)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, action, details, datetime.utcnow().isoformat(), ip_address))

        log_id = cursor.lastrowid
        conn.commit()
        conn.close()

        return log_id

    @classmethod
    def get_user_activity(cls, user_id: int, limit: int = 100, db_path: str = "users.db") -> List['ActivityLog']:
        """Get user's activity logs."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, user_id, action, details, timestamp, ip_address
            FROM activity_logs
            WHERE user_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (user_id, limit))

        rows = cursor.fetchall()
        conn.close()

        return [cls(*row) for row in rows]

    @classmethod
    def get_all_activity(cls, limit: int = 500, db_path: str = "users.db") -> List['ActivityLog']:
        """Get all activity logs (admin function)."""
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, user_id, action, details, timestamp, ip_address
            FROM activity_logs
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))

        rows = cursor.fetchall()
        conn.close()

        return [cls(*row) for row in rows]

# Initialize all tables
def initialize_auth_database(db_path: str = "users.db"):
    """Initialize all authentication-related tables."""
    User.create_table(db_path)
    Session.create_table(db_path)
    UserQueryHistory.create_table(db_path)
    SavedQuery.create_table(db_path)
    ActivityLog.create_table(db_path)

    # Clean up expired sessions
    Session.delete_expired_sessions(db_path)
