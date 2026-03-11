import csv
import os
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
USERS_FILE = os.path.join(DATA_DIR, "users.csv")
BOOKS_FILE = os.path.join(DATA_DIR, "books.csv")
TXNS_FILE = os.path.join(DATA_DIR, "transactions.csv")
NOTIFS_FILE = os.path.join(DATA_DIR, "notifications.csv")
WAITING_LIST_FILE = os.path.join(DATA_DIR, "waiting_list.csv")
FINES_FILE = os.path.join(DATA_DIR, "fines.csv")
RENEWAL_REQUESTS_FILE = os.path.join(DATA_DIR, "renewal_requests.csv")

def _ensure_csv_file(path: str, fieldnames: List[str]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        with open(path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()


def _read_csv(path: str) -> List[Dict[str, Any]]:
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return [dict(row) for row in reader]


def _write_csv(path: str, rows: List[Dict[str, Any]], fieldnames: List[str]) -> None:
    with open(path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fieldnames})

def load_users() -> List[Dict[str, Any]]:
    rows = _read_csv(USERS_FILE)
    users: List[Dict[str, Any]] = []
    for r in rows:
        users.append(
            {
                "id": r.get("id", ""),
                "name": r.get("name", ""),
                "email": r.get("email", ""),
                "password": r.get("password", ""),
                "role": r.get("role", ""),
            }
        )
    return users


def save_users(users: List[Dict[str, Any]]) -> None:
    fieldnames = ["id", "name", "email", "password", "role"]
    _ensure_csv_file(USERS_FILE, fieldnames)
    _write_csv(USERS_FILE, users, fieldnames)



def load_books() -> List[Dict[str, Any]]:
    rows = _read_csv(BOOKS_FILE)
    books: List[Dict[str, Any]] = []
    for r in rows:
        books.append(
            {
                "id": r.get("id", ""),
                "title": r.get("title", ""),
                "author": r.get("author", ""),
                "genre": r.get("genre", ""),
                "total_copies": int(r.get("total_copies", "0") or 0),
                "available_copies": int(r.get("available_copies", "0") or 0),
                "issued_count": int(r.get("issued_count", "0") or 0),
            }
        )
    return books


def save_books(books: List[Dict[str, Any]]) -> None:
    fieldnames = [
        "id",
        "title",
        "author",
        "genre",
        "total_copies",
        "available_copies",
        "issued_count",
    ]

    rows: List[Dict[str, Any]] = []
    for b in books:
        rows.append(
            {
                "id": b.get("id", ""),
                "title": b.get("title", ""),
                "author": b.get("author", ""),
                "genre": b.get("genre", ""),
                "total_copies": str(int(b.get("total_copies", 0) or 0)),
                "available_copies": str(int(b.get("available_copies", 0) or 0)),
                "issued_count": str(int(b.get("issued_count", 0) or 0)),
            }
        )
    _ensure_csv_file(BOOKS_FILE, fieldnames)
    _write_csv(BOOKS_FILE, rows, fieldnames)



def load_transactions() -> List[Dict[str, Any]]:
    rows = _read_csv(TXNS_FILE)
    txns: List[Dict[str, Any]] = []
    for r in rows:
        txn = {
            "type": r.get("type", ""),
            "book_id": r.get("book_id", ""),
            "user_id": r.get("user_id", ""),
            "timestamp": r.get("timestamp", ""),
        }
        # Add due_date if it exists (for ISSUE transactions)
        if r.get("due_date"):
            txn["due_date"] = r.get("due_date")
        txns.append(txn)
    return txns


def save_transactions(transactions: List[Dict[str, Any]]) -> None:
    fieldnames = ["type", "book_id", "user_id", "timestamp", "due_date"]
    _ensure_csv_file(TXNS_FILE, fieldnames)
    rows: List[Dict[str, Any]] = []
    for t in transactions:
        rows.append({
            "type": t.get("type", ""),
            "book_id": t.get("book_id", ""),
            "user_id": t.get("user_id", ""),
            "timestamp": t.get("timestamp", ""),
            "due_date": t.get("due_date", ""),
        })
    _write_csv(TXNS_FILE, rows, fieldnames)


def load_notifications() -> List[Dict[str, Any]]:
    rows = _read_csv(NOTIFS_FILE)
    notifications: List[Dict[str, Any]] = []
    for r in rows:
        target = r.get("target_user_id", "") or None
        notifications.append(
            {
                "id": r.get("id", ""),
                "message": r.get("message", ""),
                "target_user_id": target,
                "created_by": r.get("created_by", ""),
            }
        )
    return notifications


def save_notifications(notifications: List[Dict[str, Any]]) -> None:
    fieldnames = ["id", "message", "target_user_id", "created_by"]
    rows: List[Dict[str, Any]] = []
    for n in notifications:
        rows.append(
            {
                "id": n.get("id", ""),
                "message": n.get("message", ""),
                "target_user_id": n.get("target_user_id") or "",
                "created_by": n.get("created_by", ""),
            }
        )
    _ensure_csv_file(NOTIFS_FILE, fieldnames)
    _write_csv(NOTIFS_FILE, rows, fieldnames)


def load_waiting_list() -> List[Dict[str, Any]]:
    rows = _read_csv(WAITING_LIST_FILE)
    waiting_list: List[Dict[str, Any]] = []
    for r in rows:
        waiting_list.append(
            {
                "id": r.get("id", ""),
                "book_id": r.get("book_id", ""),
                "user_id": r.get("user_id", ""),
                "position": int(r.get("position", "0") or 0),
                "joined_at": r.get("joined_at", ""),
            }
        )
    return waiting_list


def save_waiting_list(waiting_list: List[Dict[str, Any]]) -> None:
    fieldnames = ["id", "book_id", "user_id", "position", "joined_at"]
    rows: List[Dict[str, Any]] = []
    for w in waiting_list:
        rows.append(
            {
                "id": w.get("id", ""),
                "book_id": w.get("book_id", ""),
                "user_id": w.get("user_id", ""),
                "position": str(int(w.get("position", 0) or 0)),
                "joined_at": w.get("joined_at", ""),
            }
        )
    _ensure_csv_file(WAITING_LIST_FILE, fieldnames)
    _write_csv(WAITING_LIST_FILE, rows, fieldnames)

#helper

def now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


def generate_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"


def calculate_due_date(borrowing_days: int = 14) -> str:
    """Calculate due date from current date"""
    due_date = datetime.utcnow() + timedelta(days=borrowing_days)
    return due_date.isoformat(timespec="seconds") + "Z"


def parse_iso_date(date_str: str) -> Optional[datetime]:
    """Parse ISO format date string to datetime object"""
    try:
        if not date_str:
            return None
        # Remove Z suffix if present
        if date_str.endswith('Z'):
            date_str = date_str[:-1]
        # Try parsing with fromisoformat
        try:
            return datetime.fromisoformat(date_str)
        except ValueError:
            # Fallback: try parsing without timezone
            if 'T' in date_str:
                date_part, time_part = date_str.split('T', 1)
                time_part = time_part.split('.')[0]  # Remove microseconds
                return datetime.strptime(f"{date_part} {time_part}", "%Y-%m-%d %H:%M:%S")
            else:
                return datetime.strptime(date_str, "%Y-%m-%d")
    except Exception:
        return None


def calculate_overdue_days(due_date_str: str) -> int:
    """Calculate number of overdue days from due date"""
    due_date = parse_iso_date(due_date_str)
    if not due_date:
        return 0
    now = datetime.utcnow()
    if due_date.tzinfo:
        now = datetime.utcnow().replace(tzinfo=due_date.tzinfo)
    diff = (now - due_date).days
    return max(0, diff)


def calculate_fine_amount(overdue_days: int, fine_per_day: float = 5.0, max_fine: float = 500.0) -> float:
    """Calculate fine amount based on overdue days"""
    if overdue_days <= 0:
        return 0.0
    fine = overdue_days * fine_per_day
    return min(fine, max_fine)


def get_book_by_id(books: List[Dict[str, Any]], book_id: str) -> Optional[Dict[str, Any]]:
    for book in books:
        if book.get("id") == book_id:
            return book
    return None


def get_user_by_email(users: List[Dict[str, Any]], email: str) -> Optional[Dict[str, Any]]:
    email_l = email.strip().lower()
    for user in users:
        if user.get("email", "").lower() == email_l:
            return user
    return None


def get_user_by_id(users: List[Dict[str, Any]], user_id: str) -> Optional[Dict[str, Any]]:
    for user in users:
        if user.get("id") == user_id:
            return user
    return None


def add_to_waiting_list(book_id: str, user_id: str) -> bool:
    waiting_list = load_waiting_list()
    
    for entry in waiting_list:
        if entry.get("book_id") == book_id and entry.get("user_id") == user_id:
            return False
    
    book_entries = [w for w in waiting_list if w.get("book_id") == book_id]
    next_position = len(book_entries) + 1
    waiting_entry = {
        "id": generate_id("wl"),
        "book_id": book_id,
        "user_id": user_id,
        "position": next_position,
        "joined_at": now_iso(),
    }
    waiting_list.append(waiting_entry)
    save_waiting_list(waiting_list)
    return True


def remove_from_waiting_list(book_id: str, user_id: str) -> bool:
    """Remove user from waiting list for a book. Returns True if found and removed."""
    waiting_list = load_waiting_list()
    original_length = len(waiting_list)
    waiting_list = [w for w in waiting_list if not (w.get("book_id") == book_id and w.get("user_id") == user_id)]
    
    if len(waiting_list) < original_length:
        book_entries = [w for w in waiting_list if w.get("book_id") == book_id]
        book_entries.sort(key=lambda x: x.get("joined_at", ""))
        for i, entry in enumerate(book_entries, 1):
            entry["position"] = i
        
        save_waiting_list(waiting_list)
        return True
    return False


def get_waiting_list_for_book(book_id: str) -> List[Dict[str, Any]]:
    waiting_list = load_waiting_list()
    book_entries = [w for w in waiting_list if w.get("book_id") == book_id]
    return sorted(book_entries, key=lambda x: x.get("position", 0))


def get_next_user_in_waiting_list(book_id: str) -> Optional[Dict[str, Any]]:
    waiting_list = get_waiting_list_for_book(book_id)
    return waiting_list[0] if waiting_list else None


def is_user_on_waiting_list(book_id: str, user_id: str) -> bool:
    waiting_list = load_waiting_list()
    return any(w.get("book_id") == book_id and w.get("user_id") == user_id for w in waiting_list)


def get_user_waiting_lists(user_id: str) -> List[Dict[str, Any]]:
    waiting_list = load_waiting_list()
    return [w for w in waiting_list if w.get("user_id") == user_id]


def load_fines() -> List[Dict[str, Any]]:
    rows = _read_csv(FINES_FILE)
    fines: List[Dict[str, Any]] = []
    for r in rows:
        fines.append(
            {
                "id": r.get("id", ""),
                "user_id": r.get("user_id", ""),
                "book_id": r.get("book_id", ""),
                "transaction_id": r.get("transaction_id", ""),
                "amount": float(r.get("amount", "0") or 0),
                "reason": r.get("reason", ""),
                "status": r.get("status", "pending"),  # pending, paid, waived
                "created_at": r.get("created_at", ""),
                "paid_at": r.get("paid_at", ""),
            }
        )
    return fines


def save_fines(fines: List[Dict[str, Any]]) -> None:
    fieldnames = ["id", "user_id", "book_id", "transaction_id", "amount", "reason", "status", "created_at", "paid_at"]
    _ensure_csv_file(FINES_FILE, fieldnames)
    rows: List[Dict[str, Any]] = []
    for f in fines:
        rows.append({
            "id": f.get("id", ""),
            "user_id": f.get("user_id", ""),
            "book_id": f.get("book_id", ""),
            "transaction_id": f.get("transaction_id", ""),
            "amount": str(f.get("amount", 0) or 0),
            "reason": f.get("reason", ""),
            "status": f.get("status", "pending"),
            "created_at": f.get("created_at", ""),
            "paid_at": f.get("paid_at", ""),
        })
    _write_csv(FINES_FILE, rows, fieldnames)


def load_renewal_requests() -> List[Dict[str, Any]]:
    rows = _read_csv(RENEWAL_REQUESTS_FILE)
    requests: List[Dict[str, Any]] = []
    for r in rows:
        requests.append(
            {
                "id": r.get("id", ""),
                "user_id": r.get("user_id", ""),
                "book_id": r.get("book_id", ""),
                "transaction_id": r.get("transaction_id", ""),
                "status": r.get("status", "pending"),  # pending, approved, rejected
                "requested_at": r.get("requested_at", ""),
                "processed_at": r.get("processed_at", ""),
                "processed_by": r.get("processed_by", ""),
                "new_due_date": r.get("new_due_date", ""),
            }
        )
    return requests


def save_renewal_requests(requests: List[Dict[str, Any]]) -> None:
    fieldnames = ["id", "user_id", "book_id", "transaction_id", "status", "requested_at", "processed_at", "processed_by", "new_due_date"]
    _ensure_csv_file(RENEWAL_REQUESTS_FILE, fieldnames)
    rows: List[Dict[str, Any]] = []
    for r in requests:
        rows.append({
            "id": r.get("id", ""),
            "user_id": r.get("user_id", ""),
            "book_id": r.get("book_id", ""),
            "transaction_id": r.get("transaction_id", ""),
            "status": r.get("status", "pending"),
            "requested_at": r.get("requested_at", ""),
            "processed_at": r.get("processed_at", ""),
            "processed_by": r.get("processed_by", ""),
            "new_due_date": r.get("new_due_date", ""),
        })
    _write_csv(RENEWAL_REQUESTS_FILE, rows, fieldnames)


def ensure_storage() -> None:
    _ensure_csv_file(USERS_FILE, ["id", "name", "email", "password", "role"])
    _ensure_csv_file(
        BOOKS_FILE,
        [
            "id",
            "title",
            "author",
            "genre",
            "total_copies",
            "available_copies",
            "issued_count",
        ],
    )
    _ensure_csv_file(TXNS_FILE, ["type", "book_id", "user_id", "timestamp", "due_date"])
    _ensure_csv_file(NOTIFS_FILE, ["id", "message", "target_user_id", "created_by"])
    _ensure_csv_file(WAITING_LIST_FILE, ["id", "book_id", "user_id", "position", "joined_at"])
    _ensure_csv_file(FINES_FILE, ["id", "user_id", "book_id", "transaction_id", "amount", "reason", "status", "created_at", "paid_at"])
    _ensure_csv_file(RENEWAL_REQUESTS_FILE, ["id", "user_id", "book_id", "transaction_id", "status", "requested_at", "processed_at", "processed_by", "new_due_date"])
    for legacy in ("users.json", "books.json", "transactions.json", "notifications.json", "waiting_list.json"):
        p = os.path.join(DATA_DIR, legacy)
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                pass
