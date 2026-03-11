#!/usr/bin/env python3
"""
Debug script to test OAuth flow and see exact error messages
"""
import json
import sys
from google_auth import GoogleAuthHandler, OAuthCallbackServer
import webbrowser
import time

def test_oauth_flow():
    """Test the complete OAuth flow with detailed debugging"""
    print("=" * 60)
    print("OAuth Flow Debug Test")
    print("=" * 60)
    
    # Initialize handler
    auth_handler = GoogleAuthHandler()
    
    if not auth_handler.is_configured():
        print("❌ Google OAuth not configured")
        return False
    
    print(f"✅ OAuth configured")
    print(f"   Client ID: {auth_handler.client_id[:30]}...")
    print(f"   Redirect URI: {auth_handler.redirect_uri}")
    print(f"   Scopes: {auth_handler.scopes}")
    
    # Get authorization URL
    print("\n1. Getting authorization URL...")
    auth_url = auth_handler.get_authorization_url()
    if not auth_url:
        print("❌ Failed to get authorization URL")
        return False
    
    print(f"✅ Authorization URL: {auth_url[:80]}...")
    
    # Start callback server
    print("\n2. Starting callback server...")
    import re
    port_match = re.search(r':(\d+)', auth_handler.redirect_uri)
    port = int(port_match.group(1)) if port_match else 8080
    
    callback_server = OAuthCallbackServer(port=port)
    if not callback_server.start_server():
        print("❌ Failed to start callback server")
        return False
    
    print(f"✅ Callback server started on port {callback_server.port}")
    
    # Open browser
    print("\n3. Opening browser for authentication...")
    print("   Please complete authentication in the browser")
    webbrowser.open(auth_url)
    
    # Wait for callback
    print("\n4. Waiting for OAuth callback...")
    print("   (Timeout: 120 seconds)")
    
    timeout = 120
    start_time = time.time()
    auth_code = None
    
    while time.time() - start_time < timeout:
        auth_code = callback_server.get_authorization_code()
        if auth_code:
            print(f"✅ Authorization code received: {auth_code[:30]}...")
            break
        time.sleep(0.5)
    
    if not auth_code:
        print("❌ Timeout: No authorization code received")
        callback_server.stop_server()
        return False
    
    # Process callback
    print("\n5. Processing OAuth callback...")
    print(f"   Code length: {len(auth_code)}")
    print(f"   Redirect URI: {auth_handler.redirect_uri}")
    
    try:
        success = auth_handler.handle_oauth_callback(auth_code)
        if success:
            print("✅ Token exchange successful!")
            
            # Get user info
            user_info = auth_handler.get_user_info()
            if user_info:
                print(f"✅ User info retrieved:")
                print(f"   Name: {user_info.get('name')}")
                print(f"   Email: {user_info.get('email')}")
                
                # Test user creation
                print("\n6. Testing user creation...")
                user = auth_handler.create_or_get_user()
                if user:
                    print(f"✅ User created/retrieved: {user.get('name')}")
                    print("✅ Complete OAuth flow successful!")
                    callback_server.stop_server()
                    return True
                else:
                    print("❌ Failed to create/get user")
            else:
                print("❌ No user info retrieved")
        else:
            print("❌ Token exchange failed")
    except Exception as e:
        print(f"❌ Error during token exchange: {e}")
        import traceback
        traceback.print_exc()
    finally:
        callback_server.stop_server()
    
    return False

if __name__ == "__main__":
    success = test_oauth_flow()
    sys.exit(0 if success else 1)

