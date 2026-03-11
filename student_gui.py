import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import Dict, Any, Optional, Callable
from storage import (
    load_books, save_books, load_transactions, save_transactions,
    load_notifications, load_waiting_list, save_waiting_list,
    load_users, get_book_by_id, get_user_by_id, generate_id, now_iso,
    get_waiting_list_for_book, get_user_waiting_lists, is_user_on_waiting_list,
    calculate_due_date, parse_iso_date
)
from fines_module import (
    get_user_fines, get_total_fine_amount, get_overdue_books_for_user,
    check_and_create_fines_for_overdue_books, mark_fine_as_paid
)
from renewal_module import (
    create_renewal_request, get_user_renewal_requests, get_books_available_for_renewal
)
from recommendation import recommend_books_for_user

# Optional visualization imports
try:
    from visualizations import (
        plot_student_reading_stats, plot_student_genre_preference, plot_student_timeline
    )
    from PIL import Image, ImageTk
    VISUALIZATIONS_AVAILABLE = True
except ImportError:
    VISUALIZATIONS_AVAILABLE = False
    print("Note: Visualization libraries not available. Graphs will not be displayed.")
    print("Install them with: pip install matplotlib seaborn numpy Pillow")

import os


class StudentGUI:
    def __init__(self, parent_window: tk.Tk, current_user: Dict[str, Any], on_logout: Callable[[], None]):
        self.parent_window = parent_window
        self.current_user = current_user
        self.on_logout = on_logout
        self.setup_student_dashboard()
    
    def setup_student_dashboard(self):
        """Show student dashboard"""
        # Clear any existing widgets
        for widget in self.parent_window.winfo_children():
            widget.destroy()
        
        # Header with modern styling
        header_frame = tk.Frame(self.parent_window, bg='#5CB85C', height=70)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Header content
        header_content = tk.Frame(header_frame, bg='#5CB85C')
        header_content.pack(expand=True, fill='both', padx=30, pady=15)
        
        # Welcome text
        welcome_label = tk.Label(header_content, 
                                text=f"Student Dashboard", 
                                font=('Segoe UI', 18, 'bold'),
                                bg='#5CB85C',
                                fg='white')
        welcome_label.pack(side='left')
        
        # User info
        user_label = tk.Label(header_content, 
                             text=f"Welcome, {self.current_user.get('name')}", 
                             font=('Segoe UI', 12),
                             bg='#5CB85C',
                             fg='#E8F8E8')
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
                                  text="Library Services", 
                                  font=('Segoe UI', 16, 'bold'),
                                  bg='#F8F9FA',
                                  fg='#2C3E50')
        dashboard_title.pack(pady=(0, 25))
        
        # Student menu buttons with better grid
        buttons_frame = tk.Frame(main_frame, bg='#F8F9FA')
        buttons_frame.pack(fill='x', pady=(0, 20))
        
        menu_buttons = [
            ("Search Books", self.student_search_books, 'Primary.TButton'),
            ("Get Recommendations", self.student_get_recommendations, 'Primary.TButton'),
            ("Issue Book", self.student_issue_book, 'Success.TButton'),
            ("Return Book", self.student_return_book, 'Warning.TButton'),
            ("Request Renewal", self.student_request_renewal, 'Primary.TButton'),
            ("My Fines", self.student_view_fines, 'Danger.TButton'),
            ("Join Waiting List", self.student_join_waiting_list, 'Warning.TButton'),
            ("Leave Waiting List", self.student_leave_waiting_list, 'Danger.TButton'),
            ("My Waiting Lists", self.student_view_waiting_lists, 'Warning.TButton'),
            ("Notifications", self.student_view_notifications, 'Primary.TButton'),
            ("Dashboard", self.student_dashboard, 'Success.TButton'),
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
    
    def student_search_books(self):
        """Student: Search books"""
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
            
            self.show_books_window(f"Search Results for: {query}", filtered_books, show_issue_button=True)
    
    def student_get_recommendations(self):
        """Student: Get book recommendations"""
        books = load_books()
        transactions = load_transactions()
        recommendations = recommend_books_for_user(self.current_user.get("id"), books, transactions, top_n=5)
        
        if not recommendations:
            messagebox.showinfo("Recommendations", "No recommendations yet. Try issuing some books first.")
            return
        
        self.show_books_window("Recommended Books", recommendations, show_issue_button=True)
    
    def student_issue_book(self):
        """Student: Issue a book"""
        books = load_books()
        if not books:
            messagebox.showinfo("Info", "No books available")
            return
        
        self.show_book_selection_dialog(books, "Issue Book", self.issue_book_for_student, show_issue_button=True)
    
    def issue_book_for_student(self, book):
        """Issue book for student"""
        try:
            if int(book.get("available_copies", 0)) <= 0:
                messagebox.showwarning("Unavailable", f"No copies available for '{book['title']}'")
                return
            
            # Update book availability
            books = load_books()
            for b in books:
                if b['id'] == book['id']:
                    b["issued_count"] = int(b.get("issued_count", 0)) + 1
                    b["available_copies"] = max(0, int(b.get("available_copies", 0)) - 1)
                    break
            
            save_books(books)
            
            # Record transaction with due date (14 days from now)
            due_date = calculate_due_date(borrowing_days=14)
            transactions = load_transactions()
            transactions.append({
                "type": "ISSUE",
                "book_id": book['id'],
                "user_id": self.current_user.get("id"),
                "timestamp": now_iso(),
                "due_date": due_date,
            })
            save_transactions(transactions)
            
            # Parse and format due date for display
            due_date_obj = parse_iso_date(due_date)
            due_date_str = due_date_obj.strftime("%Y-%m-%d") if due_date_obj else due_date[:10]
            
            messagebox.showinfo("Success", f"Successfully issued '{book['title']}'\nDue Date: {due_date_str}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to issue book: {str(e)}")
    
    def student_return_book(self):
        """Student: Return a book"""
        transactions = load_transactions()
        user_transactions = [t for t in transactions if t.get("user_id") == self.current_user.get("id")]
        
        # Calculate active books
        counts = {}
        for t in user_transactions:
            k = t.get("book_id")
            counts[k] = counts.get(k, 0) + (1 if t.get("type") == "ISSUE" else -1)
        
        active_book_ids = {k for k, v in counts.items() if v > 0}
        
        if not active_book_ids:
            messagebox.showinfo("Info", "You don't have any books to return")
            return
        
        books = load_books()
        active_books = [b for b in books if b.get("id") in active_book_ids]
        
        self.show_book_selection_dialog(active_books, "Return Book", self.return_book_for_student, show_return_button=True)
    
    def return_book_for_student(self, book):
        """Return book for student"""
        try:
            # Update book availability
            books = load_books()
            for b in books:
                if b['id'] == book['id']:
                    b["available_copies"] = int(b.get("available_copies", 0)) + 1
                    break
            
            save_books(books)
            
            # Record transaction
            transactions = load_transactions()
            transactions.append({
                "type": "RETURN",
                "book_id": book['id'],
                "user_id": self.current_user.get("id"),
                "timestamp": now_iso(),
            })
            save_transactions(transactions)
            
            messagebox.showinfo("Success", f"Successfully returned '{book['title']}'")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to return book: {str(e)}")
    
    def student_join_waiting_list(self):
        """Student: Join waiting list"""
        books = load_books()
        unavailable_books = []
        
        for book in books:
            if int(book.get("available_copies", 0)) <= 0:
                waiting_list = load_waiting_list()
                if not any(w.get("book_id") == book.get("id") and w.get("user_id") == self.current_user.get("id") for w in waiting_list):
                    unavailable_books.append(book)
        
        if not unavailable_books:
            messagebox.showinfo("Info", "All books are currently available or you are already on waiting lists for unavailable books")
            return
        
        self.show_book_selection_dialog(unavailable_books, "Join Waiting List", self.join_waiting_list_for_student)
    
    def join_waiting_list_for_student(self, book):
        """Join waiting list for student"""
        try:
            waiting_list = load_waiting_list()
            
            # Check if already on waiting list
            for entry in waiting_list:
                if entry.get("book_id") == book['id'] and entry.get("user_id") == self.current_user.get("id"):
                    messagebox.showwarning("Already Listed", "You are already on the waiting list for this book")
                    return
            
            # Add to waiting list
            book_entries = [w for w in waiting_list if w.get("book_id") == book['id']]
            next_position = len(book_entries) + 1
            
            waiting_entry = {
                "id": generate_id("wl"),
                "book_id": book['id'],
                "user_id": self.current_user.get("id"),
                "position": next_position,
                "joined_at": now_iso(),
            }
            waiting_list.append(waiting_entry)
            save_waiting_list(waiting_list)
            
            messagebox.showinfo("Success", f"Successfully added to waiting list for '{book['title']}'. You are position {next_position}.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to join waiting list: {str(e)}")
    
    def student_leave_waiting_list(self):
        """Student: Leave waiting list"""
        waiting_list = load_waiting_list()
        user_waiting_lists = [w for w in waiting_list if w.get("user_id") == self.current_user.get("id")]
        
        if not user_waiting_lists:
            messagebox.showinfo("Info", "You are not on any waiting lists")
            return
        
        books = load_books()
        waiting_books = []
        for w in user_waiting_lists:
            book = get_book_by_id(books, w.get("book_id"))
            if book:
                waiting_books.append((book, w))
        
        self.show_waiting_list_selection_dialog(waiting_books, self.leave_waiting_list_for_student)
    
    def leave_waiting_list_for_student(self, book, waiting_entry):
        """Leave waiting list for student"""
        try:
            waiting_list = load_waiting_list()
            original_length = len(waiting_list)
            waiting_list = [w for w in waiting_list if not (w.get("book_id") == book['id'] and w.get("user_id") == self.current_user.get("id"))]
            
            if len(waiting_list) < original_length:
                # Recalculate positions
                book_entries = [w for w in waiting_list if w.get("book_id") == book['id']]
                book_entries.sort(key=lambda x: x.get("joined_at", ""))
                for i, entry in enumerate(book_entries, 1):
                    entry["position"] = i
                
                save_waiting_list(waiting_list)
                messagebox.showinfo("Success", f"Removed from waiting list for '{book['title']}'")
            else:
                messagebox.showerror("Error", "Failed to remove from waiting list")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to leave waiting list: {str(e)}")
    
    def student_view_waiting_lists(self):
        """Student: View my waiting lists"""
        waiting_list = load_waiting_list()
        user_waiting_lists = [w for w in waiting_list if w.get("user_id") == self.current_user.get("id")]
        
        if not user_waiting_lists:
            messagebox.showinfo("Info", "You are not on any waiting lists")
            return
        
        self.show_waiting_lists_window(user_waiting_lists, title="My Waiting Lists")
    
    def student_view_notifications(self):
        """Student: View notifications"""
        notifications = load_notifications()
        user_notifications = []
        
        for n in notifications:
            if n.get("target_user_id") in (None, self.current_user.get("id")):
                user_notifications.append(n)
        
        if not user_notifications:
            messagebox.showinfo("Notifications", "No notifications")
            return
        
        self.show_notifications_window(user_notifications)
    
    def student_view_fines(self):
        """Student: View fines and overdue books"""
        user_id = self.current_user.get("id")
        
        # Check and create fines for overdue books
        check_and_create_fines_for_overdue_books()
        
        # Get user fines
        fines = get_user_fines(user_id)
        total_fine = get_total_fine_amount(user_id, "pending")
        overdue_books = get_overdue_books_for_user(user_id)
        
        # Create fines window
        fines_window = tk.Toplevel(self.parent_window)
        fines_window.title("My Fines")
        fines_window.geometry("800x600")
        fines_window.configure(bg='white')
        
        # Title
        title_frame = tk.Frame(fines_window, bg='#D9534F', height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        tk.Label(title_frame, text="My Fines & Overdue Books", 
                font=('Segoe UI', 18, 'bold'), bg='#D9534F', fg='white').pack(pady=15)
        
        # Summary frame
        summary_frame = tk.Frame(fines_window, bg='#F8F9FA', relief='raised', bd=2)
        summary_frame.pack(fill='x', padx=20, pady=20)
        
        summary_text = f"Total Pending Fine: ₹{total_fine:.2f}"
        if total_fine > 0:
            summary_text += f"\nPending Fines: {len([f for f in fines if f.get('status') == 'pending'])}"
        summary_text += f"\nOverdue Books: {len(overdue_books)}"
        
        tk.Label(summary_frame, text=summary_text, 
                font=('Segoe UI', 12, 'bold'), bg='#F8F9FA', fg='#D9534F',
                justify='left').pack(padx=20, pady=15)
        
        # Content frame with notebook
        notebook = ttk.Notebook(fines_window)
        notebook.pack(expand=True, fill='both', padx=20, pady=(0, 20))
        
        # Fines tab
        fines_frame = tk.Frame(notebook, bg='white')
        notebook.add(fines_frame, text='Fines')
        
        if fines:
            # Create treeview for fines
            tree_frame = tk.Frame(fines_frame, bg='white')
            tree_frame.pack(expand=True, fill='both', padx=20, pady=20)
            
            columns = ("Book", "Amount", "Reason", "Status", "Created")
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=150)
            
            books = load_books()
            for fine in fines:
                book = get_book_by_id(books, fine.get("book_id"))
                book_title = book.get("title", "Unknown") if book else "Unknown"
                created_at = fine.get("created_at", "")[:10] if fine.get("created_at") else ""
                
                tree.insert('', 'end', values=(
                    book_title[:40],
                    f"₹{fine.get('amount', 0):.2f}",
                    fine.get("reason", "")[:50],
                    fine.get("status", "pending").upper(),
                    created_at
                ))
            
            scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            tree.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')
        else:
            tk.Label(fines_frame, text="No fines", font=('Arial', 12),
                    bg='white', fg='gray').pack(pady=50)
        
        # Overdue Books tab
        overdue_frame = tk.Frame(notebook, bg='white')
        notebook.add(overdue_frame, text='Overdue Books')
        
        if overdue_books:
            tree_frame = tk.Frame(overdue_frame, bg='white')
            tree_frame.pack(expand=True, fill='both', padx=20, pady=20)
            
            columns = ("Book", "Due Date", "Days Overdue", "Fine Amount")
            tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
            
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=180)
            
            for item in overdue_books:
                due_date_obj = parse_iso_date(item.get("due_date", ""))
                due_date_str = due_date_obj.strftime("%Y-%m-%d") if due_date_obj else item.get("due_date", "")[:10]
                
                tree.insert('', 'end', values=(
                    item["book"].get("title", "Unknown")[:40],
                    due_date_str,
                    item.get("overdue_days", 0),
                    f"₹{item.get('fine_amount', 0):.2f}"
                ))
            
            scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            tree.pack(side='left', fill='both', expand=True)
            scrollbar.pack(side='right', fill='y')
        else:
            tk.Label(overdue_frame, text="No overdue books", font=('Arial', 12),
                    bg='white', fg='green').pack(pady=50)
    
    def student_request_renewal(self):
        """Student: Request renewal for a book"""
        user_id = self.current_user.get("id")
        renewable_books = get_books_available_for_renewal(user_id)
        
        if not renewable_books:
            messagebox.showinfo("Info", "No books available for renewal.\n\nYou may have:\n- No books currently issued\n- Already have pending renewal requests\n- All books are already renewed")
            return
        
        # Show book selection dialog
        books = [item["book"] for item in renewable_books]
        self.show_renewal_book_selection_dialog(renewable_books, self.request_renewal_for_book)
    
    def request_renewal_for_book(self, book_info):
        """Request renewal for selected book"""
        try:
            user_id = self.current_user.get("id")
            book = book_info["book"]
            book_id = book.get("id")
            
            # Create renewal request
            request = create_renewal_request(user_id, book_id, borrowing_days=14)
            
            if request:
                due_date_obj = parse_iso_date(request.get("new_due_date", ""))
                new_due_date_str = due_date_obj.strftime("%Y-%m-%d") if due_date_obj else request.get("new_due_date", "")[:10]
                
                messagebox.showinfo("Success", 
                                  f"Renewal request submitted for '{book.get('title')}'\n\n"
                                  f"New due date (if approved): {new_due_date_str}\n\n"
                                  f"Please wait for admin approval.")
            else:
                messagebox.showerror("Error", "Could not create renewal request. You may already have a pending request for this book.")
        
        except Exception as e:
            messagebox.showerror("Error", f"Failed to request renewal: {str(e)}")
    
    def show_renewal_book_selection_dialog(self, renewable_books, callback):
        """Show book selection dialog for renewal"""
        dialog = tk.Toplevel(self.parent_window)
        dialog.title("Request Book Renewal")
        dialog.geometry("700x500")
        dialog.configure(bg='white')
        dialog.transient(self.parent_window)
        dialog.grab_set()
        
        # Title
        title_frame = tk.Frame(dialog, bg='white')
        title_frame.pack(fill='x', padx=20, pady=20)
        tk.Label(title_frame, text="Select Book to Renew", font=('Arial', 14, 'bold'), bg='white').pack()
        
        # Treeview
        tree_frame = tk.Frame(dialog, bg='white')
        tree_frame.pack(expand=True, fill='both', padx=20, pady=(0, 20))
        
        columns = ("Title", "Author", "Due Date")
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=12)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=200)
        
        # Add books to tree
        for item in renewable_books:
            book = item["book"]
            due_date_obj = parse_iso_date(item.get("due_date", ""))
            due_date_str = due_date_obj.strftime("%Y-%m-%d") if due_date_obj else item.get("due_date", "")[:10]
            
            tree.insert('', 'end', values=(
                book.get("title", "Unknown"),
                book.get("author", "Unknown"),
                due_date_str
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
            
            index = tree.index(selection[0])
            book_info = renewable_books[index]
            callback(book_info)
            dialog.destroy()
        
        ttk.Button(buttons_frame, text="Request Renewal", style='Success.TButton', command=select_book).pack(side='left', padx=(0, 10))
        ttk.Button(buttons_frame, text="Cancel", command=dialog.destroy).pack(side='left')
    
    def student_dashboard(self):
        """Student: Show dashboard with graphs"""
        books = load_books()
        transactions = load_transactions()
        user_id = self.current_user.get("id")
        user_transactions = [t for t in transactions if t.get("user_id") == user_id]
        
        issued = [t for t in user_transactions if t.get("type") == "ISSUE"]
        returned = [t for t in user_transactions if t.get("type") == "RETURN"]
        
        # Calculate active books
        counts = {}
        for t in user_transactions:
            k = t.get("book_id")
            counts[k] = counts.get(k, 0) + (1 if t.get("type") == "ISSUE" else -1)
        
        active_ids = {k for k, v in counts.items() if v > 0}
        active_books = [b for b in books if b.get("id") in active_ids]
        
        # Get waiting lists
        waiting_list = load_waiting_list()
        user_waiting_lists = [w for w in waiting_list if w.get("user_id") == user_id]
        
        # Generate graphs if visualizations are available
        if VISUALIZATIONS_AVAILABLE:
            try:
                plot_student_reading_stats(transactions, user_id)
                plot_student_genre_preference(books, transactions, user_id)
                plot_student_timeline(transactions, user_id)
            except Exception as e:
                messagebox.showwarning("Graph Generation", f"Some graphs could not be generated: {str(e)}")
        
        # Create dashboard window with tabs
        dashboard_window = tk.Toplevel(self.parent_window)
        dashboard_window.title("Student Dashboard")
        dashboard_window.geometry("1000x700")
        dashboard_window.configure(bg='white')
        
        # Title
        title_frame = tk.Frame(dashboard_window, bg='#5CB85C', height=60)
        title_frame.pack(fill='x')
        title_frame.pack_propagate(False)
        tk.Label(title_frame, text="My Dashboard", 
                font=('Segoe UI', 18, 'bold'), bg='#5CB85C', fg='white').pack(pady=15)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(dashboard_window)
        notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        # Statistics Tab
        stats_frame = tk.Frame(notebook, bg='white')
        notebook.add(stats_frame, text='My Statistics')
        
        stats_text_frame = tk.Frame(stats_frame, bg='white')
        stats_text_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Statistics
        stats_text = f"""
Your Library Statistics:
• Books issued: {len(issued)}
• Books returned: {len(returned)}
• Currently borrowed: {len(active_books)}
• On waiting lists: {len(user_waiting_lists)}

Currently with you:
"""
        
        for book in active_books:
            stats_text += f"• {book['title']} by {book['author']}\n"
        
        if not active_books:
            stats_text += "• No active borrowed books\n"
        
        if user_waiting_lists:
            stats_text += "\nOn waiting lists:\n"
            for w in user_waiting_lists:
                book = get_book_by_id(books, w.get("book_id"))
                if book:
                    stats_text += f"• {book['title']} by {book['author']} (position {w.get('position')})\n"
        
        text_widget = tk.Text(stats_text_frame, font=('Arial', 11), wrap=tk.WORD, bg='white', relief='flat')
        text_widget.pack(expand=True, fill='both')
        text_widget.insert('1.0', stats_text)
        text_widget.config(state='disabled')
        
        # Graphs Tabs (only if visualizations are available)
        if VISUALIZATIONS_AVAILABLE:
            self._add_graph_tab(notebook, "Reading Stats", f"data/plots/student_stats_{user_id}.png")
            self._add_graph_tab(notebook, "Genre Preferences", f"data/plots/student_genres_{user_id}.png")
            self._add_graph_tab(notebook, "Reading Timeline", f"data/plots/student_timeline_{user_id}.png")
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
    def show_books_window(self, title, books, show_issue_button=False, show_return_button=False):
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
            waiting_count = len(get_waiting_list_for_book(book['id']))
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
        
        # Action buttons
        if show_issue_button or show_return_button:
            buttons_frame = tk.Frame(books_window, bg='white')
            buttons_frame.pack(fill='x', padx=20, pady=(0, 20))
            
            if show_issue_button:
                ttk.Button(buttons_frame, text="Issue Selected Book", 
                          style='Success.TButton',
                          command=lambda: self.action_on_selected_book(tree, books, 'issue')).pack(side='left', padx=(0, 10))
            
            if show_return_button:
                ttk.Button(buttons_frame, text="Return Selected Book", 
                          style='Warning.TButton',
                          command=lambda: self.action_on_selected_book(tree, books, 'return')).pack(side='left')
    
    def action_on_selected_book(self, tree, books, action):
        """Perform action on selected book"""
        selection = tree.selection()
        if not selection:
            messagebox.showwarning("Selection Required", "Please select a book")
            return
        
        item = tree.item(selection[0])
        book_id = item['values'][0]
        book = get_book_by_id(books, book_id)
        
        if action == 'issue':
            self.issue_book_for_student(book)
        elif action == 'return':
            self.return_book_for_student(book)
    
    def show_book_selection_dialog(self, books, title, callback, show_issue_button=False, show_return_button=False):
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
            waiting_count = len(get_waiting_list_for_book(book['id']))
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
    
    def show_waiting_list_selection_dialog(self, waiting_books, callback):
        """Show waiting list selection dialog"""
        dialog = tk.Toplevel(self.parent_window)
        dialog.title("Leave Waiting List")
        dialog.geometry("600x400")
        dialog.configure(bg='white')
        dialog.transient(self.parent_window)
        dialog.grab_set()
        
        # Title
        title_frame = tk.Frame(dialog, bg='white')
        title_frame.pack(fill='x', padx=20, pady=20)
        tk.Label(title_frame, text="Your Waiting Lists", font=('Arial', 14, 'bold'), bg='white').pack()
        
        # Treeview
        tree_frame = tk.Frame(dialog, bg='white')
        tree_frame.pack(expand=True, fill='both', padx=20, pady=(0, 20))
        
        columns = ("Title", "Author", "Position", "Joined")
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # Add waiting lists to tree
        for book, waiting_entry in waiting_books:
            tree.insert('', 'end', values=(
                book['title'],
                book['author'],
                waiting_entry.get('position', 'Unknown'),
                waiting_entry.get('joined_at', 'Unknown')[:10] if waiting_entry.get('joined_at') else 'Unknown'
            ))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Buttons
        buttons_frame = tk.Frame(dialog, bg='white')
        buttons_frame.pack(fill='x', padx=20, pady=(0, 20))
        
        def leave_waiting_list():
            selection = tree.selection()
            if not selection:
                messagebox.showwarning("Selection Required", "Please select a waiting list to leave")
                return
            
            index = tree.index(selection[0])
            book, waiting_entry = waiting_books[index]
            callback(book, waiting_entry)
            dialog.destroy()
        
        ttk.Button(buttons_frame, text="Leave Selected", style='Danger.TButton', command=leave_waiting_list).pack(side='left', padx=(0, 10))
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
    
    def show_notifications_window(self, notifications):
        """Show notifications in a new window"""
        window = tk.Toplevel(self.parent_window)
        window.title("Notifications")
        window.geometry("600x400")
        window.configure(bg='white')
        
        # Title
        title_frame = tk.Frame(window, bg='white')
        title_frame.pack(fill='x', padx=20, pady=20)
        tk.Label(title_frame, text="Notifications", font=('Arial', 16, 'bold'), bg='white').pack()
        
        # Content
        content_frame = tk.Frame(window, bg='white')
        content_frame.pack(expand=True, fill='both', padx=20, pady=(0, 20))
        
        text_content = ""
        for notification in notifications:
            created_by = notification.get("created_by", "")
            creator_info = ""
            if created_by and created_by != "system":
                users = load_users()
                creator = get_user_by_id(users, created_by)
                if creator:
                    creator_info = f" (from {creator.get('name', 'Unknown')})"
            
            text_content += f"• {notification['message']}{creator_info}\n\n"
        
        text_widget = tk.Text(content_frame, font=('Arial', 10), wrap=tk.WORD, bg='white')
        text_widget.pack(expand=True, fill='both')
        text_widget.insert('1.0', text_content)
        text_widget.config(state='disabled')
