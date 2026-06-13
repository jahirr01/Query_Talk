import streamlit as st
import time
from auth_utils import (
    validate_email, validate_password, check_password_strength,
    login_user, logout, is_authenticated, get_current_user_id,
    get_current_user_email, get_current_user_role, sanitize_input
)
from user_models import User, ActivityLog
from oauth_utils import render_google_login_button, oauth_callback_handler
import re

def show_toast(message: str, type: str = "info", duration: int = 3):
    """Show a toast notification."""
    toast_class = f"toast-{type}"
    st.markdown(f"""
    <div class="toast {toast_class}" id="toast">
        {message}
    </div>
    <script>
        setTimeout(function() {{
            document.getElementById('toast').style.display = 'none';
        }}, {duration * 1000});
    </script>
    """, unsafe_allow_html=True)

def show_loading_spinner(text: str = "Loading..."):
    """Show a loading spinner."""
    with st.spinner(text):
        time.sleep(0.5)

def login_page():
    """Render the login page."""
    st.markdown('<div class="auth-container">', unsafe_allow_html=True)

    st.markdown('<h1 class="auth-title">🔐 Welcome Back</h1>', unsafe_allow_html=True)

    # Check for OAuth callback
    if oauth_callback_handler():
        st.success("Successfully logged in with Google!")
        time.sleep(1)
        st.rerun()

    with st.form("login_form", clear_on_submit=True):
        st.markdown('<div class="auth-form">', unsafe_allow_html=True)

        email = st.text_input(
            "Email",
            placeholder="Enter your email",
            help="Enter your registered email address"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
            help="Enter your password"
        )

        col1, col2 = st.columns([1, 1])

        with col1:
            login_button = st.form_submit_button("🔑 Login", use_container_width=True)

        with col2:
            signup_button = st.form_submit_button("📝 Sign Up", use_container_width=True)

        st.markdown('</div>', unsafe_allow_html=True)

        if login_button:
            if not email or not password:
                show_toast("Please fill in all fields.", "error")
            elif not validate_email(email):
                show_toast("Please enter a valid email address.", "error")
            else:
                show_loading_spinner("Authenticating...")

                # Sanitize inputs
                email = sanitize_input(email)

                # Authenticate user
                user = User.authenticate(email, password)
                if user:
                    login_user(user.id, user.email, user.role, user.name)

                    # Log activity
                    ActivityLog.log_activity(
                        user.id,
                        "login_success",
                        f"User logged in successfully",
                        db_path="users.db"
                    )

                    show_toast(f"Welcome back, {user.name or user.email}!", "success")
                    time.sleep(1)
                    st.rerun()
                else:
                    # Log failed attempt
                    ActivityLog.log_activity(
                        0,  # No user ID for failed login
                        "login_failed",
                        f"Failed login attempt for email: {email}",
                        db_path="users.db"
                    )
                    show_toast("Invalid email or password.", "error")

        if signup_button:
            st.session_state.show_signup = True
            st.rerun()

    # Google OAuth
    st.markdown("---")
    st.markdown("### Or continue with")
    render_google_login_button()

    # Links
    st.markdown('<div class="auth-links">', unsafe_allow_html=True)
    if st.button("Forgot Password?", key="forgot_password"):
        st.session_state.show_forgot_password = True
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

