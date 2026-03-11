#!/usr/bin/env python3
"""
Test Google Login Integration
"""

def test_google_login_integration():
    """Test the complete Google login integration"""
    print("🧪 Testing Google Login Integration")
    print("=" * 50)
    
    try:
        # Test 1: Check if Google OAuth is configured
        print("1. Testing Google OAuth configuration...")
        from google_auth import GoogleAuthHandler
        auth_handler = GoogleAuthHandler()
        
        if not auth_handler.is_configured():
            print("❌ Google OAuth is not configured")
            return False
        
        print("✅ Google OAuth is configured")
        
        # Test 2: Check if authorization URL can be generated
        print("2. Testing authorization URL generation...")
        auth_url = auth_handler.get_authorization_url()
        
        if not auth_url:
            print("❌ Failed to generate authorization URL")
            return False
        
        print("✅ Authorization URL generated successfully")
        print(f"   URL: {auth_url[:50]}...")
        
        # Test 3: Check if callback server can be started
        print("3. Testing callback server...")
        from google_auth import OAuthCallbackServer
        callback_server = OAuthCallbackServer()
        
        try:
            callback_server.start_server()
            print("✅ Callback server started successfully")
            callback_server.stop_server()
            print("✅ Callback server stopped successfully")
        except Exception as e:
            print(f"❌ Callback server test failed: {e}")
            return False
        
        # Test 4: Check if user creation works
        print("4. Testing user creation...")
        try:
            # Create a test user
            test_user = {
                "id": "test_google_user_123",
                "name": "Test Google User",
                "email": "test@google.com",
                "role": "STUDENT",
                "google_id": "google_123",
                "created_via": "google_oauth"
            }
            
            from storage import load_users, save_users
            users = load_users()
            users.append(test_user)
            save_users(users)
            print("✅ User creation test passed")
            
            # Clean up test user
            users = [u for u in users if u.get("id") != "test_google_user_123"]
            save_users(users)
            
        except Exception as e:
            print(f"❌ User creation test failed: {e}")
            return False
        
        print("\n🎉 All Google Login Integration Tests Passed!")
        print("✅ Google OAuth is properly configured")
        print("✅ Authorization URL generation works")
        print("✅ Callback server works")
        print("✅ User creation works")
        print("\n🚀 Google login should work in the application!")
        
        return True
        
    except Exception as e:
        print(f"❌ Google login integration test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_google_login_integration()
    if success:
        print("\n✅ Google login integration is working correctly!")
    else:
        print("\n❌ Google login integration has issues that need to be fixed.")
