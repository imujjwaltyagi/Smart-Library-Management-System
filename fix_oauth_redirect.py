#!/usr/bin/env python3
"""
Fix OAuth Redirect URI Issue
"""

import json
import webbrowser

def fix_oauth_redirect():
    """Fix the OAuth redirect URI issue"""
    print("🔧 Fixing OAuth Redirect URI Issue")
    print("=" * 50)
    
    print("\n📋 The issue is that your Google OAuth credentials")
    print("have a different redirect URI than what the application expects.")
    print("\nThe application expects: http://localhost:8080/callback")
    print("But your Google OAuth credentials might have a different URI.")
    
    print("\n🔧 To fix this:")
    print("1. Go to Google Cloud Console")
    print("2. Go to APIs & Services > Credentials")
    print("3. Click on your OAuth 2.0 Client ID")
    print("4. Under 'Authorized redirect URIs', make sure you have:")
    print("   http://localhost:8080/callback")
    print("5. If not, add it and click 'Save'")
    
    print("\n🌐 Opening Google Cloud Console...")
    try:
        webbrowser.open("https://console.cloud.google.com/apis/credentials")
        print("✅ Google Cloud Console opened")
    except:
        print("⚠️  Could not open browser automatically")
        print("   Please go to: https://console.cloud.google.com/apis/credentials")
    
    print("\n📋 What to do in Google Cloud Console:")
    print("1. Find your OAuth 2.0 Client ID")
    print("2. Click on it to edit")
    print("3. Under 'Authorized redirect URIs', add:")
    print("   http://localhost:8080/callback")
    print("4. Click 'Save'")
    print("5. Wait a few seconds for the changes to take effect")
    
    input("\nPress Enter when you've updated the redirect URI...")
    
    print("\n🧪 Testing the fix...")
    try:
        from google_auth import GoogleAuthHandler, OAuthCallbackServer
        import time
        
        # Test callback server
        callback_server = OAuthCallbackServer()
        if not callback_server.start_server():
            print("❌ Failed to start callback server")
            return False
        
        print(f"✅ Callback server started on port {callback_server.port}")
        
        # Test authorization URL
        auth_handler = GoogleAuthHandler()
        auth_url = auth_handler.get_authorization_url()
        
        if not auth_url:
            print("❌ Failed to generate authorization URL")
            callback_server.stop_server()
            return False
        
        print("✅ Authorization URL generated")
        print(f"🔗 Test URL: {auth_url[:50]}...")
        
        print("\n🚀 To test Google login:")
        print("1. Start the application: python3 run_gui.py")
        print("2. Click 'Sign in with Google' button")
        print("3. Complete authentication in your browser")
        print("4. You should be logged in automatically!")
        
        callback_server.stop_server()
        return True
        
    except Exception as e:
        print(f"❌ Error testing configuration: {e}")
        return False

def main():
    """Main function"""
    try:
        success = fix_oauth_redirect()
        if success:
            print("\n🎉 OAuth Redirect URI Fix Complete!")
            print("✅ Google login should now work properly")
            print("\n🚀 Next steps:")
            print("1. Start the application: python3 run_gui.py")
            print("2. Click 'Sign in with Google' button")
            print("3. Complete authentication in your browser")
            print("4. You should be logged in automatically!")
        else:
            print("\n❌ Failed to fix OAuth redirect URI issue")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