def signup_page():
    """Render the signup page."""
    st.markdown('<div class="auth-container">', unsafe_allow_html=True)

    st.markdown('<h1 class="auth-title">📝 Create Account</h1>', unsafe_allow_html=True)

    with st.form("signup_form", clear_on_submit=True):
        st.markdown('<div class="auth-form">', unsafe_allow_html=True)

        name = st.text_input(
            "Full Name",
            placeholder="Enter your full name",
            help="Enter your full name"
        )

        email = st.text_input(
            "Email",
            placeholder="Enter your email",
            help="Enter a valid email address"
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Create a password",
            help="Password must be at least 8 characters with uppercase, lowercase, and number"
        )

        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            placeholder="Confirm your password",
            help="Re-enter your password"
        )

        # Password strength indicator
        if password:
            strength = check_password_strength(password)
            st.markdown(f"""
            <div class="password-strength strength-{strength['strength'].lower().replace(' ', '-')}">
                Strength: {strength['strength']} ({strength['score']}/100)
            </div>
            """, unsafe_allow_html=True)

            if strength['feedback']:
                with st.expander("💡 Password Tips"):
                    for tip in strength['suggestions']:
                        st.markdown(f"• {tip}")

        agree_terms = st.checkbox("I agree to the Terms of Service and Privacy Policy")

        col1, col2 = st.columns([1, 1])

        with col1:
            signup_button = st.form_submit_button("📝 Create Account", use_container_width=True)

        with col2:
            back_button = st.form_submit_button("⬅️ Back to Login", use_container_width=True)

        st.markdown('</div>', unsafe_allow_html=True)

        if signup_button:
            if not all([name, email, password, confirm_password]):
                show_toast("Please fill in all fields.", "error")
            elif not validate_email(email):
                show_toast("Please enter a valid email address.", "error")
            elif password != confirm_password:
                show_toast("Passwords do not match.", "error")
            elif not validate_password(password)[0]:
                show_toast(validate_password(password)[1], "error")
            elif not agree_terms:
                show_toast("Please agree to the Terms of Service.", "error")
            else:
                show_loading_spinner("Creating account...")

                # Sanitize inputs
                name = sanitize_input(name)
                email = sanitize_input(email)

                # Create user
                user = User.create_user(email, password, role="user", name=name)
                if user:
                    login_user(user.id, user.email, user.role, user.name)

                    # Log activity
                    ActivityLog.log_activity(
                        user.id,
                        "signup_success",
                        f"New user account created",
                        db_path="users.db"
                    )

                    show_toast(f"Welcome to QueryTalk AI, {user.name}!", "success")
                    time.sleep(1)
                    st.rerun()
                else:
                    show_toast("Email already exists. Please use a different email.", "error")

        if back_button:
            st.session_state.show_signup = False
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

def forgot_password_page():
    """Render the forgot password page."""
    st.markdown('<div class="auth-container">', unsafe_allow_html=True)

    st.markdown('<h1 class="auth-title">🔑 Reset Password</h1>', unsafe_allow_html=True)

    st.info("Password reset functionality will be implemented in the next update.")

    if st.button("⬅️ Back to Login"):
        st.session_state.show_forgot_password = False
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

def user_profile_page():
    """Render the user profile page."""
    if not is_authenticated():
        st.error("Please log in to access your profile.")
        return

    user_id = get_current_user_id()
    user_email = get_current_user_email()
    user_role = get_current_user_role()

    st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
    st.markdown('<h2>👤 User Profile</h2>', unsafe_allow_html=True)

    # Get user details
    user = User.get_by_id(user_id)
    if user:
        col1, col2 = st.columns([1, 2])

        with col1:
            st.markdown(f"**Name:** {user.name or 'Not set'}")
            st.markdown(f"**Email:** {user.email}")
            st.markdown(f"**Role:** {user.role.title()}")
            st.markdown(f"**Member since:** {user.created_at.split('T')[0] if user.created_at else 'Unknown'}")
            st.markdown(f"**Last login:** {user.last_login.split('T')[0] if user.last_login else 'Never'}")

        with col2:
            st.markdown("### Account Actions")

            if st.button("🔑 Change Password"):
                st.session_state.show_change_password = True
                st.rerun()

            if st.button("🔄 Regenerate API Key"):
                new_api_key = User.regenerate_api_key(user_id)
                if new_api_key:
                    show_toast("API Key regenerated successfully!", "success")
                    ActivityLog.log_activity(
                        user_id,
                        "api_key_regenerated",
                        "User regenerated their API key",
                        db_path="users.db"
                    )
                else:
                    show_toast("Failed to regenerate API key.", "error")

            st.markdown("**API Key:**")
            st.code(user.api_key, language="text")

    st.markdown('</div>', unsafe_allow_html=True)

