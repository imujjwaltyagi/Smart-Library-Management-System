import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Any, Optional, Callable
from storage import load_users, save_users, generate_id
from login_module import UserType
from google_auth import GoogleAuthHandler, OAuthCallbackServer
import threading
import time


class LoginGUI:
    def __init__(self, parent_window: tk.Tk, on_login_success: Callable[[Dict[str, Any]], None]):
        self.parent_window = parent_window
        self.on_login_success = on_login_success
        self.google_auth = GoogleAuthHandler()
        self.oauth_server = None
        self.setup_login_screen()
    
    def setup_login_screen(self):
        """Display the login/register screen"""
        # Clear any existing widgets
        for widget in self.parent_window.winfo_children():
            widget.destroy()
        
        # Main container with gradient-like background
        main_frame = tk.Frame(self.parent_window, bg='#F8F9FA')
        main_frame.pack(expand=True, fill='both', padx=0, pady=0)
        
        # Create a centered container
        center_frame = tk.Frame(main_frame, bg='#F8F9FA')
        center_frame.pack(expand=True, fill='both')
        
        # Login card with shadow effect
        card_container = tk.Frame(center_frame, bg='#F8F9FA')
        card_container.pack(expand=True, fill='both', padx=50, pady=50)
        
        # Main login card
        login_card = tk.Frame(card_container, bg='white', relief='flat', bd=0)
        login_card.pack(expand=True, fill='both')
        
        # Add subtle border
        login_card.configure(highlightbackground='#E9ECEF', highlightthickness=1)
        
        # Login form with better spacing
        login_frame = tk.Frame(login_card, bg='white')
        login_frame.pack(expand=True, fill='both', padx=60, pady=60)
        
        # Title with better typography
        title_label = tk.Label(login_frame, 
                              text="Smart Library Management System", 
                              font=('Segoe UI', 28, 'bold'),
                              bg='white',
                              fg='#2C3E50')
        title_label.pack(pady=(0, 40))
        
        # Subtitle
        subtitle_label = tk.Label(login_frame, 
                                 text="Sign in to your account", 
                                 font=('Segoe UI', 14),
                                 bg='white',
                                 fg='#6C757D')
        subtitle_label.pack(pady=(0, 30))
        
        # Email field with better styling
        email_label = tk.Label(login_frame, text="Email Address", font=('Segoe UI', 12, 'bold'), bg='white', fg='#495057')
        email_label.pack(anchor='w', pady=(0, 8))
        self.email_entry = tk.Entry(login_frame, font=('Segoe UI', 12), width=35, relief='solid', bd=1)
        self.email_entry.pack(pady=(0, 20))
        
        # Password field with better styling
        password_label = tk.Label(login_frame, text="Password", font=('Segoe UI', 12, 'bold'), bg='white', fg='#495057')
        password_label.pack(anchor='w', pady=(0, 8))
        self.password_entry = tk.Entry(login_frame, font=('Segoe UI', 12), width=35, show='*', relief='solid', bd=1)
        self.password_entry.pack(pady=(0, 30))
        
        # Buttons frame with better spacing
        buttons_frame = tk.Frame(login_frame, bg='white')
        buttons_frame.pack(fill='x', pady=(0, 20))
        
        # Login button
        login_btn = ttk.Button(buttons_frame, 
                              text="Sign In", 
                              style='Primary.TButton',
                              command=self.login)
        login_btn.pack(side='left', padx=(0, 15))
        
        # Register button
        register_btn = ttk.Button(buttons_frame, 
                                 text="Create Account", 
                                 style='Success.TButton',
                                 command=self.show_register_dialog)
        register_btn.pack(side='left')
        
        # Divider
        divider_frame = tk.Frame(login_frame, bg='white')
        divider_frame.pack(fill='x', pady=(20, 20))
        
        # Divider line
        tk.Frame(divider_frame, bg='#E9ECEF', height=1).pack(fill='x')
        
        # "Or" text
        or_label = tk.Label(divider_frame, 
                           text="or", 
                           font=('Segoe UI', 12),
                           bg='white',
                           fg='#6C757D')
        or_label.pack(pady=10)
        
        # Google login button (only show if configured)
        if self.google_auth.is_configured():
            google_btn = ttk.Button(login_frame, 
                                   text="🔗 Sign in with Google", 
                                   style='Warning.TButton',
                                   command=self.google_login)
            google_btn.pack(fill='x', pady=(0, 20))
        else:
            # Show setup message instead of button
            setup_frame = tk.Frame(login_frame, bg='white')
            setup_frame.pack(fill='x', pady=(0, 20))
            
            setup_label = tk.Label(setup_frame, 
                                  text="💡 Google login not configured", 
                                  font=('Segoe UI', 10),
                                  bg='white',
                                  fg='#6C757D')
            setup_label.pack()
            
            setup_help_label = tk.Label(setup_frame, 
                                       text="Use email/password login above", 
                                       font=('Segoe UI', 9),
                                       bg='white',
                                       fg='#6C757D')
            setup_help_label.pack()
        
        # Google login status
        self.google_status_label = tk.Label(login_frame, 
                                           text="", 
                                           font=('Segoe UI', 10),
                                           bg='white',
                                           fg='#6C757D')
        self.google_status_label.pack()
        
        # Bind Enter key to login
        self.parent_window.bind('<Return>', lambda e: self.login())
        self.email_entry.focus()
    
    def login(self):
        """Handle login functionality"""
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not email or not password:
            messagebox.showerror("Error", "Please enter both email and password")
            return
        
        try:
            # Load users and validate
            users = load_users()
            user = self.get_user_by_email(users, email.lower())
            
            if not user:
                messagebox.showerror("Error", "No account found for that email")
                return
            
            if user.get("password") != password:
                messagebox.showerror("Error", "Incorrect password")
                return
            
            messagebox.showinfo("Success", f"Welcome, {user.get('name')}!")
            self.on_login_success(user)
                
        except Exception as e:
            messagebox.showerror("Error", f"Login failed: {str(e)}")
    
    def google_login(self):
        """Handle Google OAuth login"""
        try:
            # Check if Google OAuth is configured
            if not self.google_auth.is_configured():
                self.google_status_label.config(text="⚠️ Google OAuth not configured", fg='#F0AD4E')
                messagebox.showinfo("Google Login Not Available", 
                                   "Google OAuth is not configured.\n\n"
                                   "You can still use the traditional email/password login above.\n\n"
                                   "To enable Google login, configure your Google OAuth credentials in 'google_oauth_config.json' file.")
                return
            
            # Update status
            self.google_status_label.config(text="🔄 Opening Google authentication...", fg='#4A90E2')
            self.parent_window.update()
            
            # Get authorization URL
            auth_url = self.google_auth.get_authorization_url()
            if not auth_url:
                self.google_status_label.config(text="❌ Failed to get authorization URL", fg='#D9534F')
                return
            
            # Start OAuth callback server
            # Use the same port as the redirect URI
            redirect_uri = self.google_auth.redirect_uri
            import re
            port_match = re.search(r':(\d+)', redirect_uri)
            requested_port = int(port_match.group(1)) if port_match else 8080
            
            self.oauth_server = OAuthCallbackServer(port=requested_port)
            if not self.oauth_server.start_server():
                self.google_status_label.config(text="❌ Failed to start callback server", fg='#D9534F')
                messagebox.showerror("Error", 
                    f"Failed to start OAuth callback server on port {requested_port}.\n\n"
                    f"Please make sure:\n"
                    f"1. Port {requested_port} is available\n"
                    f"2. No other application is using this port\n"
                    f"3. Or update the redirect URI in google_oauth_config.json to use a different port")
                return
            
            actual_port = self.oauth_server.port
            print(f"🌐 OAuth callback server started on port {actual_port}")
            print(f"🔗 Redirect URI configured: {redirect_uri}")
            
            # Warn if port mismatch
            if actual_port != requested_port:
                warning_msg = (
                    f"⚠️ WARNING: Port mismatch detected!\n\n"
                    f"Requested port: {requested_port}\n"
                    f"Actual port: {actual_port}\n\n"
                    f"This will cause authentication to fail because Google will redirect to port {requested_port}, "
                    f"but the server is listening on port {actual_port}.\n\n"
                    f"Please:\n"
                    f"1. Close the application using port {requested_port}, OR\n"
                    f"2. Update google_oauth_config.json to use port {actual_port}, OR\n"
                    f"3. Update Google Cloud Console redirect URI to use port {actual_port}"
                )
                print(warning_msg)
                self.google_status_label.config(text="⚠️ Port mismatch - authentication may fail", fg='#F0AD4E')
                messagebox.showwarning("Port Mismatch Warning", warning_msg)
                # Update redirect URI to match actual port (but this won't help if Google is configured for different port)
                # The best solution is to ensure the requested port is available
            
            # Open browser for authentication
            import webbrowser
            webbrowser.open(auth_url)
            
            # Update status
            self.google_status_label.config(text="🌐 Please complete authentication in your browser...", fg='#4A90E2')
            
            # Wait for callback in a separate thread
            def wait_for_callback():
                try:
                    # Wait for authorization code (with timeout)
                    timeout = 120  # 120 seconds timeout
                    start_time = time.time()
                    auth_code = None
                    
                    print("⏳ Waiting for OAuth callback...")
                    print(f"🔍 Checking for authorization code every second (timeout: {timeout}s)...")
                    
                    while time.time() - start_time < timeout:
                        auth_code = self.oauth_server.get_authorization_code()
                        if auth_code:
                            print(f"🔑 Authorization code received in GUI thread: {auth_code[:20]}...")
                            print(f"✅ Code length: {len(auth_code)} characters")
                            break
                        time.sleep(0.5)  # Check every 0.5 seconds for faster response
                    
                    if not auth_code:
                        print("⏰ Authentication timeout - no callback received")
                        print(f"⚠️ Server authorization_code state: {self.oauth_server.authorization_code}")
                        self.parent_window.after(0, lambda: self.google_status_label.config(
                            text="⏰ Authentication timeout", fg='#D9534F'))
                        self.parent_window.after(0, lambda: messagebox.showwarning(
                            "Timeout", "Authentication timed out. Please try again.\n\nMake sure you completed the authentication in your browser."))
                        if self.oauth_server:
                            self.oauth_server.stop_server()
                        return
                    
                    # Handle the callback
                    self.parent_window.after(0, lambda: self.google_status_label.config(
                        text="🔄 Processing authentication...", fg='#4A90E2'))
                    
                    print("🔄 Processing OAuth callback with authorization code...")
                    if self.google_auth.handle_oauth_callback(auth_code):
                        print("✅ OAuth callback processed successfully")
                        # Get user info and create/login user
                        user = self.google_auth.create_or_get_user()
                        if user:
                            print(f"✅ User created/logged in: {user.get('name')} ({user.get('email')})")
                            # Clear the authorization code after successful login
                            self.oauth_server.authorization_code = None
                            self.parent_window.after(0, lambda: self.google_status_label.config(
                                text="✅ Authentication successful!", fg='#5CB85C'))
                            # Small delay before showing message and logging in
                            self.parent_window.after(100, lambda: messagebox.showinfo(
                                "Success", f"Welcome, {user.get('name')}!"))
                            self.parent_window.after(200, lambda: self.on_login_success(user))
                        else:
                            print("❌ Failed to create/get user")
                            self.parent_window.after(0, lambda: self.google_status_label.config(
                                text="❌ Failed to create user account", fg='#D9534F'))
                            self.parent_window.after(0, lambda: messagebox.showerror(
                                "Error", "Failed to create user account. Please try again."))
                    else:
                        print("❌ OAuth callback processing failed")
                        import traceback
                        traceback.print_exc()
                        self.parent_window.after(0, lambda: self.google_status_label.config(
                            text="❌ Authentication failed", fg='#D9534F'))
                        self.parent_window.after(0, lambda: messagebox.showerror(
                            "Error", "Authentication failed. Please check the console for details and try again."))
                    
                except Exception as e:
                    print(f"❌ Error in OAuth callback: {str(e)}")
                    import traceback
                    traceback.print_exc()
                    self.parent_window.after(0, lambda: self.google_status_label.config(
                        text=f"❌ Error: {str(e)}", fg='#D9534F'))
                    self.parent_window.after(0, lambda: messagebox.showerror(
                        "Error", f"Authentication error: {str(e)}"))
                finally:
                    # Stop the callback server
                    if self.oauth_server:
                        try:
                            self.oauth_server.stop_server()
                            print("🛑 OAuth callback server stopped")
                        except Exception as e:
                            print(f"⚠️ Error stopping server: {e}")
            
            # Start the callback waiting thread
            callback_thread = threading.Thread(target=wait_for_callback)
            callback_thread.daemon = True
            callback_thread.start()
            
        except Exception as e:
            self.google_status_label.config(text=f"❌ Error: {str(e)}", fg='#D9534F')
            messagebox.showerror("Google Login Error", f"Failed to start Google authentication:\n\n{str(e)}")
    
    def show_register_dialog(self):
        """Show registration dialog"""
        dialog = tk.Toplevel(self.parent_window)
        dialog.title("Create New Account")
        dialog.geometry("450x600")
        dialog.configure(bg='#F8F9FA')
        dialog.transient(self.parent_window)
        dialog.grab_set()
        
        # Center the dialog
        dialog.geometry("+%d+%d" % (self.parent_window.winfo_rootx() + 275, self.parent_window.winfo_rooty() + 50))
        
        # Main container
        main_container = tk.Frame(dialog, bg='#F8F9FA')
        main_container.pack(expand=True, fill='both', padx=30, pady=30)
        
        # Title
        title_label = tk.Label(main_container, 
                              text="Create Account", 
                              font=('Segoe UI', 20, 'bold'),
                              bg='#F8F9FA',
                              fg='#2C3E50')
        title_label.pack(pady=(0, 20))
        
        # Form card
        form_card = tk.Frame(main_container, bg='white', relief='flat', bd=0)
        form_card.pack(expand=True, fill='both')
        form_card.configure(highlightbackground='#E9ECEF', highlightthickness=1)
        
        # Form fields
        fields_frame = tk.Frame(form_card, bg='white')
        fields_frame.pack(expand=True, fill='both', padx=30, pady=30)
        
        # Name field
        tk.Label(fields_frame, text="Full Name", font=('Segoe UI', 11, 'bold'), bg='white', fg='#495057').pack(anchor='w', pady=(0, 5))
        name_entry = tk.Entry(fields_frame, font=('Segoe UI', 11), width=35, relief='solid', bd=1)
        name_entry.pack(pady=(0, 15))
        
        # Email field
        tk.Label(fields_frame, text="Email Address", font=('Segoe UI', 11, 'bold'), bg='white', fg='#495057').pack(anchor='w', pady=(0, 5))
        email_entry = tk.Entry(fields_frame, font=('Segoe UI', 11), width=35, relief='solid', bd=1)
        email_entry.pack(pady=(0, 15))
        
        # Role field
        tk.Label(fields_frame, text="Account Type", font=('Segoe UI', 11, 'bold'), bg='white', fg='#495057').pack(anchor='w', pady=(0, 5))
        role_var = tk.StringVar(value="STUDENT")
        role_frame = tk.Frame(fields_frame, bg='white')
        role_frame.pack(anchor='w', pady=(0, 15))
        tk.Radiobutton(role_frame, text="Student", variable=role_var, value="STUDENT", bg='white', font=('Segoe UI', 10), fg='#495057').pack(side='left')
        tk.Radiobutton(role_frame, text="Administrator", variable=role_var, value="ADMIN", bg='white', font=('Segoe UI', 10), fg='#495057').pack(side='left', padx=(20, 0))
        
        # Password field
        tk.Label(fields_frame, text="Password", font=('Segoe UI', 11, 'bold'), bg='white', fg='#495057').pack(anchor='w', pady=(0, 5))
        password_entry = tk.Entry(fields_frame, font=('Segoe UI', 11), width=35, show='*', relief='solid', bd=1)
        password_entry.pack(pady=(0, 15))
        
        # Confirm password field
        tk.Label(fields_frame, text="Confirm Password", font=('Segoe UI', 11, 'bold'), bg='white', fg='#495057').pack(anchor='w', pady=(0, 5))
        confirm_entry = tk.Entry(fields_frame, font=('Segoe UI', 11), width=35, show='*', relief='solid', bd=1)
        confirm_entry.pack(pady=(0, 30))
        
        def register():
            name = name_entry.get().strip()
            email = email_entry.get().strip().lower()
            password = password_entry.get().strip()
            confirm = confirm_entry.get().strip()
            role = role_var.get()
            
            # Validation
            if not all([name, email, password, confirm]):
                messagebox.showerror("Missing Information", "Please fill in all fields")
                return
            
            if len(name) < 2:
                messagebox.showerror("Invalid Name", "Name must be at least 2 characters long")
                return
            
            if len(password) < 4:
                messagebox.showerror("Weak Password", "Password must be at least 4 characters long")
                return
            
            if password != confirm:
                messagebox.showerror("Password Mismatch", "Passwords do not match. Please try again.")
                return
            
            # Email validation
            if '@' not in email or '.' not in email.split('@')[1]:
                messagebox.showerror("Invalid Email", "Please enter a valid email address (e.g., user@example.com)")
                return
            
            try:
                users = load_users()
                if self.get_user_by_email(users, email):
                    messagebox.showerror("Account Exists", f"An account with email '{email}' already exists.\n\nPlease try logging in instead.")
                    return
                
                user = {
                    "id": generate_id("usr"),
                    "name": name,
                    "email": email,
                    "password": password,
                    "role": role,
                }
                users.append(user)
                save_users(users)
                
                # Success message with more details
                role_text = "Student" if role == "STUDENT" else "Administrator"
                messagebox.showinfo("Account Created Successfully!", 
                                  f"Welcome to the Library Management System!\n\n"
                                  f"Name: {name}\n"
                                  f"Email: {email}\n"
                                  f"Role: {role_text}\n\n"
                                  f"You can now sign in with your credentials.")
                dialog.destroy()
                
                # Clear login fields
                self.email_entry.delete(0, tk.END)
                self.password_entry.delete(0, tk.END)
                
            except Exception as e:
                messagebox.showerror("Registration Failed", f"An error occurred while creating your account:\n\n{str(e)}\n\nPlease try again.")
        
        # Buttons with better styling and visibility
        buttons_frame = tk.Frame(fields_frame, bg='white')
        buttons_frame.pack(fill='x', pady=(20, 0))
        
        # Create Account button (primary action) - more prominent
        create_btn = ttk.Button(buttons_frame, text="✓ Create Account", style='Success.TButton', command=register)
        create_btn.pack(side='left', padx=(0, 15))
        
        # Cancel button
        cancel_btn = ttk.Button(buttons_frame, text="Cancel", style='Secondary.TButton', command=dialog.destroy)
        cancel_btn.pack(side='left')
        
        # Add instruction text
        instruction_text = tk.Label(fields_frame, 
                                  text="💡 Fill in all fields above and click 'Create Account' to register", 
                                  font=('Segoe UI', 9), 
                                  bg='white', 
                                  fg='#6C757D',
                                  wraplength=400)
        instruction_text.pack(pady=(10, 0))
        
        # Bind Enter key to create account
        dialog.bind('<Return>', lambda e: register())
        
        # Focus on first field
        name_entry.focus()
    
    def get_user_by_email(self, users, email):
        """Helper method to find user by email"""
        email_l = email.strip().lower()
        for user in users:
            if user.get("email", "").lower() == email_l:
                return user
        return None
