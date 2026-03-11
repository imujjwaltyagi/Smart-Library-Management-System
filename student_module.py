from typing import Any, Dict, List

from recommendation import recommend_books_for_user
from storage import (
    load_books,
    load_notifications,
    load_transactions,
    save_transactions,
    get_book_by_id,
    now_iso,
    add_to_waiting_list,
    remove_from_waiting_list,
    get_user_waiting_lists,
    is_user_on_waiting_list,
    get_waiting_list_for_book,
)


def student_menu(user: Dict[str, Any]) -> None:
    while True:
        print("\n=== Student Menu ===")
        print("1. Search Books")
        print("2. Get Recommendations")
        print("3. Issue Book")
        print("4. Return Book")
        print("5. Join Waiting List")
        print("6. Leave Waiting List")
        print("7. View My Waiting Lists")
        print("8. View Notifications")
        print("9. Dashboard")
        print("10. Back")
        choice = input("Choose: ").strip()
        match choice:
            case "1":
                search_books()
            case "2":
                get_recommendations(user)
            case "3":
                issue_book(user)
            case "4":
                return_book(user)
            case "5":
                join_waiting_list(user)
            case "6":
                leave_waiting_list(user)
            case "7":
                view_my_waiting_lists(user)
            case "8":
                view_notifications(user)
            case "9":
                dashboard(user)
            case "10":
                break
            case _:
                print("Invalid choice")

def search_books() -> None:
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
            waiting_count = len(get_waiting_list_for_book(b['id']))
            status = "Available" if int(b.get("available_copies", 0)) > 0 else f"Waiting list: {waiting_count}"
            print(f"{b['id']} | {b['title']} by {b['author']} | {b['genre']} | {b['available_copies']}/{b['total_copies']} available | {status}")


def get_recommendations(user: Dict[str, Any]) -> None:
    books = load_books()
    txns = load_transactions()
    recs = recommend_books_for_user(user.get("id"), books, txns, top_n=5)
    print("\n--- Recommended for you ---")
    if not recs:
        print("No recommendations yet. Try issuing some books first.")
        return
    for b in recs:
        print(f"{b['id']} | {b['title']} by {b['author']} | {b['genre']}")


def _increment_book_issue_counts(book: Dict[str, Any]) -> None:
    book["issued_count"] = int(book.get("issued_count", 0)) + 1
    book["available_copies"] = max(0, int(book.get("available_copies", 0)) - 1)


def _increment_book_return_counts(book: Dict[str, Any]) -> None:
    book["available_copies"] = int(book.get("available_copies", 0)) + 1


def issue_book(user: Dict[str, Any]) -> None:
    from storage import load_books, save_books, load_notifications, save_notifications, generate_id  # local import to avoid cycles

    books = load_books()
    if not books:
        print("No books available.")
        return
    print("\n--- All Books in Library ---")
    print("Copy the Book ID from below:")
    print("-" * 80)
    for book in books:
        status = "Available" if int(book.get("available_copies", 0)) > 0 else "Unavailable"
        waiting_count = len(get_waiting_list_for_book(book['id']))
        waiting_info = f" ({waiting_count} waiting)" if waiting_count > 0 and int(book.get("available_copies", 0)) <= 0 else ""
        print(f"Book ID: {book['id']}")
        print(f"Title: {book['title']} by {book['author']} ({book['genre']})")
        print(f"Status: {status}{waiting_info}")
        print("-" * 80)

    book_id = input("\nEnter Book ID to issue: ").strip()
    book = get_book_by_id(books, book_id)
    if not book:
        print("Book not found.")
        return
    if int(book.get("available_copies", 0)) <= 0:
        print("No copies available.")
        if is_user_on_waiting_list(book_id, user.get("id")):
            print("You are already on the waiting list for this book.")
        else:
            join_choice = input("Would you like to join the waiting list? (y/n): ").strip().lower()
            if join_choice == 'y':
                if add_to_waiting_list(book_id, user.get("id")):
                    waiting_count = len(get_waiting_list_for_book(book_id))
                    print(f"Added to waiting list. You are position {waiting_count}.")
                else:
                    print("Failed to add to waiting list.")
        return
    if is_user_on_waiting_list(book_id, user.get("id")):
        remove_from_waiting_list(book_id, user.get("id"))
        print("Removed from waiting list.")

    _increment_book_issue_counts(book)
    save_books(books)

    txns = load_transactions()
    txns.append(
        {
            "type": "ISSUE",
            "book_id": book_id,
            "user_id": user.get("id"),
            "timestamp": now_iso(),
        }
    )
    save_transactions(txns)
    print(f"Issued '{book['title']}'.")


