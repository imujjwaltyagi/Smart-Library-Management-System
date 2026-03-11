#!/usr/bin/env python3
"""
Google Login Setup Script for Library Management System
"""

import json
import os
import webbrowser

def setup_google_login():
    """Interactive Google login setup"""
    print("🔗 Google Login Setup for Library Management System")
    print("=" * 60)
    
    print("\n📋 This will help you add Google login to your library system.")
    print("You'll need a Google Cloud Console account to proceed.")
    
    # Check if already configured
    config_file = "google_oauth_config.json"
    if os.path.exists(config_file):
        try:
            with open(config_file, 'r') as f:
                config = json.load(f)
                if config.get("setup_complete", False):
                    print("\n✅ Google OAuth is already configured!")
                    print("✅ Google login should be available in the application.")
                    return True
        except:
            pass
    
    print("\n🔧 STEP 1: Google Cloud Console Setup")
    print("-" * 40)
    print("1. Go to Google Cloud Console: https://console.cloud.google.com/")
    print("2. Create a new project or select existing one")
    print("3. Enable Google People API")
    print("4. Create OAuth 2.0 Client ID")
    print("5. Set redirect URI to: http://localhost:8080/callback")
    print("6. Copy your Client ID and Client Secret")
    
    print("\n🌐 Opening Google Cloud Console...")
    try:
        webbrowser.open("https://console.cloud.google.com/")
        print("✅ Google Cloud Console opened in your browser")
    except:
        print("⚠️  Could not open browser automatically")
        print("   Please go to: https://console.cloud.google.com/")
    
    input("\nPress Enter when you have your Client ID and Client Secret...")
    
    print("\n🔑 STEP 2: Enter Your Credentials")
    print("-" * 40)
    
    client_id = input("Enter your Google Client ID: ").strip()
    client_secret = input("Enter your Google Client Secret: ").strip()
    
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
        "scopes": ["openid", "email", "profile"],
        "setup_complete": True
    }
    
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        print("✅ Configuration saved successfully!")
        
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
        success = setup_google_login()
        if success:
            print("\n🎉 Google Login Setup Complete!")
            print("=" * 60)
            print("✅ Google login is now available in your library system!")
            print("\n🚀 To use Google login:")
            print("1. Start the application: python3 run_gui.py")
            print("2. Click 'Sign in with Google' button")
            print("3. Complete authentication in your browser")
            print("4. You'll be automatically logged in!")
            print("\n🎯 Features you now have:")
            print("• One-click Google login")
            print("• Automatic account creation")
            print("• Secure OAuth authentication")
            print("• Seamless user experience")
        else:
            print("\n❌ Setup failed. Please check your credentials and try again.")
            print("📋 Make sure you:")
            print("• Have valid Google OAuth credentials")
            print("• Set the correct redirect URI")
            print("• Enabled Google People API")
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")

if __name__ == "__main__":
    main()
