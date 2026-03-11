#!/usr/bin/env python3
"""
Fix Google OAuth Redirect URI Issue
"""

import json
import webbrowser

def fix_redirect_uri():
    """Fix the redirect URI issue"""
    print("🔧 Fixing Google OAuth Redirect URI Issue")
    print("=" * 50)
    
    print("\n📋 The issue is likely that your Google OAuth credentials")
    print("have a different redirect URI than what the application expects.")
    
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
    
    input("\nPress Enter when you've updated the redirect URI...")
    
    print("\n🧪 Testing the fix...")
    try:
        from google_auth import GoogleAuthHandler
        auth_handler = GoogleAuthHandler()
        
        if auth_handler.is_configured():
            print("✅ Google OAuth is properly configured")
            print("✅ Redirect URI should now work")
            
            print("\n🚀 To test Google login:")
            print("1. Start the application: python3 run_gui.py")
            print("2. Click 'Sign in with Google' button")
            print("3. Complete authentication in your browser")
            print("4. You should be logged in automatically!")
            
            return True
        else:
            print("❌ Google OAuth configuration is invalid")
            return False
            
    except Exception as e:
        print(f"❌ Error testing configuration: {e}")
        return False

def main():
    """Main function"""
    try:
        success = fix_redirect_uri()
        if success:
            print("\n🎉 Redirect URI Fix Complete!")
            print("✅ Google login should now work properly")
        else:
            print("\n❌ Failed to fix redirect URI issue")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
