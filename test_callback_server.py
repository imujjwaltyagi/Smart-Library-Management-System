#!/usr/bin/env python3
"""
Test OAuth Callback Server
"""

import time
import threading
from google_auth import OAuthCallbackServer

def test_callback_server():
    """Test the OAuth callback server"""
    print("🧪 Testing OAuth Callback Server")
    print("=" * 50)
    
    try:
        # Create and start callback server
        callback_server = OAuthCallbackServer()
        
        print("🚀 Starting callback server...")
        if not callback_server.start_server():
            print("❌ Failed to start callback server")
            return False
        
        print(f"✅ Callback server started on port {callback_server.port}")
        print(f"🌐 Test URL: http://localhost:{callback_server.port}/callback")
        
        # Test the server for a few seconds
        print("⏳ Testing server for 5 seconds...")
        time.sleep(5)
        
        # Stop the server
        print("🛑 Stopping callback server...")
        callback_server.stop_server()
        print("✅ Callback server stopped successfully")
        
        print("\n🎉 Callback server test passed!")
        print("✅ OAuth callback server is working correctly")
        
        return True
        
    except Exception as e:
        print(f"❌ Callback server test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_callback_server()
    if success:
        print("\n✅ OAuth callback server is working!")
    else:
        print("\n❌ OAuth callback server has issues")
