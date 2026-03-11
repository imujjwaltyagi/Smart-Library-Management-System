"""
Visualization module for library management system
Uses matplotlib, seaborn, and numpy to create graphs and charts
"""
import matplotlib.pyplot as plt
import matplotlib
import seaborn as sns
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime
import os

# Set backend to avoid display issues in GUI
matplotlib.use('Agg')

# Set seaborn style
sns.set_style("whitegrid")
sns.set_palette("husl")


def save_figure(fig, filepath: str, dpi: int = 100) -> str:
    """Save figure to file and return the filepath"""
    fig.savefig(filepath, dpi=dpi, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return filepath


def plot_top_issued_books(books: List[Dict[str, Any]], top_n: int = 5, output_dir: str = "data/plots") -> str:
    """Create bar chart of top N most issued books"""
    os.makedirs(output_dir, exist_ok=True)
    
    # Sort books by issued_count
    sorted_books = sorted(books, key=lambda b: b.get("issued_count", 0), reverse=True)[:top_n]
    
    if not sorted_books:
        return None
    
    titles = [b.get("title", "Unknown")[:30] for b in sorted_books]  # Truncate long titles
    issued_counts = [b.get("issued_count", 0) for b in sorted_books]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(range(len(titles)), issued_counts, color=sns.color_palette("husl", len(titles)))
    ax.set_yticks(range(len(titles)))
    ax.set_yticklabels(titles)
    ax.set_xlabel('Number of Times Issued', fontsize=12, fontweight='bold')
    ax.set_title(f'Top {len(sorted_books)} Most Issued Books', fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='x', alpha=0.3)
    
    # Add value labels on bars
    for i, (bar, count) in enumerate(zip(bars, issued_counts)):
        ax.text(count + max(issued_counts) * 0.01, i, str(count), 
                va='center', fontweight='bold')
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, "top_issued_books.png")
    return save_figure(fig, filepath)


def plot_top_wanted_books(books: List[Dict[str, Any]], waiting_list: List[Dict[str, Any]], 
                          top_n: int = 5, output_dir: str = "data/plots") -> Optional[str]:
    """Create bar chart of top N most wanted books (by waiting list)"""
    os.makedirs(output_dir, exist_ok=True)
    
    # Count waiting list entries per book
    books_waiting_counts = {}
    for entry in waiting_list:
        book_id = entry.get("book_id")
        books_waiting_counts[book_id] = books_waiting_counts.get(book_id, 0) + 1
    
    if not books_waiting_counts:
        return None
    
    # Sort by waiting count
    most_wanted = sorted(books_waiting_counts.items(), key=lambda x: x[1], reverse=True)[:top_n]
    
    # Get book titles
    book_dict = {b.get("id"): b for b in books}
    titles = []
    waiting_counts = []
    
    for book_id, count in most_wanted:
        book = book_dict.get(book_id)
        if book:
            titles.append(book.get("title", "Unknown")[:30])
            waiting_counts.append(count)
    
    if not titles:
        return None
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(range(len(titles)), waiting_counts, color=sns.color_palette("coolwarm", len(titles)))
    ax.set_yticks(range(len(titles)))
    ax.set_yticklabels(titles)
    ax.set_xlabel('Number of People Waiting', fontsize=12, fontweight='bold')
    ax.set_title(f'Top {len(titles)} Most Wanted Books (Waiting List)', fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='x', alpha=0.3)
    
    # Add value labels on bars
    for i, (bar, count) in enumerate(zip(bars, waiting_counts)):
        ax.text(count + max(waiting_counts) * 0.01, i, str(count), 
                va='center', fontweight='bold')
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, "top_wanted_books.png")
    return save_figure(fig, filepath)


