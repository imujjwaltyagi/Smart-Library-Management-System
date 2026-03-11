#!/usr/bin/env python3
"""
Simple Google OAuth Configuration Helper
"""

import json
import os

def configure_google_oauth():
    """Simple configuration helper"""
    print("🔧 Google OAuth Configuration Helper")
    print("=" * 50)
    
    config_file = "google_oauth_config.json"
    
    print("\n📋 You need to get your Google OAuth credentials from Google Cloud Console:")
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
    
    # Create configuration
    config = {
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": "http://localhost:8080/callback",
        "scopes": ["openid", "email", "profile"]
    }
    
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"✅ Configuration saved to {config_file}")
        
        # Test the configuration
        print("\n🧪 Testing configuration...")
        try:
            from google_auth import GoogleAuthHandler
            auth_handler = GoogleAuthHandler()
            
            if auth_handler.is_configured():
                print("✅ Google OAuth is properly configured!")
                print("✅ You can now use Google login in the library system.")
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
            print("\n🎉 Setup Complete!")
            print("You can now start the application with: python3 run_gui.py")
        else:
            print("\n❌ Setup failed. Please check your credentials and try again.")
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")

if __name__ == "__main__":
    main()
