#!/usr/bin/env python3
"""
Test Google OAuth Configuration
"""

def test_google_config():
    """Test if Google OAuth is properly configured"""
    print("🧪 Testing Google OAuth Configuration")
    print("=" * 50)
    
    try:
        from google_auth import GoogleAuthHandler
        auth_handler = GoogleAuthHandler()
        
        if auth_handler.is_configured():
            print("✅ Google OAuth is properly configured!")
            print("✅ Google login button should appear in the application.")
            print("✅ You can now use 'Sign in with Google' feature.")
            return True
        else:
            print("❌ Google OAuth is not configured.")
            print("❌ Please configure your Google OAuth credentials.")
            print("\n📋 To configure:")
            print("1. Get credentials from Google Cloud Console")
            print("2. Edit google_oauth_config.json file")
            print("3. Replace placeholder values with actual credentials")
            return False
            
    except Exception as e:
        print(f"❌ Error testing configuration: {e}")
        return False

if __name__ == "__main__":
    test_google_config()
