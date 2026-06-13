import bcrypt
import jwt
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import secrets
import string
import streamlit as st
from jose import JWTError, jwt as jose_jwt

# JWT Configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Password hashing
def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

# JWT Token management
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create a JWT access token."""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify and decode a JWT token."""
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except JWTError:
        return None

# Session management
def create_session_token(user_id: int, email: str) -> str:
    """Create a session token for user authentication."""
    return create_access_token({
        "sub": str(user_id),
        "email": email,
        "type": "session"
    })

def verify_session_token(token: str) -> Optional[Dict[str, Any]]:
    """Verify a session token."""
    payload = verify_token(token)
    if payload and payload.get("type") == "session":
        return payload
    return None

# API Key generation
def generate_api_key(length: int = 32) -> str:
    """Generate a secure API key."""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))

# Password strength checker using AI
def check_password_strength(password: str) -> Dict[str, Any]:
    """
    Check password strength using AI-powered analysis.
    Returns a dictionary with score, feedback, and suggestions.
    """
    try:
        import google.generativeai as genai

        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            # Fallback to basic checks if no API key
            return basic_password_check(password)

        genai.configure(api_key=api_key)

        prompt = f"""
        Analyze the password strength for: "{password}"

        Provide a JSON response with:
        - score: 0-100 (0=very weak, 100=very strong)
        - strength: "Very Weak", "Weak", "Medium", "Strong", "Very Strong"
        - feedback: brief explanation
        - suggestions: array of improvement suggestions

        Consider: length, character variety, common patterns, dictionary words.
        """

        model = genai.GenerativeModel(
            model_name="models/gemini-pro-latest",
            generation_config={"temperature": 0.1, "max_output_tokens": 200}
        )

        response = model.generate_content(prompt)
        if hasattr(response, 'text'):
            # Parse the JSON response
            import json
            try:
                result = json.loads(response.text.strip())
                return result
            except json.JSONDecodeError:
                return basic_password_check(password)
        else:
            return basic_password_check(password)

    except Exception as e:
        return basic_password_check(password)

def basic_password_check(password: str) -> Dict[str, Any]:
    """Basic password strength check without AI."""
    score = 0
    feedback = []
    suggestions = []

    # Length check
    if len(password) < 8:
        score += 10
        feedback.append("Password is too short")
        suggestions.append("Use at least 8 characters")
    elif len(password) >= 12:
        score += 30
    elif len(password) >= 8:
        score += 20

    # Character variety
    has_lower = any(c.islower() for c in password)
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(not c.isalnum() for c in password)

    variety_score = sum([has_lower, has_upper, has_digit, has_special]) * 15
    score += variety_score

    if not has_lower:
        feedback.append("Missing lowercase letters")
        suggestions.append("Add lowercase letters (a-z)")
    if not has_upper:
        feedback.append("Missing uppercase letters")
        suggestions.append("Add uppercase letters (A-Z)")
    if not has_digit:
        feedback.append("Missing numbers")
        suggestions.append("Add numbers (0-9)")
    if not has_special:
        feedback.append("Missing special characters")
        suggestions.append("Add special characters (!@#$%^&*)")

    # Determine strength level
    if score < 30:
        strength = "Very Weak"
    elif score < 50:
        strength = "Weak"
    elif score < 70:
        strength = "Medium"
    elif score < 90:
        strength = "Strong"
    else:
        strength = "Very Strong"

    return {
        "score": min(score, 100),
        "strength": strength,
        "feedback": feedback,
        "suggestions": suggestions
    }

# Authentication decorators
def require_auth(func):
    """Decorator to require authentication for a function."""
    def wrapper(*args, **kwargs):
        if not is_authenticated():
            st.error("Please log in to access this feature.")
            st.stop()
        return func(*args, **kwargs)
    return wrapper

def require_admin(func):
    """Decorator to require admin role for a function."""
    def wrapper(*args, **kwargs):
        if not is_authenticated():
            st.error("Please log in to access this feature.")
            st.stop()

        user_role = get_current_user_role()
        if user_role != "admin":
            st.error("Admin access required.")
            st.stop()

        return func(*args, **kwargs)
    return wrapper

# Session state helpers
def is_authenticated() -> bool:
    """Check if user is currently authenticated."""
    return st.session_state.get('authenticated', False) and st.session_state.get('user_id') is not None

def get_current_user_id() -> Optional[int]:
    """Get the current authenticated user's ID."""
    return st.session_state.get('user_id')

def get_current_user_email() -> Optional[str]:
    """Get the current authenticated user's email."""
    return st.session_state.get('user_email')

def get_current_user_role() -> Optional[str]:
    """Get the current authenticated user's role."""
    return st.session_state.get('user_role')

def logout():
    """Log out the current user."""
    # Clear session state
    keys_to_clear = ['authenticated', 'user_id', 'user_email', 'user_role', 'user_name', 'session_token']
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]

def login_user(user_id: int, email: str, role: str, name: str = ""):
    """Log in a user by setting session state."""
    st.session_state.authenticated = True
    st.session_state.user_id = user_id
    st.session_state.user_email = email
    st.session_state.user_role = role
    st.session_state.user_name = name

# Input validation
def validate_email(email: str) -> bool:
    """Validate email format."""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password: str) -> tuple[bool, str]:
    """Validate password requirements."""
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."

    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter."

    if not any(c.islower() for c in password):
        return False, "Password must contain at least one lowercase letter."

    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one number."

    return True, "Password is valid."

# Security helpers
def sanitize_input(text: str) -> str:
    """Sanitize user input to prevent injection attacks."""
    # Remove potentially dangerous characters
    import re
    # Allow alphanumeric, spaces, and common punctuation
    sanitized = re.sub(r'[^\w\s@.-]', '', text)
    return sanitized.strip()

def log_activity(user_id: int, action: str, details: str = "", ip_address: str = ""):
    """Log user activity for audit trails."""
    # This will be implemented when we create the activity_logs table
    pass
