from typing import Any, Dict, List, Optional
from storage import (generate_id,load_books,save_books,
    load_transactions,
    save_transactions,
    load_notifications,
    save_notifications,
    load_users,
    get_user_by_email,
    get_user_by_id,
    load_waiting_list,
    get_waiting_list_for_book,
    get_user_by_id as get_user_by_id_func,
)
def admin_menu(user: Dict[str, Any]) -> None:
    while True:
        print("\n=== Admin Menu ===")
        print("1. Add Book")
        print("2. List Books")
        print("3. Search Books")
        print("4. Add Book Copies")
        print("5. Send Notification")
        print("6. View Waiting Lists")
        print("7. Analytics")
        print("8. Back")
        choice = input("Choose: ").strip()
        match choice:
            case "1":
                add_book()
            case "2":
                list_books()
            case "3":
                search_books()
            case "4":
                add_book_copies()
            case "5":
                send_notification(user)
            case "6":
                view_waiting_lists()
            case "7":
                analytics()
            case "8":
                break
            case _:
                print("Invalid choice")


def add_book() -> None:
    books = load_books()
    print("\n=== Add Book ===")
    while True:
        book_id = input("Enter Book ID: ").strip()
        if not book_id:
            print("Book ID cannot be empty. Please enter a valid ID.")
            continue
        existing_book = next((b for b in books if b.get("id") == book_id), None)
        if existing_book:
            print(f"Book ID '{book_id}' already exists. Please enter a different ID.")
            continue
        
        break
    
    title = input("Title: ").strip()
    author = input("Author: ").strip()
    genre = input("Genre: ").strip()
    total_copies = int(input("Total copies: ").strip() or "0")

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
    print(f"Book added successfully with ID: {book_id}")


def add_book_copies() -> None:
    books = load_books()
    if not books:
        print("No books found.")
        return
    
    print("\n=== Add Book Copies ===")
    print("Select a book to add copies:")
    print("-" * 80)
    for i, book in enumerate(books, 1):
        waiting_count = len(get_waiting_list_for_book(book['id']))
        waiting_info = f" | {waiting_count} waiting" if waiting_count > 0 else ""
        print(f"{i}. Book ID: {book['id']}")
        print(f"   Title: {book['title']} by {book['author']} ({book['genre']})")
        print(f"   Current: {book['available_copies']}/{book['total_copies']} available{waiting_info}")
        print("-" * 80)

    try:
        choice = int(input("Enter book number (0 to cancel): ").strip())
        if choice == 0:
            return
        if 1 <= choice <= len(books):
            selected_book = books[choice - 1]
            
            print(f"\nSelected: {selected_book['title']} by {selected_book['author']}")
            print(f"Current copies: {selected_book['total_copies']} total, {selected_book['available_copies']} available")
            
            copies_to_add = int(input("Enter number of copies to add: ").strip() or "0")
            if copies_to_add <= 0:
                print("Invalid number of copies.")
                return

            selected_book['total_copies'] = int(selected_book['total_copies']) + copies_to_add
            selected_book['available_copies'] = int(selected_book['available_copies']) + copies_to_add
            
            save_books(books)
            print(f"Added {copies_to_add} copies successfully!")
            print(f"New total: {selected_book['total_copies']} copies, {selected_book['available_copies']} available")
     
            if selected_book['available_copies'] > 0:
                waiting_list = get_waiting_list_for_book(selected_book['id'])
                if waiting_list:
                    print(f"Notifying {len(waiting_list)} people on the waiting list...")
                    notifications = load_notifications()
                    users = load_users()
                    for waiting_entry in waiting_list:
                        user_id = waiting_entry.get('user_id')
                        position = waiting_entry.get('position')
                    
                        user = next((u for u in users if u.get("id") == user_id), None)
                        user_name = user.get("name", "Student") if user else "Student"
                        
                        notification = {
                            "id": generate_id("ntf"),
                            "message": f"Good news {user_name}! More copies of '{selected_book['title']}' are now available! You are position {position} in line.",
                            "target_user_id": user_id,
                            "created_by": "system",
                        }
                        notifications.append(notification)
                    
                    save_notifications(notifications)
                    print(f"✅ Notifications sent to {len(waiting_list)} users on waiting list.")
        else:
            print("Invalid choice.")
    except ValueError:
        print("Invalid input. Please enter a number.")