def plot_transaction_types(transactions: List[Dict[str, Any]], output_dir: str = "data/plots") -> str:
    """Create pie chart of transaction types (Issues vs Returns)"""
    os.makedirs(output_dir, exist_ok=True)
    
    issue_count = sum(1 for t in transactions if t.get("type") == "ISSUE")
    return_count = sum(1 for t in transactions if t.get("type") == "RETURN")
    
    if issue_count == 0 and return_count == 0:
        # Create empty chart
        fig, ax = plt.subplots(figsize=(8, 8))
        ax.text(0.5, 0.5, 'No transactions yet', ha='center', va='center', fontsize=14)
        ax.set_title('Transaction Types Distribution', fontsize=14, fontweight='bold')
        filepath = os.path.join(output_dir, "transaction_types.png")
        return save_figure(fig, filepath)
    
    labels = ['Issues', 'Returns']
    sizes = [issue_count, return_count]
    colors = sns.color_palette("pastel", 2)
    explode = (0.05, 0.05)  # Slight separation
    
    fig, ax = plt.subplots(figsize=(8, 8))
    wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels, colors=colors,
                                       autopct='%1.1f%%', shadow=True, startangle=90,
                                       textprops={'fontsize': 12, 'fontweight': 'bold'})
    
    ax.set_title('Transaction Types Distribution', fontsize=14, fontweight='bold', pad=20)
    
    # Add total count text
    total = issue_count + return_count
    ax.text(0, -1.2, f'Total Transactions: {total}', ha='center', fontsize=11, 
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, "transaction_types.png")
    return save_figure(fig, filepath)


def plot_books_by_genre(books: List[Dict[str, Any]], output_dir: str = "data/plots") -> Optional[str]:
    """Create bar chart of books by genre"""
    os.makedirs(output_dir, exist_ok=True)
    
    if not books:
        return None
    
    # Count books by genre
    genre_counts = {}
    for book in books:
        genre = book.get("genre", "Unknown")
        genre_counts[genre] = genre_counts.get(genre, 0) + 1
    
    if not genre_counts:
        return None
    
    # Sort by count
    sorted_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)
    genres = [g[0] for g in sorted_genres]
    counts = [g[1] for g in sorted_genres]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(range(len(genres)), counts, color=sns.color_palette("Set2", len(genres)))
    ax.set_xticks(range(len(genres)))
    ax.set_xticklabels(genres, rotation=45, ha='right')
    ax.set_ylabel('Number of Books', fontsize=12, fontweight='bold')
    ax.set_title('Books Distribution by Genre', fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.3)
    
    # Add value labels on bars
    for bar, count in zip(bars, counts):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + max(counts) * 0.01,
                str(count), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, "books_by_genre.png")
    return save_figure(fig, filepath)


def plot_transaction_timeline(transactions: List[Dict[str, Any]], output_dir: str = "data/plots") -> Optional[str]:
    """Create line chart showing transaction trends over time"""
    os.makedirs(output_dir, exist_ok=True)
    
    if not transactions:
        return None
    
    # Parse timestamps and group by date
    dates = []
    for t in transactions:
        timestamp = t.get("timestamp", "")
        if timestamp:
            try:
                # Parse ISO format timestamp
                if timestamp.endswith('Z'):
                    timestamp = timestamp[:-1]
                date_str = timestamp.split('T')[0] if 'T' in timestamp else timestamp.split(' ')[0]
                dates.append(date_str)
            except:
                pass
    
    if not dates:
        return None
    
    # Count transactions per date
    from collections import Counter
    date_counts = Counter(dates)
    sorted_dates = sorted(date_counts.items())
    
    if len(sorted_dates) < 2:
        # Not enough data points for a meaningful timeline
        return None
    
    dates_list = [d[0] for d in sorted_dates]
    counts_list = [d[1] for d in sorted_dates]
    
    # Separate issues and returns if possible
    issue_dates = []
    return_dates = []
    issue_counts = Counter()
    return_counts = Counter()
    
    for t in transactions:
        timestamp = t.get("timestamp", "")
        if timestamp:
            try:
                if timestamp.endswith('Z'):
                    timestamp = timestamp[:-1]
                date_str = timestamp.split('T')[0] if 'T' in timestamp else timestamp.split(' ')[0]
                if t.get("type") == "ISSUE":
                    issue_counts[date_str] += 1
                elif t.get("type") == "RETURN":
                    return_counts[date_str] += 1
            except:
                pass
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Plot total transactions
    ax.plot(range(len(dates_list)), counts_list, marker='o', linewidth=2, 
            markersize=6, label='Total Transactions', color='#2E86AB')
    
    # Plot issues and returns if available
    if issue_counts or return_counts:
        all_dates = sorted(set(list(issue_counts.keys()) + list(return_counts.keys())))
        issue_vals = [issue_counts.get(d, 0) for d in all_dates]
        return_vals = [return_counts.get(d, 0) for d in all_dates]
        
        if any(issue_vals):
            ax.plot(range(len(all_dates)), issue_vals, marker='s', linewidth=2, 
                   markersize=5, label='Issues', color='#A23B72', linestyle='--', alpha=0.7)
        if any(return_vals):
            ax.plot(range(len(all_dates)), return_vals, marker='^', linewidth=2, 
                   markersize=5, label='Returns', color='#F18F01', linestyle='--', alpha=0.7)
        
        # Use all_dates for x-axis if we have separate data
        if len(all_dates) > len(dates_list):
            dates_list = all_dates
            ax.set_xticks(range(len(dates_list)))
            ax.set_xticklabels(dates_list, rotation=45, ha='right')
        else:
            ax.set_xticks(range(len(dates_list)))
            ax.set_xticklabels(dates_list, rotation=45, ha='right')
    else:
        ax.set_xticks(range(len(dates_list)))
        ax.set_xticklabels(dates_list, rotation=45, ha='right')
    
    ax.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('Number of Transactions', fontsize=12, fontweight='bold')
    ax.set_title('Transaction Timeline', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, "transaction_timeline.png")
    return save_figure(fig, filepath)


