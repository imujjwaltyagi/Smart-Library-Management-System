"""
Fine calculation and management module
"""
from typing import Dict, List, Any, Optional
from storage import (
    load_transactions, save_transactions, load_fines, save_fines,
    calculate_overdue_days, calculate_fine_amount, generate_id, now_iso,
    get_book_by_id, load_books
)


def check_and_create_fines_for_overdue_books() -> List[Dict[str, Any]]:
    """
    Check all active book issues and create fines for overdue books.
    Returns list of newly created fines.
    """
    transactions = load_transactions()
    fines = load_fines()
    books = load_books()
    
    # Get all active ISSUE transactions (not yet returned)
    active_issues = {}
    for txn in transactions:
        if txn.get("type") == "ISSUE":
            key = (txn.get("user_id"), txn.get("book_id"))
            if key not in active_issues:
                active_issues[key] = txn
        elif txn.get("type") == "RETURN":
            key = (txn.get("user_id"), txn.get("book_id"))
            if key in active_issues:
                del active_issues[key]
    
    new_fines = []
    # Create set of existing fine keys (user_id, book_id, timestamp)
    existing_fine_keys = set()
    for f in fines:
        if f.get("status") not in ("paid", "waived"):
            existing_fine_keys.add((f.get("user_id"), f.get("book_id"), f.get("transaction_id")))
    
    for (user_id, book_id), issue_txn in active_issues.items():
        due_date = issue_txn.get("due_date")
        if not due_date:
            continue
        
        transaction_id = issue_txn.get("timestamp", "")
        fine_key = (user_id, book_id, transaction_id)
        
        # Check if fine already exists for this transaction
        if fine_key in existing_fine_keys:
            continue
        
        overdue_days = calculate_overdue_days(due_date)
        if overdue_days > 0:
            fine_amount = calculate_fine_amount(overdue_days)
            
            book = get_book_by_id(books, book_id)
            book_title = book.get("title", "Unknown Book") if book else "Unknown Book"
            
            fine = {
                "id": generate_id("fine"),
                "user_id": user_id,
                "book_id": book_id,
                "transaction_id": transaction_id,
                "amount": fine_amount,
                "reason": f"Overdue: {book_title} - {overdue_days} day(s) overdue",
                "status": "pending",
                "created_at": now_iso(),
                "paid_at": "",
            }
            existing_fine_keys.add(fine_key)  # Mark as processed
            fines.append(fine)
            new_fines.append(fine)
    
    if new_fines:
        save_fines(fines)
    
    return new_fines


def get_user_fines(user_id: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get all fines for a user, optionally filtered by status"""
    fines = load_fines()
    user_fines = [f for f in fines if f.get("user_id") == user_id]
    if status:
        user_fines = [f for f in user_fines if f.get("status") == status]
    return user_fines


def get_total_fine_amount(user_id: str, status: str = "pending") -> float:
    """Get total fine amount for a user"""
    fines = get_user_fines(user_id, status)
    return sum(f.get("amount", 0) for f in fines)


def mark_fine_as_paid(fine_id: str) -> bool:
    """Mark a fine as paid"""
    fines = load_fines()
    for fine in fines:
        if fine.get("id") == fine_id:
            fine["status"] = "paid"
            fine["paid_at"] = now_iso()
            save_fines(fines)
            return True
    return False


def mark_fine_as_waived(fine_id: str) -> bool:
    """Mark a fine as waived (by admin)"""
    fines = load_fines()
    for fine in fines:
        if fine.get("id") == fine_id:
            fine["status"] = "waived"
            fine["paid_at"] = now_iso()
            save_fines(fines)
            return True
    return False


def get_overdue_books_for_user(user_id: str) -> List[Dict[str, Any]]:
    """Get list of overdue books for a user with fine information"""
    transactions = load_transactions()
    books = load_books()
    fines = load_fines()
    
    # Get active issues
    active_issues = {}
    for txn in transactions:
        if txn.get("type") == "ISSUE" and txn.get("user_id") == user_id:
            key = (txn.get("user_id"), txn.get("book_id"))
            active_issues[key] = txn
        elif txn.get("type") == "RETURN" and txn.get("user_id") == user_id:
            key = (txn.get("user_id"), txn.get("book_id"))
            if key in active_issues:
                del active_issues[key]
    
    overdue_books = []
    for (uid, book_id), issue_txn in active_issues.items():
        due_date = issue_txn.get("due_date")
        if not due_date:
            continue
        
        overdue_days = calculate_overdue_days(due_date)
        if overdue_days > 0:
            book = get_book_by_id(books, book_id)
            if book:
                # Find associated fine
                fine = next((f for f in fines if f.get("book_id") == book_id and 
                            f.get("user_id") == user_id and f.get("status") == "pending"), None)
                
                overdue_books.append({
                    "book": book,
                    "due_date": due_date,
                    "overdue_days": overdue_days,
                    "fine_amount": fine.get("amount", 0) if fine else calculate_fine_amount(overdue_days),
                    "fine_id": fine.get("id") if fine else None,
                    "transaction_id": issue_txn.get("timestamp"),
                })
    
    return overdue_books

