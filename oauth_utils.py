import os
import streamlit as st
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
import requests
from typing import Optional, Dict, Any
from user_models import User, ActivityLog

# OAuth Configuration
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID")
GOOGLE_CLIENT_SECRET = os.getenv("GOOGLE_CLIENT_SECRET")
GOOGLE_REDIRECT_URI = os.getenv("GOOGLE_REDIRECT_URI", "urn:ietf:wg:oauth:2.0:oob")

# Google OAuth scopes
SCOPES = [
    'https://www.googleapis.com/auth/userinfo.email',
    'https://www.googleapis.com/auth/userinfo.profile',
    'openid'
]

class GoogleOAuth:
    """Google OAuth integration for authentication."""

    @staticmethod
    def create_flow():
        """Create OAuth flow for Google authentication."""
        if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
            raise ValueError("Google OAuth credentials not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET environment variables.")

        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": GOOGLE_CLIENT_ID,
                    "client_secret": GOOGLE_CLIENT_SECRET,
                    "redirect_uris": [GOOGLE_REDIRECT_URI],
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token"
                }
            },
            scopes=SCOPES
        )
        flow.redirect_uri = GOOGLE_REDIRECT_URI
        return flow

    @staticmethod
    def get_authorization_url():
        """Get the authorization URL for Google OAuth."""
        try:
            flow = GoogleOAuth.create_flow()
            authorization_url, state = flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true',
                prompt='consent'
            )
            # Store state in session for verification
            st.session_state.oauth_state = state
            return authorization_url
        except Exception as e:
            st.error(f"Error creating authorization URL: {str(e)}")
            return None

    @staticmethod
    def exchange_code_for_token(code: str) -> Optional[Dict[str, Any]]:
        """Exchange authorization code for access token."""
        try:
            flow = GoogleOAuth.create_flow()
            flow.fetch_token(code=code)
            credentials = flow.credentials

            return {
                'access_token': credentials.token,
                'refresh_token': credentials.refresh_token,
                'expires_at': credentials.expiry.isoformat() if credentials.expiry else None,
                'token_type': 'Bearer'
            }
        except Exception as e:
            st.error(f"Error exchanging code for token: {str(e)}")
            return None

    @staticmethod
    def get_user_info(access_token: str) -> Optional[Dict[str, Any]]:
        """Get user information from Google using access token."""
        try:
            headers = {
                'Authorization': f'Bearer {access_token}'
            }
            response = requests.get(
                'https://www.googleapis.com/oauth2/v2/userinfo',
                headers=headers
            )

            if response.status_code == 200:
                user_data = response.json()
                return {
                    'id': user_data.get('id'),
                    'email': user_data.get('email'),
                    'name': user_data.get('name'),
                    'given_name': user_data.get('given_name'),
                    'family_name': user_data.get('family_name'),
                    'picture': user_data.get('picture'),
                    'verified_email': user_data.get('verified_email', False)
                }
            else:
                st.error(f"Failed to get user info: {response.status_code}")
                return None

        except Exception as e:
            st.error(f"Error getting user info: {str(e)}")
            return None

    @staticmethod
    def authenticate_with_google(code: str, db_path: str = "users.db") -> Optional[User]:
        """Complete Google OAuth authentication and return user."""
        try:
            # Exchange code for token
            token_data = GoogleOAuth.exchange_code_for_token(code)
            if not token_data:
                return None

            # Get user info
            user_info = GoogleOAuth.get_user_info(token_data['access_token'])
            if not user_info:
                return None

            # Check if user exists
            existing_user = User.get_by_email(user_info['email'], db_path)

            if existing_user:
                # Update last login
                User.update_last_login(existing_user.id, db_path)
                # Log activity
                ActivityLog.log_activity(
                    existing_user.id,
                    "google_login",
                    f"Logged in via Google OAuth",
                    db_path=db_path
                )
                return existing_user
            else:
                # Create new user
                # Generate a random password for OAuth users (they won't use it)
                import secrets
                import string
                temp_password = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(16))

                new_user = User.create_user(
                    email=user_info['email'],
                    password=temp_password,
                    role="user",
                    name=user_info.get('name', ''),
                    db_path=db_path
                )

                if new_user:
                    # Log activity
                    ActivityLog.log_activity(
                        new_user.id,
                        "google_signup",
                        f"Account created via Google OAuth",
                        db_path=db_path
                    )
                    return new_user

            return None

        except Exception as e:
            st.error(f"OAuth authentication error: {str(e)}")
            return None

def render_google_login_button():
    """Render Google login button in Streamlit."""
    if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
        st.warning("Google OAuth not configured. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET environment variables.")
        return

    # Custom CSS for Google button
    st.markdown("""
    <style>
    .google-btn {
        display: inline-block;
        background: #4285f4;
        color: white;
        padding: 10px 20px;
        border-radius: 5px;
        text-decoration: none;
        font-family: Arial, sans-serif;
        font-size: 14px;
        border: none;
        cursor: pointer;
        width: 100%;
        text-align: center;
        margin: 10px 0;
    }
    .google-btn:hover {
        background: #3367d6;
    }
    </style>
    """, unsafe_allow_html=True)

    if st.button("🔵 Sign in with Google", key="google_login"):
        auth_url = GoogleOAuth.get_authorization_url()
        if auth_url:
            st.markdown(f"""
            <a href="{auth_url}" target="_blank" class="google-btn">
                🔵 Continue with Google
            </a>
            """, unsafe_allow_html=True)
            st.info("Click the button above to sign in with Google. You'll be redirected back here after authentication.")

def handle_oauth_callback(code: str, db_path: str = "users.db"):
    """Handle OAuth callback with authorization code."""
    if not code:
        st.error("No authorization code provided.")
        return False

    user = GoogleOAuth.authenticate_with_google(code, db_path)
    if user:
        from auth_utils import login_user
        login_user(user.id, user.email, user.role, user.name)

        # Success message
        st.success(f"Welcome back, {user.name or user.email}!")

        # Log successful login
        ActivityLog.log_activity(
            user.id,
            "login_success",
            f"Successful login via Google OAuth",
            db_path=db_path
        )

        return True
    else:
        st.error("Authentication failed. Please try again.")
        return False

# OAuth callback handler for Streamlit
def oauth_callback_handler(db_path: str = "users.db"):
    """Handle OAuth callback in Streamlit app."""
    # Check for OAuth callback parameters
    query_params = st.query_params

    if 'code' in query_params:
        code = query_params['code']
        state = query_params.get('state', '')

        # Verify state if stored
        if hasattr(st.session_state, 'oauth_state') and st.session_state.oauth_state != state:
            st.error("Invalid OAuth state. Please try again.")
            return False

        # Clear the query parameters
        st.query_params.clear()

        # Handle the callback
        return handle_oauth_callback(code, db_path)

    return False