def list_books() :
    books = load_books()
    if not books:
        print("No books found.")
        return
    print("\n--- Books ---")
    for b in books:
        waiting_count = len(get_waiting_list_for_book(b['id']))
        waiting_info = f" | {waiting_count} waiting" if waiting_count > 0 else ""
        print(f"{b['id']} | {b['title']} by {b['author']} | {b['genre']} | {b['available_copies']}/{b['total_copies']} available | issued {b['issued_count']} times{waiting_info}")

def search_books() :
    books = load_books()
    if not books:
        print("No books to search.")
        return
    q = input("Search by title/author/genre: ").strip().lower()
    print("\n--- Results ---")
    for b in books:
        if (
            q in b.get("title", "").lower()
            or q in b.get("author", "").lower()
            or q in b.get("genre", "").lower()
        ):
            print(f"{b['id']} | {b['title']} by {b['author']} | {b['genre']} | {b['available_copies']}/{b['total_copies']} available")

def send_notification(user: Dict[str, Any]) :
    notifications = load_notifications()
    print("\n=== Send Notification ===")
    scope = input("Scope (1=Global, 2=Specific student): ").strip()
    message = input("Message: ").strip()
    target_user_id: Optional[str] = None
    if scope == "2":
        target_identifier = input("Target student email or id: ").strip()
        users = load_users()
        target = get_user_by_id(users, target_identifier) or get_user_by_email(users, target_identifier.lower())
        if not target:
            print("No student found with that email or id.")
            return
        target_user_id = target.get("id")

    notif = {
        "id": generate_id("ntf"),
        "message": message,
        "target_user_id": target_user_id,
        "created_by": user.get("id"),
    }
    notifications.append(notif)
    save_notifications(notifications)
    print("Notification sent.")

def view_waiting_lists() -> None:
    books = load_books()
    waiting_list = load_waiting_list()
    users = load_users()
    
    if not waiting_list:
        print("No waiting lists found.")
        return

    print("\n=== Waiting Lists ===")
    books_with_waiting = {}
    for entry in waiting_list:
        book_id = entry.get("book_id")
        if book_id not in books_with_waiting:
            books_with_waiting[book_id] = []
        books_with_waiting[book_id].append(entry)
    
    for book_id, entries in books_with_waiting.items():
        book = next((b for b in books if b.get("id") == book_id), None)
        if book:
            print(f"\nBook: {book['title']} by {book['author']}")
            print(f"Available copies: {book['available_copies']}/{book['total_copies']}")
            print("Waiting list:")
            for entry in sorted(entries, key=lambda x: x.get("position", 0)):
                user = next((u for u in users if u.get("id") == entry.get("user_id")), None)
                if user:
                    user_name = user.get("name", "Unknown")
                    user_email = user.get("email", "Unknown")
                    print(f"  {entry.get('position')}. {user_name} ({user_email}) - joined: {entry.get('joined_at', 'Unknown')}")
                else:
                    print(f"  {entry.get('position')}. Unknown User (ID: {entry.get('user_id')}) - joined: {entry.get('joined_at', 'Unknown')}")


def analytics() :
    books = load_books()
    txns = load_transactions()
    waiting_list = load_waiting_list()
    
    total_books = len(books)
    total_issues = sum(1 for t in txns if t.get("type") == "ISSUE")
    total_returns = sum(1 for t in txns if t.get("type") == "RETURN")
    total_waiting = len(waiting_list)

    most_issued = sorted(books, key=lambda b: b.get("issued_count", 0), reverse=True)[:5]
    
    books_waiting_counts = {}
    for entry in waiting_list:
        book_id = entry.get("book_id")
        books_waiting_counts[book_id] = books_waiting_counts.get(book_id, 0) + 1
    
    most_wanted = sorted(books_waiting_counts.items(), key=lambda x: x[1], reverse=True)[:5]

    print("\n=== Analytics ===")
    print(f"Total books: {total_books}")
    print(f"Total issues: {total_issues}")
    print(f"Total returns: {total_returns}")
    print(f"Total waiting list entries: {total_waiting}")
    print("\nTop 5 most issued:")
    for b in most_issued:
        print(f"- {b['title']} by {b['author']} (issued {b['issued_count']})")
    
    if most_wanted:
        print("\nTop 5 most wanted (by waiting list):")
        for book_id, count in most_wanted:
            book = next((b for b in books if b.get("id") == book_id), None)
            if book:
                print(f"- {book['title']} by {book['author']} ({count} waiting)")
