#!/usr/bin/env python3
"""
Easy Google OAuth Setup - Step by Step Guide
"""

import json
import webbrowser
import time

def easy_google_setup():
    """Super easy Google OAuth setup"""
    print("🔗 Easy Google OAuth Setup")
    print("=" * 50)
    print("\n📋 This will help you add Google login to your library system.")
    print("Don't worry - I'll guide you through every step!")
    
    print("\n🎯 What is Google OAuth?")
    print("It's like the 'Sign in with Google' buttons you see on websites.")
    print("Users can login with their Google accounts instead of creating new passwords.")
    
    print("\n🚀 Let's get started!")
    print("\nSTEP 1: Go to Google Cloud Console")
    print("-" * 40)
    print("I'll open Google Cloud Console for you...")
    
    try:
        webbrowser.open("https://console.cloud.google.com/")
        print("✅ Google Cloud Console opened in your browser")
    except:
        print("⚠️  Could not open browser automatically")
        print("   Please go to: https://console.cloud.google.com/")
    
    print("\n📋 What to do in Google Cloud Console:")
    print("1. Sign in with your Google account")
    print("2. Click 'Select a project' at the top")
    print("3. Click 'New Project'")
    print("4. Name it 'Library Management System'")
    print("5. Click 'Create'")
    
    input("\nPress Enter when you've created the project...")
    
    print("\nSTEP 2: Enable Google People API")
    print("-" * 40)
    print("1. In the left menu, click 'APIs & Services'")
    print("2. Click 'Library'")
    print("3. Search for 'Google People API'")
    print("4. Click on it and click 'Enable'")
    
    input("\nPress Enter when you've enabled the API...")
    
    print("\nSTEP 3: Create OAuth Credentials")
    print("-" * 40)
    print("1. In the left menu, click 'APIs & Services'")
    print("2. Click 'Credentials'")
    print("3. Click 'Create Credentials'")
    print("4. Click 'OAuth 2.0 Client ID'")
    print("5. Choose 'Web application'")
    print("6. Name it 'Library Management System'")
    print("7. Under 'Authorized redirect URIs', click 'Add URI'")
    print("8. Type exactly: http://localhost:8080/callback")
    print("9. Click 'Create'")
    
    input("\nPress Enter when you've created the credentials...")
    
    print("\nSTEP 4: Copy Your Credentials")
    print("-" * 40)
    print("You should see a popup with your credentials:")
    print("• Client ID (long string ending with .apps.googleusercontent.com)")
    print("• Client Secret (string starting with GOCSPX-)")
    print("\nCopy both of these - you'll need them next!")
    
    input("\nPress Enter when you've copied your credentials...")
    
    print("\nSTEP 5: Configure the Library System")
    print("-" * 40)
    
    client_id = input("Paste your Client ID here: ").strip()
    client_secret = input("Paste your Client Secret here: ").strip()
    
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
        print("✅ Configuration saved successfully!")
        
        # Test the configuration
        print("\n🧪 Testing your configuration...")
        try:
            from google_auth import GoogleAuthHandler
            auth_handler = GoogleAuthHandler()
            
            if auth_handler.is_configured():
                print("✅ Google OAuth is properly configured!")
                print("✅ Google login button will now appear!")
                return True
            else:
                print("❌ Configuration validation failed.")
                print("Please check your credentials and try again.")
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
        success = easy_google_setup()
        if success:
            print("\n🎉 CONGRATULATIONS!")
            print("=" * 50)
            print("✅ Google login is now available in your library system!")
            print("\n🚀 To test Google login:")
            print("1. Start the application: python3 run_gui.py")
            print("2. Look for 'Sign in with Google' button")
            print("3. Click it to test")
            print("4. Complete authentication in your browser")
            print("5. You'll be automatically logged in!")
            print("\n🎯 What you now have:")
            print("• One-click Google login")
            print("• Automatic account creation")
            print("• Secure authentication")
            print("• Professional user experience")
        else:
            print("\n❌ Setup failed. Please try again.")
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
