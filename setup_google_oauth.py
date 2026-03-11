#!/usr/bin/env python3
"""
Google OAuth Setup Script for Library Management System

This script helps you set up Google OAuth authentication for the library system.
"""

import os
import json
import webbrowser
from typing import Dict, Any

def setup_google_oauth():
    """Interactive setup for Google OAuth"""
    print("=" * 60)
    print("GOOGLE OAUTH SETUP FOR LIBRARY MANAGEMENT SYSTEM")
    print("=" * 60)
    print()
    
    print("This setup will help you configure Google OAuth authentication.")
    print("You'll need a Google Cloud Console account to proceed.")
    print()
    
    # Check if config already exists
    config_file = "google_oauth_config.json"
    if os.path.exists(config_file):
        print(f"📁 Found existing config file: {config_file}")
        response = input("Do you want to update it? (y/n): ").strip().lower()
        if response != 'y':
            print("Setup cancelled.")
            return
    
    print("\n🔧 STEP 1: Google Cloud Console Setup")
    print("-" * 40)
    print("1. Go to Google Cloud Console: https://console.cloud.google.com/")
    print("2. Create a new project or select an existing one")
    print("3. Enable the Google+ API (or Google People API)")
    print("4. Go to 'Credentials' in the left sidebar")
    print("5. Click 'Create Credentials' > 'OAuth 2.0 Client ID'")
    print("6. Choose 'Web application' as the application type")
    print("7. Set the authorized redirect URI to: http://localhost:8080/callback")
    print()
    
    input("Press Enter when you've completed the Google Cloud Console setup...")
    
    print("\n🔑 STEP 2: Enter Your OAuth Credentials")
    print("-" * 40)
    
    # Get credentials from user
    client_id = input("Enter your Google OAuth Client ID: ").strip()
    client_secret = input("Enter your Google OAuth Client Secret: ").strip()
    
    if not client_id or not client_secret:
        print("❌ Error: Both Client ID and Client Secret are required!")
        return
    
    # Validate credentials format
    if not client_id.endswith('.apps.googleusercontent.com'):
        print("⚠️  Warning: Client ID should end with '.apps.googleusercontent.com'")
        response = input("Continue anyway? (y/n): ").strip().lower()
        if response != 'y':
            return
    
    # Create config
    config = {
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": "http://localhost:8080/callback",
        "scopes": ["openid", "email", "profile"],
        "setup_date": "2024-01-01",  # Will be updated
        "instructions": {
            "1": "Go to Google Cloud Console (https://console.cloud.google.com/)",
            "2": "Create a new project or select existing one",
            "3": "Enable Google+ API or Google People API",
            "4": "Go to Credentials and create OAuth 2.0 Client ID",
            "5": "Set authorized redirect URI to: http://localhost:8080/callback",
            "6": "Copy Client ID and Client Secret to this file"
        }
    }
    
    # Save config
    try:
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"✅ Configuration saved to {config_file}")
    except Exception as e:
        print(f"❌ Error saving configuration: {e}")
        return
    
    print("\n🧪 STEP 3: Test the Configuration")
    print("-" * 40)
    
    try:
        from google_auth import GoogleAuthHandler
        auth_handler = GoogleAuthHandler()
        
        if auth_handler.is_configured():
            print("✅ Google OAuth is properly configured!")
            print("✅ You can now use Google login in the library system.")
        else:
            print("❌ Configuration validation failed.")
            return
            
    except ImportError:
        print("⚠️  Google OAuth libraries not installed.")
        print("Please install them first:")
        print("pip install -r requirements.txt")
        return
    except Exception as e:
        print(f"❌ Error testing configuration: {e}")
        return
    
    print("\n🎉 SETUP COMPLETE!")
    print("=" * 60)
    print("Google OAuth is now configured for your library system.")
    print("Users can now sign in with their Google accounts.")
    print()
    print("To start the application:")
    print("python3 run_gui.py")
    print()
    print("To test Google login:")
    print("1. Start the application")
    print("2. Click 'Sign in with Google' button")
    print("3. Complete authentication in your browser")
    print("4. You'll be automatically logged in!")

def check_requirements():
    """Check if required packages are installed"""
    print("🔍 Checking requirements...")
    
    required_packages = [
        'google-auth',
        'google-auth-oauthlib', 
        'google-auth-httplib2',
        'google-api-python-client'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'google-api-python-client':
                import googleapiclient.discovery
            else:
                __import__(package.replace('-', '_'))
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package}")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("Please install them with:")
        print("pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed!")
    return True

def main():
    """Main setup function"""
    print("Welcome to Google OAuth Setup!")
    print()
    
    # Check requirements
    if not check_requirements():
        print("\nPlease install the required packages and run this script again.")
        return
    
    print()
    
    # Run setup
    try:
        setup_google_oauth()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        print("Please check your configuration and try again.")

if __name__ == "__main__":
    main()
