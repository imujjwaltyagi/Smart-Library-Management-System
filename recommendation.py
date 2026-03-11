from collections import Counter
from typing import Any, Dict, List

from storage import get_book_by_id


def recommend_books_for_user(user_id: str, books: List[Dict[str, Any]], transactions: List[Dict[str, Any]], top_n: int = 5) -> List[Dict[str, Any]]:
    if not books:
        return []
    user_txn_book_ids = [t["book_id"] for t in transactions if t.get("user_id") == user_id]
    user_history_books = [b for b in books if b.get("id") in set(user_txn_book_ids)]

    genre_counter = Counter([b.get("genre", "").strip().lower() for b in user_history_books if b.get("genre")])
    author_counter = Counter([b.get("author", "").strip().lower() for b in user_history_books if b.get("author")])

    scored: List[Dict[str, Any]] = []
    for book in books:
        if int(book.get("available_copies", 0)) <= 0:
            continue
        genre = (book.get("genre") or "").strip().lower()
        author = (book.get("author") or "").strip().lower()
        base = 0.0
        base += author_counter.get(author, 0) * 3.0
        base += genre_counter.get(genre, 0) * 2.0
        base += float(book.get("issued_count", 0)) * 0.25  
        if base > 0:
            scored.append({"book": book, "score": base})
    if not scored:
        for book in books:
            if int(book.get("available_copies", 0)) > 0:
                scored.append({"book": book, "score": float(book.get("issued_count", 0))})

    scored.sort(key=lambda x: x["score"], reverse=True)
    return [s["book"] for s in scored[:top_n]]
