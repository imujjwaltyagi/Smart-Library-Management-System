import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import Dict, Any, Optional, Callable
from storage import (
    load_books, save_books, load_transactions, load_notifications, 
    save_notifications, load_waiting_list, load_users, get_book_by_id,
    get_user_by_email, get_user_by_id, generate_id, now_iso,
    parse_iso_date, load_fines
)
from renewal_module import (
    get_pending_renewal_requests, approve_renewal_request, reject_renewal_request
)
from fines_module import (
    check_and_create_fines_for_overdue_books, mark_fine_as_waived, get_user_fines
)
from admin_module import add_book, list_books, search_books, add_book_copies, send_notification, view_waiting_lists, analytics

# Optional visualization imports
try:
    from visualizations import (
        plot_top_issued_books, plot_top_wanted_books, plot_transaction_types,
        plot_books_by_genre, plot_transaction_timeline, plot_book_availability
    )
    from PIL import Image, ImageTk
    VISUALIZATIONS_AVAILABLE = True
except ImportError:
    VISUALIZATIONS_AVAILABLE = False
    print("Note: Visualization libraries not available. Graphs will not be displayed.")
    print("Install them with: pip install matplotlib seaborn numpy Pillow")

import os


class AdminGUI:
    def __init__(self, parent_window: tk.Tk, current_user: Dict[str, Any], on_logout: Callable[[], None]):
        self.parent_window = parent_window
        self.current_user = current_user
        self.on_logout = on_logout
        self.setup_admin_dashboard()
    
    def setup_admin_dashboard(self):
        """Show admin dashboard"""
        # Clear any existing widgets
        for widget in self.parent_window.winfo_children():
            widget.destroy()
        
        # Header with modern styling
        header_frame = tk.Frame(self.parent_window, bg='#4A90E2', height=70)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Header content
        header_content = tk.Frame(header_frame, bg='#4A90E2')
        header_content.pack(expand=True, fill='both', padx=30, pady=15)
        
        # Welcome text
        welcome_label = tk.Label(header_content, 
                                text=f"Admin Dashboard", 
                                font=('Segoe UI', 18, 'bold'),
                                bg='#4A90E2',
                                fg='white')
        welcome_label.pack(side='left')
        
        # User info
        user_label = tk.Label(header_content, 
                             text=f"Welcome, {self.current_user.get('name')}", 
                             font=('Segoe UI', 12),
                             bg='#4A90E2',
                             fg='#E8F4FD')
        user_label.pack(side='left', padx=(20, 0))
        
        # Logout button
        logout_btn = ttk.Button(header_content, 
                               text="Sign Out", 
                               style='Danger.TButton',
                               command=self.on_logout)
        logout_btn.pack(side='right')
        
        # Main content with better background
        main_frame = tk.Frame(self.parent_window, bg='#F8F9FA')
        main_frame.pack(expand=True, fill='both', padx=30, pady=30)
        
        # Dashboard title
        dashboard_title = tk.Label(main_frame, 
                                  text="Library Management Tools", 
                                  font=('Segoe UI', 16, 'bold'),
                                  bg='#F8F9FA',
                                  fg='#2C3E50')
        dashboard_title.pack(pady=(0, 25))
        
        # Admin menu buttons with better grid
        buttons_frame = tk.Frame(main_frame, bg='#F8F9FA')
        buttons_frame.pack(fill='x', pady=(0, 20))
        
        menu_buttons = [
            ("Add Book", self.admin_add_book, 'Primary.TButton'),
            ("List Books", self.admin_list_books, 'Primary.TButton'),
            ("Search Books", self.admin_search_books, 'Primary.TButton'),
            ("Add Book Copies", self.admin_add_copies, 'Success.TButton'),
            ("Renewal Requests", self.admin_manage_renewals, 'Primary.TButton'),
            ("View Fines", self.admin_view_fines, 'Danger.TButton'),
            ("Send Notification", self.admin_send_notification, 'Warning.TButton'),
            ("View Waiting Lists", self.admin_view_waiting_lists, 'Warning.TButton'),
            ("Analytics", self.admin_analytics, 'Success.TButton'),
        ]
        
        for i, (text, command, style) in enumerate(menu_buttons):
            row = i // 3
            col = i % 3
            btn = ttk.Button(buttons_frame, 
                           text=text, 
                           style=style,
                           command=command)
            btn.grid(row=row, column=col, padx=10, pady=10, sticky='ew')
        
        # Configure grid weights for better spacing
        for i in range(3):
            buttons_frame.columnconfigure(i, weight=1)
    
    def admin_add_book(self):
        """Admin: Add new book"""
        dialog = tk.Toplevel(self.parent_window)
        dialog.title("Add New Book")
        dialog.geometry("400x350")
        dialog.configure(bg='white')
        dialog.transient(self.parent_window)
        dialog.grab_set()
        
        # Center the dialog
        dialog.geometry("+%d+%d" % (self.parent_window.winfo_rootx() + 300, self.parent_window.winfo_rooty() + 175))
        
        # Form fields
        fields_frame = tk.Frame(dialog, bg='white')
        fields_frame.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Book ID field
        tk.Label(fields_frame, text="Book ID:", font=('Arial', 10), bg='white').pack(anchor='w')
        book_id_entry = tk.Entry(fields_frame, font=('Arial', 10), width=30)
        book_id_entry.pack(pady=(0, 10))
        
        # Title field
        tk.Label(fields_frame, text="Title:", font=('Arial', 10), bg='white').pack(anchor='w')
        title_entry = tk.Entry(fields_frame, font=('Arial', 10), width=30)
        title_entry.pack(pady=(0, 10))
        
        # Author field
        tk.Label(fields_frame, text="Author:", font=('Arial', 10), bg='white').pack(anchor='w')
        author_entry = tk.Entry(fields_frame, font=('Arial', 10), width=30)
        author_entry.pack(pady=(0, 10))
        
        # Genre field
        tk.Label(fields_frame, text="Genre:", font=('Arial', 10), bg='white').pack(anchor='w')
        genre_entry = tk.Entry(fields_frame, font=('Arial', 10), width=30)
        genre_entry.pack(pady=(0, 10))
        
        # Total copies field
        tk.Label(fields_frame, text="Total Copies:", font=('Arial', 10), bg='white').pack(anchor='w')
        copies_entry = tk.Entry(fields_frame, font=('Arial', 10), width=30)
        copies_entry.pack(pady=(0, 20))
        
        def add_book_func():
            book_id = book_id_entry.get().strip()
            title = title_entry.get().strip()
            author = author_entry.get().strip()
            genre = genre_entry.get().strip()
            
            try:
                total_copies = int(copies_entry.get().strip() or "0")
            except ValueError:
                messagebox.showerror("Error", "Total copies must be a number")
                return
            
            if not all([book_id, title, author, genre]):
                messagebox.showerror("Error", "All fields are required")
                return
            
            if total_copies < 0:
                messagebox.showerror("Error", "Total copies cannot be negative")
                return
            
            try:
                books = load_books()
                if get_book_by_id(books, book_id):
                    messagebox.showerror("Error", "Book ID already exists")
                    return
                
                book = {
                    "id": book_id,
                    "title": title,
                    "author": author,
                    "genre": genre,
                    "total_copies": total_copies,
                    "available_copies": total_copies,
                    "issued_count": 0,
                }
                books.append(book)
                save_books(books)
                messagebox.showinfo("Success", f"Book added successfully with ID: {book_id}")
                dialog.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add book: {str(e)}")
        
        # Buttons
        buttons_frame = tk.Frame(fields_frame, bg='white')
        buttons_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Button(buttons_frame, text="Add Book", style='Success.TButton', command=add_book_func).pack(side='left', padx=(0, 10))
        ttk.Button(buttons_frame, text="Cancel", command=dialog.destroy).pack(side='left')
    
    def admin_list_books(self):
        """Admin: List all books"""
        self.show_books_window("All Books", load_books())
    
    def admin_search_books(self):
        """Admin: Search books"""
        query = simpledialog.askstring("Search Books", "Search by title/author/genre:")
        if query:
            books = load_books()
            filtered_books = []
            query_lower = query.strip().lower()
            
            for book in books:
                if (query_lower in book.get("title", "").lower() or
                    query_lower in book.get("author", "").lower() or
                    query_lower in book.get("genre", "").lower()):
                    filtered_books.append(book)
            
            self.show_books_window(f"Search Results for: {query}", filtered_books)
    
    def admin_add_copies(self):
        """Admin: Add copies to existing book"""
        books = load_books()
        if not books:
            messagebox.showinfo("No Books Available", 
                              "No books found in the library.\n\nPlease add some books first using the 'Add Book' option.")
            return
        
        # Show book selection dialog
        self.show_book_selection_dialog(books, "Add Copies to Book", self.add_copies_to_book)
    
    def add_copies_to_book(self, book):
        """Add copies to selected book"""
        # Create a better dialog for adding copies
        dialog = tk.Toplevel(self.parent_window)
        dialog.title("Add Copies")
        dialog.geometry("500x300")
        dialog.configure(bg='#F8F9FA')
        dialog.transient(self.parent_window)
        dialog.grab_set()
        
        # Center the dialog
        dialog.geometry("+%d+%d" % (self.parent_window.winfo_rootx() + 250, self.parent_window.winfo_rooty() + 200))
        
        # Main container
        main_container = tk.Frame(dialog, bg='#F8F9FA')
        main_container.pack(expand=True, fill='both', padx=30, pady=30)
        
        # Title
        title_label = tk.Label(main_container, 
                              text="Add Copies", 
                              font=('Segoe UI', 16, 'bold'),
                              bg='#F8F9FA',
                              fg='#2C3E50')
        title_label.pack(pady=(0, 20))
        
        # Book info
        book_info = tk.Label(main_container, 
                            text=f"Book: {book['title']} by {book['author']}\nCurrent copies: {book['total_copies']} total, {book['available_copies']} available", 
                            font=('Segoe UI', 11),
                            bg='#F8F9FA',
                            fg='#495057',
                            justify='left')
        book_info.pack(pady=(0, 20))
        
        # Copies input
        copies_frame = tk.Frame(main_container, bg='#F8F9FA')
        copies_frame.pack(fill='x', pady=(0, 20))
        
        tk.Label(copies_frame, text="Number of copies to add:", font=('Segoe UI', 11, 'bold'), bg='#F8F9FA', fg='#495057').pack(anchor='w')
        copies_entry = tk.Entry(copies_frame, font=('Segoe UI', 11), width=10, relief='solid', bd=1)
        copies_entry.pack(anchor='w', pady=(5, 0))
        copies_entry.focus()
        
        def add_copies():
            try:
                copies = int(copies_entry.get().strip())
                if copies <= 0:
                    messagebox.showerror("Invalid Input", "Please enter a positive number")
                    return
                
                if copies > 100:
                    messagebox.showerror("Invalid Input", "Cannot add more than 100 copies at once")
                    return
                
                # Update book copies
                books = load_books()
                for b in books:
                    if b['id'] == book['id']:
                        b['total_copies'] = int(b.get('total_copies', 0)) + copies
                        b['available_copies'] = int(b.get('available_copies', 0)) + copies
                        break
                
                save_books(books)
                messagebox.showinfo("Success", f"Successfully added {copies} copies!\n\nNew total: {book['total_copies'] + copies} copies")
                dialog.destroy()
                
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid number")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add copies: {str(e)}")
        
        # Buttons
        buttons_frame = tk.Frame(main_container, bg='#F8F9FA')
        buttons_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Button(buttons_frame, text="Add Copies", style='Success.TButton', command=add_copies).pack(side='left', padx=(0, 15))
        ttk.Button(buttons_frame, text="Cancel", style='Secondary.TButton', command=dialog.destroy).pack(side='left')
        
        # Bind Enter key
        dialog.bind('<Return>', lambda e: add_copies())
    
    def admin_send_notification(self):
        """Admin: Send notification"""
        dialog = tk.Toplevel(self.parent_window)
        dialog.title("Send Notification")
        dialog.geometry("600x500")
        dialog.configure(bg='#F8F9FA')
        dialog.transient(self.parent_window)
        dialog.grab_set()
        
        # Center the dialog
        dialog.geometry("+%d+%d" % (self.parent_window.winfo_rootx() + 200, self.parent_window.winfo_rooty() + 100))
        
        # Main container
        main_container = tk.Frame(dialog, bg='#F8F9FA')
        main_container.pack(expand=True, fill='both', padx=30, pady=30)
        
        # Title
        title_label = tk.Label(main_container, 
                              text="Send Notification", 
                              font=('Segoe UI', 18, 'bold'),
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
        
        # Scope selection
        tk.Label(fields_frame, text="Notification Scope", font=('Segoe UI', 12, 'bold'), bg='white', fg='#495057').pack(anchor='w', pady=(0, 10))
        scope_var = tk.StringVar(value="global")
        scope_frame = tk.Frame(fields_frame, bg='white')
        scope_frame.pack(anchor='w', pady=(0, 15))
        tk.Radiobutton(scope_frame, text="Global (All Users)", variable=scope_var, value="global", bg='white', font=('Segoe UI', 10), fg='#495057').pack(anchor='w')
        tk.Radiobutton(scope_frame, text="Specific Student", variable=scope_var, value="specific", bg='white', font=('Segoe UI', 10), fg='#495057').pack(anchor='w')
        
        # Help text
        help_text = tk.Label(fields_frame, 
                           text="💡 Tip: For specific notifications, enter the student's email address or user ID", 
                           font=('Segoe UI', 9), 
                           bg='white', 
                           fg='#6C757D',
                           wraplength=400)
        help_text.pack(anchor='w', pady=(0, 15))
        
        # Target student field
        tk.Label(fields_frame, text="Target Student (Email/ID)", font=('Segoe UI', 12, 'bold'), bg='white', fg='#495057').pack(anchor='w', pady=(0, 5))
        target_entry = tk.Entry(fields_frame, font=('Segoe UI', 11), width=40, relief='solid', bd=1)
        target_entry.pack(pady=(0, 20))
        
        # Message field
        tk.Label(fields_frame, text="Message", font=('Segoe UI', 12, 'bold'), bg='white', fg='#495057').pack(anchor='w', pady=(0, 5))
        
        # Create a frame for the text widget with scrollbar
        text_frame = tk.Frame(fields_frame, bg='white')
        text_frame.pack(fill='x', pady=(0, 20))
        
        # Text widget for message input
        message_text = tk.Text(text_frame, 
                             font=('Segoe UI', 11), 
                             width=40, 
                             height=6, 
                             relief='solid', 
                             bd=1,
                             wrap=tk.WORD,
                             bg='white',
                             fg='#495057',
                             insertbackground='#495057')
        message_text.pack(side='left', fill='both', expand=True)
        
        # Scrollbar for text widget
        scrollbar = tk.Scrollbar(text_frame, orient='vertical', command=message_text.yview)
        scrollbar.pack(side='right', fill='y')
        message_text.configure(yscrollcommand=scrollbar.set)
        
        # Focus on message text
        message_text.focus()
        
        # Add placeholder text
        message_text.insert('1.0', 'Enter your notification message here...')
        message_text.configure(fg='#6C757D')
        
        def on_text_focus_in(event):
            if message_text.get('1.0', tk.END).strip() == 'Enter your notification message here...':
                message_text.delete('1.0', tk.END)
                message_text.configure(fg='#495057')
        
        def on_text_focus_out(event):
            if not message_text.get('1.0', tk.END).strip():
                message_text.insert('1.0', 'Enter your notification message here...')
                message_text.configure(fg='#6C757D')
        
        message_text.bind('<FocusIn>', on_text_focus_in)
        message_text.bind('<FocusOut>', on_text_focus_out)
        
        def send_notification():
            scope = scope_var.get()
            message = message_text.get("1.0", tk.END).strip()
            target = target_entry.get().strip()
            
            # Check if message is placeholder text
            if message == 'Enter your notification message here...' or not message:
                messagebox.showerror("Message Required", "Please enter a notification message")
                message_text.focus()
                return
            
            if scope == "specific" and not target:
                messagebox.showerror("Target Required", "Please enter the target student's email or ID for specific notifications")
                target_entry.focus()
                return
            
            try:
                notifications = load_notifications()
                target_user_id = None
                
                if scope == "specific":
                    users = load_users()
                    target_user = get_user_by_email(users, target.lower()) or get_user_by_id(users, target)
                    if not target_user:
                        messagebox.showerror("Student Not Found", f"No student found with email/ID: {target}")
                        target_entry.focus()
                        return
                    target_user_id = target_user.get("id")
                
                notification = {
                    "id": generate_id("ntf"),
                    "message": message,
                    "target_user_id": target_user_id,
                    "created_by": self.current_user.get("id"),
                }
                
                notifications.append(notification)
                save_notifications(notifications)
                
                # Success message with details
                scope_text = "Global (All Users)" if scope == "global" else f"Specific (To: {target})"
                messagebox.showinfo("Notification Sent!", 
                                  f"✅ Notification sent successfully!\n\n"
                                  f"Scope: {scope_text}\n"
                                  f"Message: {message[:100]}{'...' if len(message) > 100 else ''}")
                dialog.destroy()
                
            except Exception as e:
                messagebox.showerror("Send Failed", f"Failed to send notification:\n\n{str(e)}")
        
        # Buttons with better styling
        buttons_frame = tk.Frame(fields_frame, bg='white')
        buttons_frame.pack(fill='x', pady=(10, 0))
        
        ttk.Button(buttons_frame, text="📤 Send Notification", style='Success.TButton', command=send_notification).pack(side='left', padx=(0, 15))
        ttk.Button(buttons_frame, text="Cancel", style='Secondary.TButton', command=dialog.destroy).pack(side='left')
        
        # Bind Enter key to send notification
        dialog.bind('<Return>', lambda e: send_notification())
    
    def admin_view_waiting_lists(self):
        """Admin: View waiting lists"""
        waiting_list = load_waiting_list()
        if not waiting_list:
            messagebox.showinfo("Info", "No waiting lists found")
            return
        
        self.show_waiting_lists_window(waiting_list)
    
    def admin_manage_renewals(self):
        """Admin: Manage renewal requests"""
        # Check and create fines first
        check_and_create_fines_for_overdue_books()
        
        pending_requests = get_pending_renewal_requests()
        
        if not pending_requests:
            messagebox.showinfo("Info", "No pending renewal requests")
            return
        
        # Create renewal management window
        renewals_window = tk.Toplevel(self.parent_window)
        renewals_window.title("Renewal Requests Management")
        renewals_window.geometry("900x600")
        renewals_window.configure(bg='white')
        
        # Title
        title_frame = tk.Frame(renewals_window, bg='#4A90E2', height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        tk.Label(title_frame, text="Renewal Requests Management", 
                font=('Segoe UI', 18, 'bold'), bg='#4A90E2', fg='white').pack(pady=15)
        
        # Treeview
        tree_frame = tk.Frame(renewals_window, bg='white')
        tree_frame.pack(expand=True, fill='both', padx=20, pady=20)
        
        columns = ("Student", "Book", "Current Due Date", "New Due Date", "Requested At")
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        books = load_books()
        users = load_users()
        
        for req in pending_requests:
            user = get_user_by_id(users, req.get("user_id"))
            book = get_book_by_id(books, req.get("book_id"))
            
            user_name = user.get("name", "Unknown") if user else "Unknown"
            book_title = book.get("title", "Unknown") if book else "Unknown"
            
            # Get current due date from transaction
            transactions = load_transactions()
            current_due_date = ""
            for txn in transactions:
                if (txn.get("type") == "ISSUE" and 
                    txn.get("user_id") == req.get("user_id") and 
                    txn.get("book_id") == req.get("book_id")):
                    due_date_obj = parse_iso_date(txn.get("due_date", ""))
                    current_due_date = due_date_obj.strftime("%Y-%m-%d") if due_date_obj else txn.get("due_date", "")[:10]
                    break
            
            new_due_date_obj = parse_iso_date(req.get("new_due_date", ""))
            new_due_date_str = new_due_date_obj.strftime("%Y-%m-%d") if new_due_date_obj else req.get("new_due_date", "")[:10]
            requested_at = req.get("requested_at", "")[:10] if req.get("requested_at") else ""
            
            tree.insert('', 'end', values=(
                user_name,
                book_title[:40],
                current_due_date,
                new_due_date_str,
                requested_at
            ), tags=(req.get("id"),))
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Buttons
        buttons_frame = tk.Frame(renewals_window, bg='white')
        buttons_frame.pack(fill='x', padx=20, pady=(0, 20))
        
        def approve_selected():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Selection Required", "Please select a renewal request")
                return
            
            item = tree.item(selection[0])
            request_id = item['tags'][0] if item['tags'] else None
            
            if not request_id:
                messagebox.showerror("Error", "Could not find request ID")
                return
            
            if approve_renewal_request(request_id, self.current_user.get("id")):
                messagebox.showinfo("Success", "Renewal request approved successfully")
                renewals_window.destroy()
                self.admin_manage_renewals()  # Refresh
            else:
                messagebox.showerror("Error", "Failed to approve renewal request")
        
        def reject_selected():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Selection Required", "Please select a renewal request")
                return
            
            item = tree.item(selection[0])
            request_id = item['tags'][0] if item['tags'] else None
            
            if not request_id:
                messagebox.showerror("Error", "Could not find request ID")
                return
            
            if reject_renewal_request(request_id, self.current_user.get("id")):
                messagebox.showinfo("Success", "Renewal request rejected")
                renewals_window.destroy()
                self.admin_manage_renewals()  # Refresh
            else:
                messagebox.showerror("Error", "Failed to reject renewal request")
        
        ttk.Button(buttons_frame, text="Approve Selected", style='Success.TButton', command=approve_selected).pack(side='left', padx=(0, 10))
        ttk.Button(buttons_frame, text="Reject Selected", style='Danger.TButton', command=reject_selected).pack(side='left', padx=(0, 10))
        ttk.Button(buttons_frame, text="Close", command=renewals_window.destroy).pack(side='left')
    
    def admin_view_fines(self):
        """Admin: View all fines"""
        # Check and create fines for overdue books
        check_and_create_fines_for_overdue_books()
        
        fines = load_fines()
        
        if not fines:
            messagebox.showinfo("Info", "No fines found")
            return
        
        # Create fines window
        fines_window = tk.Toplevel(self.parent_window)
        fines_window.title("Fines Management")
        fines_window.geometry("1000x600")
        fines_window.configure(bg='white')
        
        # Title
        title_frame = tk.Frame(fines_window, bg='#D9534F', height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        tk.Label(title_frame, text="Fines Management", 
                font=('Segoe UI', 18, 'bold'), bg='#D9534F', fg='white').pack(pady=15)
        
        # Summary
        pending_fines = [f for f in fines if f.get("status") == "pending"]
        total_pending = sum(f.get("amount", 0) for f in pending_fines)
        
        summary_frame = tk.Frame(fines_window, bg='#F8F9FA', relief='raised', bd=2)
        summary_frame.pack(fill='x', padx=20, pady=20)
        tk.Label(summary_frame, 
                text=f"Total Pending Fines: ₹{total_pending:.2f} ({len(pending_fines)} fines)",
                font=('Segoe UI', 12, 'bold'), bg='#F8F9FA', fg='#D9534F').pack(padx=20, pady=15)
        
        # Treeview
        tree_frame = tk.Frame(fines_window, bg='white')
        tree_frame.pack(expand=True, fill='both', padx=20, pady=(0, 20))
        
        columns = ("Student", "Book", "Amount", "Reason", "Status", "Created")
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        
        books = load_books()
        users = load_users()
        
        for fine in fines:
            user = get_user_by_id(users, fine.get("user_id"))
            book = get_book_by_id(books, fine.get("book_id"))
            
            user_name = user.get("name", "Unknown") if user else "Unknown"
            book_title = book.get("title", "Unknown") if book else "Unknown"
            created_at = fine.get("created_at", "")[:10] if fine.get("created_at") else ""
            
            tree.insert('', 'end', values=(
                user_name,
                book_title[:40],
                f"₹{fine.get('amount', 0):.2f}",
                fine.get("reason", "")[:50],
                fine.get("status", "pending").upper(),
                created_at
            ), tags=(fine.get("id"),))
        
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Buttons
        buttons_frame = tk.Frame(fines_window, bg='white')
        buttons_frame.pack(fill='x', padx=20, pady=(0, 20))
        
        def waive_selected():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Selection Required", "Please select a fine")
                return
            
            item = tree.item(selection[0])
            fine_id = item['tags'][0] if item['tags'] else None
            
            if not fine_id:
                messagebox.showerror("Error", "Could not find fine ID")
                return
            
            if mark_fine_as_waived(fine_id):
                messagebox.showinfo("Success", "Fine waived successfully")
                fines_window.destroy()
                self.admin_view_fines()  # Refresh
            else:
                messagebox.showerror("Error", "Failed to waive fine")
        
        ttk.Button(buttons_frame, text="Waive Selected Fine", style='Warning.TButton', command=waive_selected).pack(side='left', padx=(0, 10))
        ttk.Button(buttons_frame, text="Close", command=fines_window.destroy).pack(side='left')
    
    def admin_analytics(self):
        """Admin: Show analytics with graphs"""
        books = load_books()
        transactions = load_transactions()
        waiting_list = load_waiting_list()
        
        total_books = len(books)
        total_issues = sum(1 for t in transactions if t.get("type") == "ISSUE")
        total_returns = sum(1 for t in transactions if t.get("type") == "RETURN")
        total_waiting = len(waiting_list)
        
        most_issued = sorted(books, key=lambda b: b.get("issued_count", 0), reverse=True)[:5]
        
        books_waiting_counts = {}
        for entry in waiting_list:
            book_id = entry.get("book_id")
            books_waiting_counts[book_id] = books_waiting_counts.get(book_id, 0) + 1
        
        most_wanted = sorted(books_waiting_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Generate graphs if visualizations are available
        if VISUALIZATIONS_AVAILABLE:
            try:
                plot_top_issued_books(books, top_n=5)
                plot_top_wanted_books(books, waiting_list, top_n=5)
                plot_transaction_types(transactions)
                plot_books_by_genre(books)
                plot_transaction_timeline(transactions)
                plot_book_availability(books)
            except Exception as e:
                messagebox.showwarning("Graph Generation", f"Some graphs could not be generated: {str(e)}")
        
        # Create analytics window with tabs
        analytics_window = tk.Toplevel(self.parent_window)
        analytics_window.title("Library Analytics")
        analytics_window.geometry("1000x700")
        analytics_window.configure(bg='white')
        
        # Title
        title_frame = tk.Frame(analytics_window, bg='#4A90E2', height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        tk.Label(title_frame, text="Library Analytics Dashboard", 
                font=('Segoe UI', 18, 'bold'), bg='#4A90E2', fg='white').pack(pady=15)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(analytics_window)
        notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Statistics Tab
        stats_frame = tk.Frame(notebook, bg='white')
        notebook.add(stats_frame, text='Statistics')
        
        stats_text_frame = tk.Frame(stats_frame, bg='white')
        stats_text_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        stats_text = f"""
Library Statistics:
• Total Books: {total_books}
• Total Issues: {total_issues}
• Total Returns: {total_returns}
• Total Waiting List Entries: {total_waiting}

Top 5 Most Issued Books:
"""
        
        for i, book in enumerate(most_issued, 1):
            stats_text += f"{i}. {book['title']} by {book['author']} (issued {book['issued_count']} times)\n"
        
        if most_wanted:
            stats_text += "\nTop 5 Most Wanted Books (by waiting list):\n"
            for i, (book_id, count) in enumerate(most_wanted, 1):
                book = get_book_by_id(books, book_id)
                if book:
                    stats_text += f"{i}. {book['title']} by {book['author']} ({count} waiting)\n"
        
        text_widget = tk.Text(stats_text_frame, font=('Arial', 11), wrap=tk.WORD, bg='white', relief='flat')
        text_widget.pack(expand=True, fill='both')
        text_widget.insert('1.0', stats_text)
        text_widget.config(state='disabled')
        
        # Graphs Tabs (only if visualizations are available)
        if VISUALIZATIONS_AVAILABLE:
            self._add_graph_tab(notebook, "Top Issued Books", "data/plots/top_issued_books.png")
            self._add_graph_tab(notebook, "Top Wanted Books", "data/plots/top_wanted_books.png")
            self._add_graph_tab(notebook, "Transaction Types", "data/plots/transaction_types.png")
            self._add_graph_tab(notebook, "Books by Genre", "data/plots/books_by_genre.png")
            self._add_graph_tab(notebook, "Transaction Timeline", "data/plots/transaction_timeline.png")
            self._add_graph_tab(notebook, "Book Availability", "data/plots/book_availability.png")
        else:
            # Show message about installing visualization libraries
            info_frame = tk.Frame(stats_frame, bg='white')
            info_frame.pack(fill='x', padx=20, pady=20)
            info_label = tk.Label(info_frame, 
                                 text="📊 To enable graphs, install visualization libraries:\npip install matplotlib seaborn numpy Pillow",
                                 font=('Arial', 10),
                                 bg='white', fg='#6C757D',
                                 justify='left')
            info_label.pack()
    
    def _add_graph_tab(self, notebook, tab_name, image_path):
        """Add a tab with a graph image"""
        graph_frame = tk.Frame(notebook, bg='white')
        notebook.add(graph_frame, text=tab_name)
        
        scroll_frame = tk.Frame(graph_frame, bg='white')
        scroll_frame.pack(fill='both', expand=True)
        
        # Create canvas with scrollbar
        canvas = tk.Canvas(scroll_frame, bg='white')
        scrollbar = ttk.Scrollbar(scroll_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Load and display image
        if not VISUALIZATIONS_AVAILABLE:
            no_viz_label = tk.Label(scrollable_frame, 
                                   text="Visualization libraries not available.\nInstall with: pip install matplotlib seaborn numpy Pillow", 
                                   font=('Arial', 11),
                                   bg='white', fg='#6C757D',
                                   justify='center')
            no_viz_label.pack(pady=50)
        elif os.path.exists(image_path):
            try:
                img = Image.open(image_path)
                # Resize if too large
                max_width = 900
                if img.width > max_width:
                    ratio = max_width / img.width
                    new_height = int(img.height * ratio)
                    try:
                        img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
                    except AttributeError:
                        # Fallback for older Pillow versions
                        img = img.resize((max_width, new_height), Image.LANCZOS)
                
                photo = ImageTk.PhotoImage(img)
                img_label = tk.Label(scrollable_frame, image=photo, bg='white')
                img_label.image = photo  # Keep a reference
                img_label.pack(pady=10)
            except Exception as e:
                error_label = tk.Label(scrollable_frame, 
                                      text=f"Could not load graph: {str(e)}", 
                                      font=('Arial', 10),
                                      bg='white', fg='red')
                error_label.pack(pady=20)
        else:
            no_data_label = tk.Label(scrollable_frame, 
                                    text="No data available for this graph", 
                                    font=('Arial', 12),
                                    bg='white', fg='gray')
            no_data_label.pack(pady=50)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    # Helper methods for displaying data
    def show_books_window(self, title, books):
        """Show books in a new window"""
        if not books:
            messagebox.showinfo("Info", "No books found")
            return
        
        books_window = tk.Toplevel(self.parent_window)
        books_window.title(title)
        books_window.geometry("800x600")
        books_window.configure(bg='white')
        
        # Title
        title_frame = tk.Frame(books_window, bg='white')
        title_frame.pack(fill='x', padx=20, pady=20)
        tk.Label(title_frame, text=title, font=('Arial', 16, 'bold'), bg='white').pack()
        
        # Treeview for books
        tree_frame = tk.Frame(books_window, bg='white')
        tree_frame.pack(expand=True, fill='both', padx=20, pady=(0, 20))
        
        columns = ("ID", "Title", "Author", "Genre", "Available", "Total", "Issued")
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Add books to tree
        for book in books:
            waiting_count = len(self.get_waiting_list_for_book(book['id']))
            status = "Available" if int(book.get("available_copies", 0)) > 0 else f"Waiting: {waiting_count}"
            
            tree.insert('', 'end', values=(
                book['id'],
                book['title'],
                book['author'],
                book['genre'],
                book.get('available_copies', 0),
                book.get('total_copies', 0),
                f"{book.get('issued_count', 0)} ({status})"
            ))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
    
    def show_book_selection_dialog(self, books, title, callback):
        """Show book selection dialog"""
        if not books:
            messagebox.showinfo("Info", "No books available")
            return
        
        dialog = tk.Toplevel(self.parent_window)
        dialog.title(title)
        dialog.geometry("700x500")
        dialog.configure(bg='white')
        dialog.transient(self.parent_window)
        dialog.grab_set()
        
        # Title
        title_frame = tk.Frame(dialog, bg='white')
        title_frame.pack(fill='x', padx=20, pady=20)
        tk.Label(title_frame, text=title, font=('Arial', 14, 'bold'), bg='white').pack()
        
        # Treeview
        tree_frame = tk.Frame(dialog, bg='white')
        tree_frame.pack(expand=True, fill='both', padx=20, pady=(0, 20))
        
        columns = ("ID", "Title", "Author", "Genre", "Available", "Total")
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Add books to tree
        for book in books:
            waiting_count = len(self.get_waiting_list_for_book(book['id']))
            status = "Available" if int(book.get("available_copies", 0)) > 0 else f"Waiting: {waiting_count}"
            
            tree.insert('', 'end', values=(
                book['id'],
                book['title'],
                book['author'],
                book['genre'],
                book.get('available_copies', 0),
                f"{book.get('total_copies', 0)} ({status})"
            ))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Buttons
        buttons_frame = tk.Frame(dialog, bg='white')
        buttons_frame.pack(fill='x', padx=20, pady=(0, 20))
        
        def select_book():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Selection Required", "Please select a book")
                return
            
            item = tree.item(selection[0])
            book_id = item['values'][0]
            book = get_book_by_id(books, book_id)
            callback(book)
            dialog.destroy()
        
        ttk.Button(buttons_frame, text="Select", style='Success.TButton', command=select_book).pack(side='left', padx=(0, 10))
        ttk.Button(buttons_frame, text="Cancel", command=dialog.destroy).pack(side='left')
    
    def show_waiting_lists_window(self, waiting_lists, title="Waiting Lists"):
        """Show waiting lists in a new window"""
        if not waiting_lists:
            messagebox.showinfo("Info", "No waiting lists found")
            return
        
        window = tk.Toplevel(self.parent_window)
        window.title(title)
        window.geometry("800x600")
        window.configure(bg='white')
        
        # Title
        title_frame = tk.Frame(window, bg='white')
        title_frame.pack(fill='x', padx=20, pady=20)
        tk.Label(title_frame, text=title, font=('Arial', 16, 'bold'), bg='white').pack()
        
        # Content
        content_frame = tk.Frame(window, bg='white')
        content_frame.pack(expand=True, fill='both', padx=20, pady=(0, 20))
        
        # Group by book
        books = load_books()
        users = load_users()
        books_with_waiting = {}
        
        for entry in waiting_lists:
            book_id = entry.get("book_id")
            if book_id not in books_with_waiting:
                books_with_waiting[book_id] = []
            books_with_waiting[book_id].append(entry)
        
        text_content = ""
        for book_id, entries in books_with_waiting.items():
            book = get_book_by_id(books, book_id)
            if book:
                text_content += f"\nBook: {book['title']} by {book['author']}\n"
                text_content += f"Available copies: {book['available_copies']}/{book['total_copies']}\n"
                text_content += "Waiting list:\n"
                
                for entry in sorted(entries, key=lambda x: x.get("position", 0)):
                    user = get_user_by_id(users, entry.get("user_id"))
                    if user:
                        user_name = user.get("name", "Unknown")
                        user_email = user.get("email", "Unknown")
                        text_content += f"  {entry.get('position')}. {user_name} ({user_email}) - joined: {entry.get('joined_at', 'Unknown')[:10]}\n"
                    else:
                        text_content += f"  {entry.get('position')}. Unknown User (ID: {entry.get('user_id')}) - joined: {entry.get('joined_at', 'Unknown')[:10]}\n"
                text_content += "\n"
        
        text_widget = tk.Text(content_frame, font=('Arial', 10), wrap=tk.WORD, bg='white')
        text_widget.pack(expand=True, fill='both')
        text_widget.insert('1.0', text_content)
        text_widget.config(state='disabled')
    
    def get_waiting_list_for_book(self, book_id):
        """Helper method to get waiting list for a book"""
        from storage import get_waiting_list_for_book
        return get_waiting_list_for_book(book_id)
