#!/usr/bin/env python3
"""
Interactive Google OAuth Setup Script
"""

import json
import os

def setup_google_credentials():
    """Interactive setup for Google OAuth credentials"""
    print("🔧 Google OAuth Setup")
    print("=" * 50)
    
    print("\n📋 First, get your Google OAuth credentials:")
    print("1. Go to: https://console.cloud.google.com/")
    print("2. Create OAuth 2.0 Client ID")
    print("3. Set redirect URI to: http://localhost:8080/callback")
    print("4. Copy your Client ID and Client Secret")
    
    print("\n🔑 Enter your Google OAuth credentials:")
    
    client_id = input("Client ID: ").strip()
    client_secret = input("Client Secret: ").strip()
    
    if not client_id or not client_secret:
        print("❌ Both Client ID and Client Secret are required!")
        return False
    
    # Validate format
    if not client_id.endswith('.apps.googleusercontent.com'):
        print("⚠️  Warning: Client ID should end with '.apps.googleusercontent.com'")
        response = input("Continue anyway? (y/n): ").strip().lower()
        if response != 'y':
            return False
    
    # Create configuration
    config = {
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": "http://localhost:8080/callback",
        "scopes": ["openid", "email", "profile"]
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
                print("✅ Google login button will now appear in the application!")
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
    """Main setup function"""
    try:
        success = setup_google_credentials()
        if success:
            print("\n🎉 Google OAuth Setup Complete!")
            print("✅ You can now use Google login in the library system.")
            print("\n🚀 To test Google login:")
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