def return_book(user: Dict[str, Any]) -> None:
    from storage import load_books, save_books, load_notifications, save_notifications, generate_id, get_next_user_in_waiting_list  # local import to avoid cycles

    books = load_books()
    txns = load_transactions()

    user_txns = [t for t in txns if t.get("user_id") == user.get("id")]
    
    counts = {}
    for t in user_txns:
        k = t.get("book_id")
        counts[k] = counts.get(k, 0) + (1 if t.get("type") == "ISSUE" else -1)
    
    active_book_ids = {k for k, v in counts.items() if v > 0}
    active_books = [b for b in books if b.get("id") in active_book_ids]
    
    if not active_books:
        print("You don't have any books to return.")
        return
    
    print("\n--- Books You Currently Have ---")
    print("Copy the Book ID from below:")
    print("-" * 80)
    for book in active_books:
        print(f"Book ID: {book['id']}")
        print(f"Title: {book['title']} by {book['author']} ({book['genre']})")
        print("-" * 80)

    book_id = input("\nEnter Book ID to return: ").strip()
    book = get_book_by_id(books, book_id)
    if not book:
        print("Book not found.")
        return
    if book_id not in active_book_ids:
        print("You don't have this book to return.")
        return

    _increment_book_return_counts(book)
    save_books(books)

    txns.append(
        {
            "type": "RETURN",
            "book_id": book_id,
            "user_id": user.get("id"),
            "timestamp": now_iso(),
        }
    )
    save_transactions(txns)
    print(f"Returned '{book['title']}'.")

    next_user = get_next_user_in_waiting_list(book_id)
    if next_user:
        from storage import load_users 
        users = load_users()
        next_user_info = next((u for u in users if u.get("id") == next_user.get("user_id")), None)
        user_name = next_user_info.get("name", "Student") if next_user_info else "Student"
        
        notifications = load_notifications()
        notification = {
            "id": generate_id("ntf"),
            "message": f"Good news {user_name}! Book '{book['title']}' is now available! You are next in line.",
            "target_user_id": next_user.get("user_id"),
            "created_by": "system",
        }
        notifications.append(notification)
        save_notifications(notifications)
        print(f"Next user in waiting list has been notified.")


def view_notifications(user: Dict[str, Any]) -> None:
    from storage import load_users  
    
    notifs = load_notifications()
    users = load_users()
    print("\n--- Notifications ---")
    for n in notifs:
        if n.get("target_user_id") in (None, user.get("id")):
            created_by = n.get("created_by", "")
            creator_info = ""
            if created_by and created_by != "system":
                creator = next((u for u in users if u.get("id") == created_by), None)
                if creator:
                    creator_info = f" (from {creator.get('name', 'Unknown')})"
            
            print(f"{n['message']}{creator_info}")


