#!/usr/bin/env python3
"""
Google OAuth Authentication Module for Library Management System

This module handles Google OAuth authentication for users.
"""

import os
import json
import webbrowser
import threading
from typing import Dict, Any, Optional
from urllib.parse import urlparse, parse_qs
import http.server
import socketserver
from datetime import datetime

try:
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import Flow
    from googleapiclient.discovery import build
    GOOGLE_AUTH_AVAILABLE = True
except ImportError:
    GOOGLE_AUTH_AVAILABLE = False
    print("Google OAuth libraries not installed. Run: pip install -r requirements.txt")

from storage import load_users, save_users, generate_id, get_user_by_email
from login_module import UserType


class GoogleAuthHandler:
    """Handles Google OAuth authentication"""
    
    def __init__(self):
        self.client_id = None
        self.client_secret = None
        self.redirect_uri = "http://localhost:8080/callback"
        # Use full scope URLs to avoid scope mismatch warnings
        self.scopes = [
            'openid',
            'https://www.googleapis.com/auth/userinfo.email',
            'https://www.googleapis.com/auth/userinfo.profile'
        ]
        self.credentials = None
        self.user_info = None
        
        # Load OAuth credentials from config file
        self.load_oauth_config()
    
    def load_oauth_config(self):
        """Load OAuth configuration from config file"""
        config_file = os.path.join(os.path.dirname(__file__), "google_oauth_config.json")
        
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    self.client_id = config.get('client_id')
                    self.client_secret = config.get('client_secret')
                    # Use redirect_uri from config if available, otherwise use default
                    if config.get('redirect_uri'):
                        self.redirect_uri = config.get('redirect_uri')
                    # Use scopes from config if available, but convert short names to full URLs
                    if config.get('scopes'):
                        scopes = config.get('scopes')
                        # Convert short scope names to full URLs if needed
                        scope_map = {
                            'email': 'https://www.googleapis.com/auth/userinfo.email',
                            'profile': 'https://www.googleapis.com/auth/userinfo.profile',
                            'openid': 'openid'
                        }
                        self.scopes = [scope_map.get(s, s) if s in scope_map else s for s in scopes]
                    print("✅ Google OAuth configuration loaded")
                    print(f"   Redirect URI: {self.redirect_uri}")
            except Exception as e:
                print(f"❌ Error loading OAuth config: {e}")
        else:
            print("⚠️  Google OAuth config file not found. Creating template...")
            self.create_oauth_config_template()
    
    def create_oauth_config_template(self):
        """Create a template OAuth configuration file"""
        config_file = os.path.join(os.path.dirname(__file__), "google_oauth_config.json")
        
        template = {
            "client_id": "YOUR_GOOGLE_CLIENT_ID.apps.googleusercontent.com",
            "client_secret": "YOUR_GOOGLE_CLIENT_SECRET",
            "instructions": {
                "1": "Go to Google Cloud Console (https://console.cloud.google.com/)",
                "2": "Create a new project or select existing one",
                "3": "Enable Google+ API",
                "4": "Go to Credentials and create OAuth 2.0 Client ID",
                "5": "Set authorized redirect URI to: http://localhost:8080/callback",
                "6": "Copy Client ID and Client Secret to this file",
                "7": "Replace YOUR_GOOGLE_CLIENT_ID and YOUR_GOOGLE_CLIENT_SECRET with actual values"
            }
        }
        
        try:
            with open(config_file, 'w') as f:
                json.dump(template, f, indent=2)
            print(f"📝 Created OAuth config template at: {config_file}")
            print("Please configure your Google OAuth credentials in the config file.")
        except Exception as e:
            print(f"❌ Error creating config template: {e}")
    
    def is_configured(self) -> bool:
        """Check if Google OAuth is properly configured"""
        return (self.client_id and 
                self.client_secret and 
                self.client_id != "YOUR_GOOGLE_CLIENT_ID.apps.googleusercontent.com" and
                self.client_secret != "YOUR_GOOGLE_CLIENT_SECRET")
    
    def get_authorization_url(self) -> Optional[str]:
        """Get Google OAuth authorization URL"""
        if not GOOGLE_AUTH_AVAILABLE:
            print("❌ Google OAuth libraries not available")
            return None
        
        if not self.is_configured():
            print("❌ Google OAuth not configured")
            return None
        
        try:
            print(f"🔗 Creating authorization URL with redirect URI: {self.redirect_uri}")
            print(f"📋 Scopes: {self.scopes}")
            
            flow = Flow.from_client_config(
                {
                    "web": {
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": [self.redirect_uri]
                    }
                },
                scopes=self.scopes,
                redirect_uri=self.redirect_uri
            )
            
            authorization_url, state = flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true',
                prompt='consent'  # Force consent screen to get refresh token
            )
            
            print(f"✅ Authorization URL created successfully")
            print(f"🔗 State: {state}")
            return authorization_url
        except Exception as e:
            print(f"❌ Error creating authorization URL: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def handle_oauth_callback(self, authorization_code: str) -> bool:
        """Handle OAuth callback with authorization code"""
        if not GOOGLE_AUTH_AVAILABLE:
            print("❌ Google OAuth libraries not available")
            return False
        
        if not authorization_code:
            print("❌ No authorization code provided")
            return False
        
        try:
            print(f"🔄 Starting token exchange with authorization code (length: {len(authorization_code)})...")
            print(f"🔗 Using redirect URI: {self.redirect_uri}")
            print(f"🔑 Client ID: {self.client_id[:20]}...")
            
            flow = Flow.from_client_config(
                {
                    "web": {
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "redirect_uris": [self.redirect_uri]
                    }
                },
                scopes=self.scopes,
                redirect_uri=self.redirect_uri
            )
            
            print("✅ Flow created successfully")
            print("🔄 Exchanging authorization code for access token...")
            
            # Exchange authorization code for credentials
            # Make sure redirect_uri matches exactly what was used in authorization URL
            print(f"🔍 Verifying redirect URI match: {self.redirect_uri}")
            print(f"🔍 Scopes being used: {self.scopes}")
            
            # Exchange authorization code for token
            # Use manual token exchange to avoid oauthlib scope validation issues
            token_response = None
            use_manual_exchange = False
            
            try:
                # Try using the flow's fetch_token first
                token_response = flow.fetch_token(code=authorization_code)
                print("✅ Token fetched successfully via Flow")
            except Exception as e:
                error_msg = str(e)
                error_type = type(e).__name__
                
                # Check if this is a scope-related warning/error
                is_scope_issue = (
                    "Scope has changed" in error_msg or 
                    ("scope" in error_msg.lower() and ("changed" in error_msg.lower() or "mismatch" in error_msg.lower()))
                )
                
                if is_scope_issue:
                    print(f"⚠️  Scope validation issue detected: {error_msg}")
                    print("🔄 Using manual token exchange to bypass scope validation...")
                    use_manual_exchange = True
                else:
                    # For other errors, raise normally
                    print(f"❌ OAuth error ({error_type}): {error_msg}")
                    raise
            
            # If scope issue occurred, use manual token exchange
            if use_manual_exchange:
                try:
                    import requests
                    
                    print("🔄 Making manual token exchange request...")
                    token_url = "https://oauth2.googleapis.com/token"
                    token_data = {
                        'code': authorization_code,
                        'client_id': self.client_id,
                        'client_secret': self.client_secret,
                        'redirect_uri': self.redirect_uri,
                        'grant_type': 'authorization_code'
                    }
                    
                    response = requests.post(token_url, data=token_data)
                    print(f"📋 Token response status: {response.status_code}")
                    
                    if response.status_code == 200:
                        token_json = response.json()
                        print("✅ Manual token exchange successful")
                        
                        # Create credentials from the token response
                        from google.oauth2.credentials import Credentials
                        self.credentials = Credentials(
                            token=token_json.get('access_token'),
                            refresh_token=token_json.get('refresh_token'),
                            token_uri=token_url,
                            client_id=self.client_id,
                            client_secret=self.client_secret,
                            scopes=token_json.get('scope', '').split() if isinstance(token_json.get('scope'), str) else (token_json.get('scope', []) if isinstance(token_json.get('scope'), list) else self.scopes)
                        )
                        token_response = token_json
                        print("✅ Credentials created from manual token exchange")
                    else:
                        error_text = response.text
                        print(f"❌ Manual token exchange failed: {response.status_code}")
                        print(f"   Error response: {error_text}")
                        raise Exception(f"Token exchange failed: {response.status_code} - {error_text}")
                        
                except ImportError:
                    print("❌ requests library not available for manual token exchange")
                    raise Exception("Cannot perform manual token exchange - requests library not installed")
                except Exception as manual_error:
                    print(f"❌ Manual token exchange failed: {manual_error}")
                    raise
            else:
                # Use credentials from flow if we used the normal method
                if hasattr(flow, 'credentials') and flow.credentials:
                    self.credentials = flow.credentials
                    print("✅ Using credentials from flow")
            
            # Verify we have credentials
            if not self.credentials:
                print("❌ Failed to obtain credentials after token exchange")
                print("   Possible causes:")
                print("   1. Invalid or expired authorization code")
                print("   2. Redirect URI mismatch between app and Google Cloud Console")
                print("   3. Invalid client credentials")
                print("   4. Authorization code already used")
                print("   5. Scope validation error")
                return False
            
            # Log token response details
            if isinstance(token_response, dict):
                print(f"📋 Token response: {list(token_response.keys())}")
                if 'access_token' in token_response:
                    print("✅ Access token received")
                if 'refresh_token' in token_response:
                    print("✅ Refresh token received")
            elif token_response:
                print(f"📋 Token response type: {type(token_response)}")
            
            print("✅ Access token obtained successfully")
            print("🔄 Fetching user information from Google...")
            
            # Get user info
            service = build('oauth2', 'v2', credentials=self.credentials)
            user_info = service.userinfo().get().execute()
            self.user_info = user_info
            
            if not self.user_info:
                print("❌ Failed to retrieve user information")
                return False
            
            print(f"✅ User information retrieved: {user_info.get('email', 'Unknown')}")
            return True
            
        except Exception as e:
            print(f"❌ Error handling OAuth callback: {e}")
            import traceback
            print("Full error traceback:")
            traceback.print_exc()
            return False
    
    def get_user_info(self) -> Optional[Dict[str, Any]]:
        """Get authenticated user information"""
        return self.user_info
    
    def create_or_get_user(self, default_role: str = "STUDENT") -> Optional[Dict[str, Any]]:
        """Create or get existing user from Google OAuth"""
        if not self.user_info:
            return None
        
        try:
            users = load_users()
            email = self.user_info.get('email', '').lower()
            name = self.user_info.get('name', '')
            
            # Check if user already exists
            existing_user = get_user_by_email(users, email)
            if existing_user:
                print(f"✅ Existing user found: {existing_user['name']}")
                return existing_user
            
            # Create new user
            new_user = {
                "id": generate_id("usr"),
                "name": name,
                "email": email,
                "password": "",  # No password for OAuth users
                "role": default_role,
                "google_id": self.user_info.get('id', ''),
                "created_via": "google_oauth",
                "created_at": datetime.now().isoformat()
            }
            
            users.append(new_user)
            save_users(users)
            
            print(f"✅ New user created via Google OAuth: {name}")
            return new_user
            
        except Exception as e:
            print(f"❌ Error creating/getting user: {e}")
            return None


class OAuthCallbackServer:
    """Simple HTTP server to handle OAuth callback"""
    
    def __init__(self, port=8080):
        self.port = port
        self.server = None
        self.authorization_code = None
        self.server_thread = None
    
    def start_server(self):
        """Start the callback server in a separate thread"""
        try:
            handler = self.create_callback_handler()
            # Try to bind to the specified port first, then fallback
            ports_to_try = [self.port] + [p for p in [8080, 8081, 8082, 8083, 8084] if p != self.port]
            
            for port in ports_to_try:
                try:
                    self.server = socketserver.TCPServer(("localhost", port), handler)
                    # Allow port reuse to avoid "Address already in use" errors
                    self.server.allow_reuse_address = True
                    self.port = port  # Update port to actual port used
                    self.server_thread = threading.Thread(target=self.server.serve_forever)
                    self.server_thread.daemon = True
                    self.server_thread.start()
                    print(f"🌐 OAuth callback server started on port {self.port}")
                    return True
                except OSError as e:
                    if port == self.port:
                        # If the requested port fails, warn but continue
                        print(f"⚠️  Port {port} is busy, trying alternative ports...")
                        print(f"   Error: {e}")
                    continue
            
            print("❌ Could not find an available port for OAuth callback")
            print("   Please close other applications using ports 8080-8084")
            return False
        except Exception as e:
            print(f"❌ Error starting callback server: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def stop_server(self):
        """Stop the callback server"""
        if self.server:
            self.server.shutdown()
            self.server.server_close()
            print("🛑 OAuth callback server stopped")
    
    def create_callback_handler(self):
        """Create callback handler class"""
        parent_server = self  # Capture parent server reference
        
        class CallbackHandler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                """Handle GET request"""
                if self.path.startswith('/callback'):
                    # Parse authorization code from URL
                    parsed_url = urlparse(self.path)
                    query_params = parse_qs(parsed_url.query)
                    
                    if 'code' in query_params:
                        auth_code = query_params['code'][0]
                        # Set authorization code on parent server instance
                        parent_server.authorization_code = auth_code
                        print(f"🔑 Authorization code received: {auth_code[:20]}...")
                        print(f"✅ Authorization code stored in server: {parent_server.authorization_code is not None}")
                        print(f"📋 Full callback URL: {self.path}")
                        print(f"📋 Query params: {dict(query_params)}")
                        
                        # Check for error in callback
                        if 'error' in query_params:
                            error = query_params['error'][0]
                            error_desc = query_params.get('error_description', [''])[0]
                            print(f"❌ OAuth error in callback: {error} - {error_desc}")
                            parent_server.authorization_code = None  # Clear on error
                        
                        # Send success response
                        self.send_response(200)
                        self.send_header('Content-type', 'text/html')
                        self.end_headers()
                        
                        html_response = """
                        <!DOCTYPE html>
                        <html>
                        <head>
                            <title>Authentication Successful</title>
                            <style>
                                body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }
                                .success { color: #28a745; font-size: 24px; }
                                .message { color: #6c757d; font-size: 16px; margin-top: 20px; }
                            </style>
                        </head>
                        <body>
                            <div class="success">✅ Authentication Successful!</div>
                            <div class="message">You can now close this window and return to the application.</div>
                            <script>
                                // Auto-close window after 2 seconds
                                setTimeout(function() {
                                    window.close();
                                }, 2000);
                            </script>
                        </body>
                        </html>
                        """
                        
                        self.wfile.write(html_response.encode())
                    elif 'error' in query_params:
                        # Handle error from OAuth provider
                        error = query_params['error'][0]
                        error_description = query_params.get('error_description', ['Unknown error'])[0]
                        print(f"❌ OAuth error: {error} - {error_description}")
                        
                        self.send_response(400)
                        self.send_header('Content-type', 'text/html')
                        self.end_headers()
                        
                        html_response = f"""
                        <!DOCTYPE html>
                        <html>
                        <head>
                            <title>Authentication Failed</title>
                            <style>
                                body {{ font-family: Arial, sans-serif; text-align: center; padding: 50px; }}
                                .error {{ color: #dc3545; font-size: 24px; }}
                                .message {{ color: #6c757d; font-size: 16px; margin-top: 20px; }}
                            </style>
                        </head>
                        <body>
                            <div class="error">❌ Authentication Failed</div>
                            <div class="message">{error_description}</div>
                            <div class="message">Please close this window and try again.</div>
                        </body>
                        </html>
                        """
                        
                        self.wfile.write(html_response.encode())
                    else:
                        # Send error response for missing code
                        self.send_response(400)
                        self.send_header('Content-type', 'text/html')
                        self.end_headers()
                        
                        html_response = """
                        <!DOCTYPE html>
                        <html>
                        <head>
                            <title>Authentication Failed</title>
                            <style>
                                body { font-family: Arial, sans-serif; text-align: center; padding: 50px; }
                                .error { color: #dc3545; font-size: 24px; }
                                .message { color: #6c757d; font-size: 16px; margin-top: 20px; }
                            </style>
                        </head>
                        <body>
                            <div class="error">❌ Authentication Failed</div>
                            <div class="message">No authorization code received. Please try again.</div>
                        </body>
                        </html>
                        """
                        
                        self.wfile.write(html_response.encode())
                else:
                    # Handle other paths
                    self.send_response(404)
                    self.send_header('Content-type', 'text/html')
                    self.end_headers()
                    self.wfile.write(b'404 Not Found')
            
            def log_message(self, format, *args):
                """Suppress default logging"""
                pass
        
        return CallbackHandler
    
    def get_authorization_code(self) -> Optional[str]:
        """Get the authorization code from callback"""
        return self.authorization_code


def test_google_auth():
    """Test Google OAuth functionality"""
    print("Testing Google OAuth functionality...")
    
    auth_handler = GoogleAuthHandler()
    
    if not auth_handler.is_configured():
        print("❌ Google OAuth not configured. Please set up your credentials.")
        return False
    
    print("✅ Google OAuth is configured")
    return True


if __name__ == "__main__":
    test_google_auth()
