#!/usr/bin/env python3
"""
Debug OAuth Callback Issue
"""

import time
import threading
from google_auth import OAuthCallbackServer, GoogleAuthHandler

def debug_oauth_callback():
    """Debug the OAuth callback issue"""
    print("🔍 Debugging OAuth Callback Issue")
    print("=" * 50)
    
    print("\n📋 The issue is that the browser authentication works,")
    print("but the application isn't receiving the callback properly.")
    
    # Test callback server
    print("\n🧪 Testing callback server...")
    callback_server = OAuthCallbackServer()
    
    if not callback_server.start_server():
        print("❌ Failed to start callback server")
        return False
    
    print(f"✅ Callback server started on port {callback_server.port}")
    print(f"🌐 Callback URL: http://localhost:{callback_server.port}/callback")
    
    # Test authorization URL
    print("\n🧪 Testing authorization URL...")
    auth_handler = GoogleAuthHandler()
    auth_url = auth_handler.get_authorization_url()
    
    if not auth_url:
        print("❌ Failed to generate authorization URL")
        callback_server.stop_server()
        return False
    
    print("✅ Authorization URL generated")
    print(f"🔗 URL: {auth_url[:50]}...")
    
    print("\n📋 To test the complete flow:")
    print("1. Open the authorization URL in your browser")
    print("2. Complete the authentication")
    print("3. Check if the callback is received")
    
    # Wait for callback
    print("\n⏳ Waiting for callback (30 seconds)...")
    start_time = time.time()
    
    while time.time() - start_time < 30:
        auth_code = callback_server.get_authorization_code()
        if auth_code:
            print(f"✅ Authorization code received: {auth_code[:20]}...")
            
            # Test the callback processing
            print("🔄 Testing callback processing...")
            if auth_handler.handle_oauth_callback(auth_code):
                print("✅ OAuth callback processed successfully")
                
                # Test user creation
                user = auth_handler.create_or_get_user()
                if user:
                    print(f"✅ User created: {user.get('name')}")
                    print("✅ Complete OAuth flow is working!")
                else:
                    print("❌ Failed to create user")
            else:
                print("❌ OAuth callback processing failed")
            
            break
        time.sleep(0.5)
    else:
        print("⏰ No callback received within 30 seconds")
        print("This suggests the redirect URI might be wrong")
    
    # Stop server
    callback_server.stop_server()
    print("🛑 Callback server stopped")
    
    return True

if __name__ == "__main__":
    debug_oauth_callback()