def plot_book_availability(books: List[Dict[str, Any]], output_dir: str = "data/plots") -> Optional[str]:
    """Create stacked bar chart showing available vs issued copies"""
    os.makedirs(output_dir, exist_ok=True)
    
    if not books:
        return None
    
    # Get top 10 books by total copies
    sorted_books = sorted(books, key=lambda b: b.get("total_copies", 0), reverse=True)[:10]
    
    if not sorted_books:
        return None
    
    titles = [b.get("title", "Unknown")[:25] for b in sorted_books]
    available = [b.get("available_copies", 0) for b in sorted_books]
    issued = [b.get("total_copies", 0) - b.get("available_copies", 0) for b in sorted_books]
    
    x = np.arange(len(titles))
    width = 0.6
    
    fig, ax = plt.subplots(figsize=(12, 6))
    bars1 = ax.bar(x, available, width, label='Available', color='#2ECC71')
    bars2 = ax.bar(x, issued, width, bottom=available, label='Issued', color='#E74C3C')
    
    ax.set_ylabel('Number of Copies', fontsize=12, fontweight='bold')
    ax.set_title('Book Availability Status (Top 10 by Total Copies)', fontsize=14, fontweight='bold', pad=20)
    ax.set_xticks(x)
    ax.set_xticklabels(titles, rotation=45, ha='right')
    ax.legend()
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, "book_availability.png")
    return save_figure(fig, filepath)


# Student-specific visualizations

def plot_student_reading_stats(transactions: List[Dict[str, Any]], user_id: str, 
                                output_dir: str = "data/plots") -> Optional[str]:
    """Create pie chart of student's reading statistics"""
    os.makedirs(output_dir, exist_ok=True)
    
    user_transactions = [t for t in transactions if t.get("user_id") == user_id]
    issued = [t for t in user_transactions if t.get("type") == "ISSUE"]
    returned = [t for t in user_transactions if t.get("type") == "RETURN"]
    
    if len(issued) == 0 and len(returned) == 0:
        return None
    
    labels = ['Books Issued', 'Books Returned']
    sizes = [len(issued), len(returned)]
    colors = ['#3498DB', '#E67E22']
    explode = (0.05, 0.05)
    
    fig, ax = plt.subplots(figsize=(8, 8))
    wedges, texts, autotexts = ax.pie(sizes, explode=explode, labels=labels, colors=colors,
                                       autopct='%1.1f%%', shadow=True, startangle=90,
                                       textprops={'fontsize': 12, 'fontweight': 'bold'})
    
    ax.set_title('My Reading Statistics', fontsize=14, fontweight='bold', pad=20)
    
    # Add total count
    total = len(issued) + len(returned)
    ax.text(0, -1.2, f'Total Transactions: {total}', ha='center', fontsize=11,
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, f"student_stats_{user_id}.png")
    return save_figure(fig, filepath)


