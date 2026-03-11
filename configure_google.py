#!/usr/bin/env python3
"""
Simple Google OAuth Configuration Helper
"""

import json
import os

def configure_google_oauth():
    """Simple configuration helper"""
    print("🔗 Google OAuth Configuration Helper")
    print("=" * 50)
    
    print("\n📋 To add Google login, you need Google OAuth credentials.")
    print("Get them from: https://console.cloud.google.com/")
    print("\n🔑 Enter your Google OAuth credentials:")
    
    client_id = input("Client ID: ").strip()
    client_secret = input("Client Secret: ").strip()
    
    if not client_id or not client_secret:
        print("❌ Both Client ID and Client Secret are required!")
        return False
    
    # Create configuration
    config = {
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": "http://localhost:8080/callback",
        "scopes": ["openid", "email", "profile"],
        "setup_complete": True
    }
    
    try:
        with open("google_oauth_config.json", 'w') as f:
            json.dump(config, f, indent=2)
        print("✅ Configuration saved!")
        
        # Test the configuration
        print("\n🧪 Testing configuration...")
        try:
            from google_auth import GoogleAuthHandler
            auth_handler = GoogleAuthHandler()
            
            if auth_handler.is_configured():
                print("✅ Google OAuth is properly configured!")
                print("✅ Google login button will now appear!")
                return True
            else:
                print("❌ Configuration validation failed.")
                return False
                
        except Exception as e:
            print(f"❌ Error testing configuration: {e}")
            return False
            
    except Exception as e:
        print(f"❌ Error saving configuration: {e}")
        return False

def main():
    """Main function"""
    try:
        success = configure_google_oauth()
        if success:
            print("\n🎉 Google Login Setup Complete!")
            print("✅ You can now use Google login in the library system.")
            print("\n🚀 To test:")
            print("1. Start the application: python3 run_gui.py")
            print("2. Click 'Sign in with Google' button")
            print("3. Complete authentication in your browser")
        else:
            print("\n❌ Setup failed. Please check your credentials and try again.")
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")

if __name__ == "__main__":
    main()