def dashboard(user: Dict[str, Any]) -> None:
    books = load_books()
    txns = load_transactions()
    user_txns = [t for t in txns if t.get("user_id") == user.get("id")]
    issued = [t for t in user_txns if t.get("type") == "ISSUE"]
    returned = [t for t in user_txns if t.get("type") == "RETURN"]

    print("\n=== Dashboard ===")
    print(f"Books issued: {len(issued)}")
    print(f"Books returned: {len(returned)}")

    counts = {}
    for t in user_txns:
        k = t.get("book_id")
        counts[k] = counts.get(k, 0) + (1 if t.get("type") == "ISSUE" else -1)
    active_ids = {k for k, v in counts.items() if v > 0}
    active_books = [b for b in books if b.get("id") in active_ids]

    if active_books:
        print("Currently with you:")
        for b in active_books:
            print(f"- {b['title']} by {b['author']}")
    else:
        print("No active borrowed books.")

    user_waiting_lists = get_user_waiting_lists(user.get("id"))
    if user_waiting_lists:
        print(f"\nOn waiting lists: {len(user_waiting_lists)}")
        for w in user_waiting_lists:
            book = get_book_by_id(books, w.get("book_id"))
            if book:
                print(f"- {book['title']} by {book['author']} (position {w.get('position')})")


def join_waiting_list(user: Dict[str, Any]) -> None:
    books = load_books()
    if not books:
        print("No books available.")
        return

    unavailable_books = []
    for book in books:
        if int(book.get("available_copies", 0)) <= 0:
            if not is_user_on_waiting_list(book.get("id"), user.get("id")):
                unavailable_books.append(book)

    if not unavailable_books:
        print("All books are currently available or you are already on waiting lists for unavailable books.")
        return

    print("\n--- Books Available for Waiting List ---")
    print("Copy the Book ID from below:")
    print("-" * 80)
    for book in unavailable_books:
        waiting_count = len(get_waiting_list_for_book(book['id']))
        print(f"Book ID: {book['id']}")
        print(f"Title: {book['title']} by {book['author']} ({book['genre']})")
        print(f"Status: {waiting_count} people waiting")
        print("-" * 80)

    book_id = input("\nEnter Book ID to join waiting list: ").strip()
    book = get_book_by_id(books, book_id)
    if not book:
        print("Book not found.")
        return

    if int(book.get("available_copies", 0)) > 0:
        print("Book is currently available. You can issue it directly.")
        return

    if is_user_on_waiting_list(book_id, user.get("id")):
        print("You are already on the waiting list for this book.")
        return

    if add_to_waiting_list(book_id, user.get("id")):
        waiting_count = len(get_waiting_list_for_book(book_id))
        print(f"Successfully added to waiting list for '{book['title']}'. You are position {waiting_count}.")
    else:
        print("Failed to add to waiting list.")


def leave_waiting_list(user: Dict[str, Any]) -> None:
    books = load_books()
    user_waiting_lists = get_user_waiting_lists(user.get("id"))
    
    if not user_waiting_lists:
        print("You are not on any waiting lists.")
        return

    print("\n--- Your Waiting Lists ---")
    for i, w in enumerate(user_waiting_lists, 1):
        book = get_book_by_id(books, w.get("book_id"))
        if book:
            print(f"{i}. {book['title']} by {book['author']} (position {w.get('position')})")

    try:
        choice = int(input("Enter number to leave waiting list (0 to cancel): ").strip())
        if choice == 0:
            return
        if 1 <= choice <= len(user_waiting_lists):
            selected = user_waiting_lists[choice - 1]
            book = get_book_by_id(books, selected.get("book_id"))
            if remove_from_waiting_list(selected.get("book_id"), user.get("id")):
                print(f"Removed from waiting list for '{book['title']}'.")
            else:
                print("Failed to remove from waiting list.")
        else:
            print("Invalid choice.")
    except ValueError:
        print("Invalid input.")


def view_my_waiting_lists(user: Dict[str, Any]) -> None:
    books = load_books()
    user_waiting_lists = get_user_waiting_lists(user.get("id"))
    
    if not user_waiting_lists:
        print("You are not on any waiting lists.")
        return

    print("\n--- Your Waiting Lists ---")
    for w in user_waiting_lists:
        book = get_book_by_id(books, w.get("book_id"))
        if book:
            total_waiting = len(get_waiting_list_for_book(w.get("book_id")))
            print(f"- {book['title']} by {book['author']} | Position {w.get('position')} of {total_waiting} | Joined: {w.get('joined_at', 'Unknown')}")