def plot_student_genre_preference(books: List[Dict[str, Any]], transactions: List[Dict[str, Any]], 
                                   user_id: str, output_dir: str = "data/plots") -> Optional[str]:
    """Create bar chart of student's genre preferences"""
    os.makedirs(output_dir, exist_ok=True)
    
    user_transactions = [t for t in transactions if t.get("user_id") == user_id and t.get("type") == "ISSUE"]
    
    if not user_transactions:
        return None
    
    # Count books by genre
    book_dict = {b.get("id"): b for b in books}
    genre_counts = {}
    
    for t in user_transactions:
        book_id = t.get("book_id")
        book = book_dict.get(book_id)
        if book:
            genre = book.get("genre", "Unknown")
            genre_counts[genre] = genre_counts.get(genre, 0) + 1
    
    if not genre_counts:
        return None
    
    # Sort by count
    sorted_genres = sorted(genre_counts.items(), key=lambda x: x[1], reverse=True)
    genres = [g[0] for g in sorted_genres]
    counts = [g[1] for g in sorted_genres]
    
    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.bar(range(len(genres)), counts, color=sns.color_palette("muted", len(genres)))
    ax.set_xticks(range(len(genres)))
    ax.set_xticklabels(genres, rotation=45, ha='right')
    ax.set_ylabel('Number of Books Issued', fontsize=12, fontweight='bold')
    ax.set_title('My Genre Preferences', fontsize=14, fontweight='bold', pad=20)
    ax.grid(axis='y', alpha=0.3)
    
    # Add value labels
    for bar, count in zip(bars, counts):
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + max(counts) * 0.01,
                str(count), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, f"student_genres_{user_id}.png")
    return save_figure(fig, filepath)


def plot_student_timeline(transactions: List[Dict[str, Any]], user_id: str, 
                          output_dir: str = "data/plots") -> Optional[str]:
    """Create line chart of student's transaction timeline"""
    os.makedirs(output_dir, exist_ok=True)
    
    user_transactions = [t for t in transactions if t.get("user_id") == user_id]
    
    if not user_transactions:
        return None
    
    # Parse and group by date
    from collections import Counter
    issue_counts = Counter()
    return_counts = Counter()
    
    for t in user_transactions:
        timestamp = t.get("timestamp", "")
        if timestamp:
            try:
                if timestamp.endswith('Z'):
                    timestamp = timestamp[:-1]
                date_str = timestamp.split('T')[0] if 'T' in timestamp else timestamp.split(' ')[0]
                if t.get("type") == "ISSUE":
                    issue_counts[date_str] += 1
                elif t.get("type") == "RETURN":
                    return_counts[date_str] += 1
            except:
                pass
    
    if not issue_counts and not return_counts:
        return None
    
    all_dates = sorted(set(list(issue_counts.keys()) + list(return_counts.keys())))
    
    if len(all_dates) < 2:
        return None
    
    issue_vals = [issue_counts.get(d, 0) for d in all_dates]
    return_vals = [return_counts.get(d, 0) for d in all_dates]
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    if any(issue_vals):
        ax.plot(range(len(all_dates)), issue_vals, marker='o', linewidth=2, 
               markersize=6, label='Books Issued', color='#3498DB')
    if any(return_vals):
        ax.plot(range(len(all_dates)), return_vals, marker='s', linewidth=2, 
               markersize=6, label='Books Returned', color='#E67E22')
    
    ax.set_xticks(range(len(all_dates)))
    ax.set_xticklabels(all_dates, rotation=45, ha='right')
    ax.set_xlabel('Date', fontsize=12, fontweight='bold')
    ax.set_ylabel('Number of Transactions', fontsize=12, fontweight='bold')
    ax.set_title('My Reading Timeline', fontsize=14, fontweight='bold', pad=20)
    ax.legend(loc='best')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    filepath = os.path.join(output_dir, f"student_timeline_{user_id}.png")
    return save_figure(fig, filepath)

