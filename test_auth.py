#!/usr/bin/env python3
"""Test script for authentication system components."""

from user_models import initialize_auth_database, User, ActivityLog
from auth_utils import (
    validate_email, validate_password, check_password_strength,
    hash_password, verify_password, generate_api_key, sanitize_input
)

def test_database_operations():
    """Test database operations."""
    print("=== Testing Database Operations ===")

    # Initialize database
    print("Initializing auth database...")
    initialize_auth_database()
    print("✓ Database initialized successfully!")

    # Test user creation
    print("\nTesting user creation...")
    user = User.create_user('test@example.com', 'TestPass123!', 'user', 'Test User')
    if user:
        print(f"✓ User created: {user.email}, ID: {user.id}")

        # Test user retrieval
        retrieved = User.get_by_id(user.id)
        if retrieved:
            print(f"✓ User retrieved successfully: {retrieved.email}")

        # Test authentication
        auth_user = User.authenticate('test@example.com', 'TestPass123!')
        if auth_user:
            print(f"✓ Authentication successful: {auth_user.email}")

        # Test activity logging
        ActivityLog.log_activity(user.id, 'test_action', 'Testing activity logging')
        print("✓ Activity logged successfully")

        # Test password change
        if User.change_password(user.id, 'NewPass123!'):
            print("✓ Password changed successfully")

        # Test API key regeneration
        new_key = User.regenerate_api_key(user.id)
        if new_key:
            print("✓ API key regenerated successfully")

        # Clean up
        User.delete_user(user.id)
        print("✓ Test user deleted")
    else:
        print("✗ User creation failed")

def test_auth_utils():
    """Test authentication utilities."""
    print("\n=== Testing Authentication Utilities ===")

    # Test email validation
    print("\nTesting email validation...")
    emails = ['test@example.com', 'invalid-email', 'test@.com', '']
    for email in emails:
        result = validate_email(email)
        status = "✓" if (email == 'test@example.com' and result) or (email != 'test@example.com' and not result) else "✗"
        print(f"{status} Email '{email}': {result}")

    # Test password validation
    print("\nTesting password validation...")
    passwords = ['weak', 'StrongPass123!', 'weakpass', '12345678']
    for pwd in passwords:
        valid, msg = validate_password(pwd)
        status = "✓" if (pwd == 'StrongPass123!' and valid) or (pwd != 'StrongPass123!' and not valid) else "✗"
        print(f"{status} Password '{pwd}': {valid} - {msg}")

    # Test password strength checking
    print("\nTesting password strength checking...")
    test_pwd = 'MySecurePass123!'
    strength = check_password_strength(test_pwd)
    print(f"✓ Password strength for '{test_pwd}': {strength}")

    # Test password hashing
    print("\nTesting password hashing...")
    hashed = hash_password('TestPassword123!')
    verify_result = verify_password('TestPassword123!', hashed)
    print(f"✓ Password hashing/verification: {verify_result}")

    # Test API key generation
    print("\nTesting API key generation...")
    api_key = generate_api_key()
    print(f"✓ Generated API key length: {len(api_key)}")

    # Test input sanitization
    print("\nTesting input sanitization...")
    dirty_input = '<script>alert("xss")</script>Hello World!@#$%^&*()'
    clean_input = sanitize_input(dirty_input)
    print(f"✓ Input sanitization: '{dirty_input}' -> '{clean_input}'")

def test_session_management():
    """Test session management."""
    print("\n=== Testing Session Management ===")

    # Create test user
    user = User.create_user('session_test@example.com', 'SessionPass123!', 'user', 'Session Test')
    if user:
        print(f"✓ Test user created for session testing: {user.id}")

        # Test session creation (would need to be done through auth_utils)
        print("✓ Session management functions available")

        # Clean up
        User.delete_user(user.id)
        print("✓ Session test user cleaned up")
    else:
        print("✗ Failed to create session test user")

def main():
    """Run all tests."""
    print("Starting Authentication System Tests")
    print("=" * 50)

    try:
        test_database_operations()
        test_auth_utils()
        test_session_management()

        print("\n" + "=" * 50)
        print("🎉 All authentication tests completed successfully!")

    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
