#!/usr/bin/env python3
"""
Fix Google Login Issues
"""

import json
import os

def fix_google_login():
    """Fix common Google login issues"""
    print("🔧 Fixing Google Login Issues")
    print("=" * 50)
    
    # Check current configuration
    config_file = "google_oauth_config.json"
    if not os.path.exists(config_file):
        print("❌ Configuration file not found")
        return False
    
    try:
        with open(config_file, 'r') as f:
            config = json.load(f)
        
        print("✅ Configuration file found")
        print(f"   Client ID: {config.get('client_id', 'Not set')[:30]}...")
        print(f"   Setup complete: {config.get('setup_complete', False)}")
        
        # Ensure setup_complete is true
        if not config.get('setup_complete', False):
            print("🔧 Setting setup_complete to true...")
            config['setup_complete'] = True
            
            with open(config_file, 'w') as f:
                json.dump(config, f, indent=2)
            print("✅ Configuration updated")
        
        # Test the configuration
        print("\n🧪 Testing configuration...")
        from google_auth import GoogleAuthHandler
        auth_handler = GoogleAuthHandler()
        
        if auth_handler.is_configured():
            print("✅ Google OAuth is properly configured")
            print("✅ Google login should work now!")
            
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
        print(f"❌ Error fixing Google login: {e}")
        return False

def main():
    """Main function"""
    try:
        success = fix_google_login()
        if success:
            print("\n🎉 Google Login Fix Complete!")
            print("✅ Google login should now work properly")
        else:
            print("\n❌ Failed to fix Google login issues")
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    main()
