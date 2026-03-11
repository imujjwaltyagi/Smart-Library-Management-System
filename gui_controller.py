import tkinter as tk
from tkinter import ttk
from typing import Dict, Any, Optional
from storage import ensure_storage
from login_gui import LoginGUI
from admin_gui import AdminGUI
from student_gui import StudentGUI
from login_module import UserType


class LibraryGUIController:
    """
    Main GUI Controller for the Smart Library Management System
    
    This class manages the overall GUI application flow and navigation between
    different modules (Login, Admin Dashboard, Student Dashboard).
    """
    
    def __init__(self):
        """Initialize the GUI controller and main window"""
        self.root = tk.Tk()
        self.root.title("Smart Library Management System")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f0f0')
        
        # Current user state
        self.current_user: Optional[Dict[str, Any]] = None
        
        # Ensure storage exists
        ensure_storage()
        
        # Setup styling
        self.setup_styles()
        
        # Start with login screen
        self.show_login_screen()
    
    def setup_styles(self):
        """Configure modern styling for the application"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure button styles with better colors and spacing
        style.configure('Primary.TButton', 
                       background='#4A90E2', 
                       foreground='white',
                       font=('Segoe UI', 11, 'bold'),
                       padding=(15, 8),
                       borderwidth=0,
                       focuscolor='none')
        
        style.configure('Success.TButton', 
                       background='#5CB85C', 
                       foreground='white',
                       font=('Segoe UI', 11, 'bold'),
                       padding=(15, 8),
                       borderwidth=0,
                       focuscolor='none')
        
        style.configure('Warning.TButton', 
                       background='#F0AD4E', 
                       foreground='white',
                       font=('Segoe UI', 11, 'bold'),
                       padding=(15, 8),
                       borderwidth=0,
                       focuscolor='none')
        
        style.configure('Danger.TButton', 
                       background='#D9534F', 
                       foreground='white',
                       font=('Segoe UI', 11, 'bold'),
                       padding=(15, 8),
                       borderwidth=0,
                       focuscolor='none')
        
        style.configure('Secondary.TButton', 
                       background='#6C757D', 
                       foreground='white',
                       font=('Segoe UI', 11, 'bold'),
                       padding=(15, 8),
                       borderwidth=0,
                       focuscolor='none')
        
        # Configure frame styles
        style.configure('Card.TFrame', 
                       background='white',
                       relief='flat',
                       borderwidth=0)
        
        # Configure treeview styles
        style.configure('Treeview', 
                       font=('Segoe UI', 10),
                       rowheight=25,
                       fieldbackground='white')
        
        style.configure('Treeview.Heading', 
                       font=('Segoe UI', 10, 'bold'),
                       background='#F8F9FA',
                       foreground='#495057')
        
        # Configure entry styles
        style.configure('Custom.TEntry',
                       font=('Segoe UI', 11),
                       padding=(10, 8),
                       borderwidth=1,
                       relief='solid')
    
    def show_login_screen(self):
        """Show the login screen"""
        # Clear current user
        self.current_user = None
        
        # Create login GUI
        self.login_gui = LoginGUI(self.root, self.on_login_success)
    
    def on_login_success(self, user: Dict[str, Any]):
        """Handle successful login"""
        self.current_user = user
        
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Show appropriate dashboard based on user role
        if user.get('role') == UserType.ADMIN:
            self.admin_gui = AdminGUI(self.root, user, self.logout)
        else:
            self.student_gui = StudentGUI(self.root, user, self.logout)
    
    def logout(self):
        """Handle logout"""
        self.current_user = None
        
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Show login screen again
        self.show_login_screen()
    
    def run(self):
        """Start the GUI application"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            print("\nApplication interrupted by user")
        except Exception as e:
            print(f"Application error: {e}")
        finally:
            self.root.destroy()


def main():
    """Main entry point for the GUI application"""
    print("Starting Smart Library Management System GUI...")
    print("=" * 50)
    
    try:
        app = LibraryGUIController()
        app.run()
    except Exception as e:
        print(f"Error starting GUI: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