def change_password_page():
    """Render the change password page."""
    if not is_authenticated():
        st.error("Please log in to change your password.")
        return

    st.markdown('<div class="auth-container">', unsafe_allow_html=True)
    st.markdown('<h1 class="auth-title">🔑 Change Password</h1>', unsafe_allow_html=True)

    with st.form("change_password_form", clear_on_submit=True):
        st.markdown('<div class="auth-form">', unsafe_allow_html=True)

        current_password = st.text_input(
            "Current Password",
            type="password",
            placeholder="Enter your current password"
        )

        new_password = st.text_input(
            "New Password",
            type="password",
            placeholder="Enter your new password"
        )

        confirm_password = st.text_input(
            "Confirm New Password",
            type="password",
            placeholder="Confirm your new password"
        )

        # Password strength indicator
        if new_password:
            strength = check_password_strength(new_password)
            st.markdown(f"""
            <div class="password-strength strength-{strength['strength'].lower().replace(' ', '-')}">
                Strength: {strength['strength']} ({strength['score']}/100)
            </div>
            """, unsafe_allow_html=True)

        col1, col2 = st.columns([1, 1])

        with col1:
            change_button = st.form_submit_button("🔄 Change Password", use_container_width=True)

        with col2:
            cancel_button = st.form_submit_button("❌ Cancel", use_container_width=True)

        st.markdown('</div>', unsafe_allow_html=True)

        if change_button:
            user_id = get_current_user_id()
            user = User.get_by_id(user_id)

            if not all([current_password, new_password, confirm_password]):
                show_toast("Please fill in all fields.", "error")
            elif not User.authenticate(user.email, current_password):
                show_toast("Current password is incorrect.", "error")
            elif new_password != confirm_password:
                show_toast("New passwords do not match.", "error")
            elif not validate_password(new_password)[0]:
                show_toast(validate_password(new_password)[1], "error")
            else:
                if User.change_password(user_id, new_password):
                    ActivityLog.log_activity(
                        user_id,
                        "password_changed",
                        "User changed their password",
                        db_path="users.db"
                    )
                    show_toast("Password changed successfully!", "success")
                    time.sleep(1)
                    st.session_state.show_change_password = False
                    st.rerun()
                else:
                    show_toast("Failed to change password.", "error")

        if cancel_button:
            st.session_state.show_change_password = False
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

def admin_dashboard():
    """Render the admin dashboard."""
    if not is_authenticated() or get_current_user_role() != "admin":
        st.error("Admin access required.")
        return

    st.markdown('<div class="admin-panel">', unsafe_allow_html=True)
    st.markdown('<h1 class="admin-title">👑 Admin Dashboard</h1>', unsafe_allow_html=True)

    # User management
    st.markdown("### 👥 User Management")

    users = User.get_all_users()
    if users:
        user_data = []
        for user in users:
            user_data.append({
                "ID": user.id,
                "Name": user.name or "N/A",
                "Email": user.email,
                "Role": user.role,
                "Status": "Active" if user.is_active else "Inactive",
                "Created": user.created_at.split('T')[0] if user.created_at else "N/A",
                "Last Login": user.last_login.split('T')[0] if user.last_login else "Never"
            })

        st.dataframe(user_data, use_container_width=True)

        # User actions
        st.markdown("### User Actions")
        col1, col2, col3 = st.columns(3)

        with col1:
            selected_user_id = st.selectbox(
                "Select User",
                options=[user.id for user in users],
                format_func=lambda x: f"{x} - {[u.email for u in users if u.id == x][0]}"
            )

        with col2:
            if st.button("🔄 Toggle Active Status"):
                user = User.get_by_id(selected_user_id)
                if user:
                    new_status = not user.is_active
                    if User.update_user(selected_user_id, {"is_active": new_status}):
                        status_text = "activated" if new_status else "deactivated"
                        show_toast(f"User {status_text} successfully!", "success")
                        ActivityLog.log_activity(
                            get_current_user_id(),
                            "user_status_changed",
                            f"Admin changed user {selected_user_id} status to {status_text}",
                            db_path="users.db"
                        )
                        st.rerun()
                    else:
                        show_toast("Failed to update user status.", "error")

        with col3:
            if st.button("🗑️ Delete User", type="secondary"):
                if st.checkbox("Confirm deletion"):
                    if User.delete_user(selected_user_id):
                        show_toast("User deleted successfully!", "success")
                        ActivityLog.log_activity(
                            get_current_user_id(),
                            "user_deleted",
                            f"Admin deleted user {selected_user_id}",
                            db_path="users.db"
                        )
                        st.rerun()
                    else:
                        show_toast("Failed to delete user.", "error")

    # System statistics
    st.markdown("### 📊 System Statistics")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Users", len(users))

    with col2:
        active_users = len([u for u in users if u.is_active])
        st.metric("Active Users", active_users)

    with col3:
        admin_users = len([u for u in users if u.role == "admin"])
        st.metric("Admin Users", admin_users)

    with col4:
        recent_logins = len([u for u in users if u.last_login and
                           (time.time() - time.mktime(time.strptime(u.last_login.split('T')[0], "%Y-%m-%d"))) < 86400*7])
        st.metric("Recent Logins (7d)", recent_logins)

    st.markdown('</div>', unsafe_allow_html=True)

