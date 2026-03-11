"""
Renewal request management module
"""
from typing import Dict, List, Any, Optional
from storage import (
    load_transactions, save_transactions, load_renewal_requests, save_renewal_requests,
    load_books, get_book_by_id, generate_id, now_iso, calculate_due_date,
    get_waiting_list_for_book
)


def create_renewal_request(user_id: str, book_id: str, borrowing_days: int = 14) -> Optional[Dict[str, Any]]:
    """
    Create a renewal request for a book.
    Returns the created request or None if request cannot be created.
    """
    transactions = load_transactions()
    requests = load_renewal_requests()
    books = load_books()
    
    # Find the active issue transaction for this user and book
    # Count issues vs returns to find currently active issue
    issue_txns = []
    return_txns = []
    
    for txn in transactions:
        if txn.get("user_id") == user_id and txn.get("book_id") == book_id:
            if txn.get("type") == "ISSUE":
                issue_txns.append(txn)
            elif txn.get("type") == "RETURN":
                return_txns.append(txn)
    
    # If more returns than issues, user doesn't have the book
    if len(return_txns) >= len(issue_txns):
        return None  # User doesn't have this book issued
    
    # Get the most recent issue that hasn't been returned
    active_issue = issue_txns[len(return_txns)]
    
    if not active_issue:
        return None  # User doesn't have this book issued
    
    # Check if there's already a pending request for this transaction
    transaction_id = active_issue.get("timestamp", "")
    for req in requests:
        if (req.get("user_id") == user_id and 
            req.get("book_id") == book_id and 
            req.get("status") == "pending"):
            return None  # Already has a pending request
    
    # Check if book has waiting list (might want to reject if someone is waiting)
    waiting_list = get_waiting_list_for_book(book_id)
    if waiting_list:
        # Could reject if someone is waiting, but for now we allow it
        pass
    
    # Create renewal request
    new_due_date = calculate_due_date(borrowing_days)
    request = {
        "id": generate_id("renew"),
        "user_id": user_id,
        "book_id": book_id,
        "transaction_id": transaction_id,
        "status": "pending",
        "requested_at": now_iso(),
        "processed_at": "",
        "processed_by": "",
        "new_due_date": new_due_date,
    }
    
    requests.append(request)
    save_renewal_requests(requests)
    return request


def get_user_renewal_requests(user_id: str, status: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get renewal requests for a user, optionally filtered by status"""
    requests = load_renewal_requests()
    user_requests = [r for r in requests if r.get("user_id") == user_id]
    if status:
        user_requests = [r for r in user_requests if r.get("status") == status]
    return user_requests


def get_pending_renewal_requests() -> List[Dict[str, Any]]:
    """Get all pending renewal requests"""
    requests = load_renewal_requests()
    return [r for r in requests if r.get("status") == "pending"]


def approve_renewal_request(request_id: str, admin_id: str) -> bool:
    """Approve a renewal request and update the transaction due date"""
    requests = load_renewal_requests()
    transactions = load_transactions()
    
    request = None
    for r in requests:
        if r.get("id") == request_id:
            request = r
            break
    
    if not request or request.get("status") != "pending":
        return False
    
    # Update request status
    request["status"] = "approved"
    request["processed_at"] = now_iso()
    request["processed_by"] = admin_id
    
    # Update transaction due date
    user_id = request.get("user_id")
    book_id = request.get("book_id")
    transaction_id = request.get("transaction_id")
    
    # Find the corresponding issue transaction by timestamp
    for txn in transactions:
        if (txn.get("type") == "ISSUE" and 
            txn.get("user_id") == user_id and 
            txn.get("book_id") == book_id and
            txn.get("timestamp") == transaction_id):
            # Update due date
            txn["due_date"] = request.get("new_due_date")
            break
    
    save_renewal_requests(requests)
    save_transactions(transactions)
    return True


def reject_renewal_request(request_id: str, admin_id: str) -> bool:
    """Reject a renewal request"""
    requests = load_renewal_requests()
    
    request = None
    for r in requests:
        if r.get("id") == request_id:
            request = r
            break
    
    if not request or request.get("status") != "pending":
        return False
    
    request["status"] = "rejected"
    request["processed_at"] = now_iso()
    request["processed_by"] = admin_id
    
    save_renewal_requests(requests)
    return True


def get_books_available_for_renewal(user_id: str) -> List[Dict[str, Any]]:
    """Get list of books that can be renewed by a user"""
    transactions = load_transactions()
    books = load_books()
    requests = load_renewal_requests()
    
    # Get active issues
    active_issues = {}
    for txn in transactions:
        if txn.get("type") == "ISSUE" and txn.get("user_id") == user_id:
            key = (txn.get("user_id"), txn.get("book_id"))
            if key not in active_issues:
                active_issues[key] = txn
        elif txn.get("type") == "RETURN" and txn.get("user_id") == user_id:
            key = (txn.get("user_id"), txn.get("book_id"))
            if key in active_issues:
                del active_issues[key]
    
    renewable_books = []
    pending_request_book_ids = {r.get("book_id") for r in requests 
                               if r.get("user_id") == user_id and r.get("status") == "pending"}
    
    # Get active issues by counting issues vs returns
    for book_id in set(bid for (uid, bid) in active_issues.keys() if uid == user_id):
        if book_id in pending_request_book_ids:
            continue  # Already has pending request
        
        # Find the active issue transaction for this book
        issue_txns = [t for t in transactions 
                     if t.get("type") == "ISSUE" and t.get("user_id") == user_id and t.get("book_id") == book_id]
        return_txns = [t for t in transactions 
                      if t.get("type") == "RETURN" and t.get("user_id") == user_id and t.get("book_id") == book_id]
        
        if len(return_txns) >= len(issue_txns):
            continue  # Book has been returned
        
        active_issue = issue_txns[len(return_txns)]
        book = get_book_by_id(books, book_id)
        if book:
            renewable_books.append({
                "book": book,
                "due_date": active_issue.get("due_date", ""),
                "issue_date": active_issue.get("timestamp", ""),
            })
    
    return renewable_books