def render_auth_pages():
    """Main function to render authentication pages based on session state."""
    # Initialize session state
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False

    # Handle page routing
    if is_authenticated():
        # User is logged in
        if st.sidebar.button("🚪 Logout"):
            logout()
            show_toast("Logged out successfully!", "info")
            st.rerun()

        # Show user info in sidebar
        user_email = get_current_user_email()
        user_role = get_current_user_role()
        st.sidebar.markdown(f"**👤 {user_email}**")
        st.sidebar.markdown(f"**Role:** {user_role.title()}")

        # Navigation
        page = st.sidebar.radio("Navigation", [
            "🏠 Dashboard",
            "👤 Profile",
            "📊 Analytics",
            "👑 Admin" if user_role == "admin" else None
        ])

        if page == "🏠 Dashboard":
            user_dashboard()
        elif page == "👤 Profile":
            if st.session_state.get('show_change_password', False):
                change_password_page()
            else:
                user_profile_page()
        elif page == "📊 Analytics":
            user_analytics()
        elif page == "👑 Admin" and user_role == "admin":
            admin_dashboard()

    else:
        # User is not logged in
        if st.session_state.get('show_signup', False):
            signup_page()
        elif st.session_state.get('show_forgot_password', False):
            forgot_password_page()
        else:
            login_page()

def user_dashboard():
    """Render the user dashboard."""
    st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
    st.markdown('<h1>🏠 Welcome to QueryTalk AI</h1>', unsafe_allow_html=True)
    st.markdown('<p>Your intelligent SQL query assistant with AI-powered insights.</p>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Quick stats
    user_id = get_current_user_id()
    query_count = len(UserQueryHistory.get_user_history(user_id, limit=1000))
    saved_queries = len(SavedQuery.get_user_saved_queries(user_id))

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown('<div class="dashboard-metric">', unsafe_allow_html=True)
        st.markdown(f'<div class="dashboard-value">{query_count}</div>', unsafe_allow_html=True)
        st.markdown('<div class="dashboard-label">Total Queries</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="dashboard-metric">', unsafe_allow_html=True)
        st.markdown(f'<div class="dashboard-value">{saved_queries}</div>', unsafe_allow_html=True)
        st.markdown('<div class="dashboard-label">Saved Queries</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown('<div class="dashboard-metric">', unsafe_allow_html=True)
        st.markdown('<div class="dashboard-value">AI</div>', unsafe_allow_html=True)
        st.markdown('<div class="dashboard-label">Powered</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

def user_analytics():
    """Render user analytics page."""
    st.markdown('<div class="dashboard-card">', unsafe_allow_html=True)
    st.markdown('<h2>📊 Your Analytics</h2>', unsafe_allow_html=True)

    user_id = get_current_user_id()
    history = UserQueryHistory.get_user_history(user_id, limit=100)

    if history:
        # Query frequency over time
        st.markdown("### Query History")
        history_data = []
        for item in history[:20]:  # Show last 20 queries
            history_data.append({
                "Date": item.timestamp.split('T')[0],
                "Question": item.question[:50] + "..." if len(item.question) > 50 else item.question,
                "Database": item.database_name or "N/A",
                "Model": item.model_used or "N/A"
            })

        st.dataframe(history_data, use_container_width=True)

        # Database usage
        db_usage = {}
        for item in history:
            db = item.database_name or "Unknown"
            db_usage[db] = db_usage.get(db, 0) + 1

        st.markdown("### Database Usage")
        st.bar_chart(db_usage)

    else:
        st.info("No query history available yet. Start by asking some questions!")

    st.markdown('</div>', unsafe_allow_html=True)
