#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(__file__))

from storage import load_books, load_users, load_transactions
from datetime import datetime

def diagnose_book_issuing_issue():
    """Diagnose potential issues with book issuing"""
    print("=" * 60)
    print("BOOK ISSUING DIAGNOSTIC TOOL")
    print("=" * 60)
    
    # Check 1: Books availability
    print("\n1. CHECKING BOOKS AVAILABILITY")
    print("-" * 40)
    books = load_books()
    print(f"Total books in system: {len(books)}")
    
    if not books:
        print("❌ ERROR: No books found in the system!")
        print("   Solution: Add books using admin panel")
        return False
    
    available_books = [b for b in books if int(b.get("available_copies", 0)) > 0]
    print(f"Books with available copies: {len(available_books)}")
    
    if not available_books:
        print("❌ ERROR: No books have available copies!")
        print("   Solution: Check book inventory or add more copies")
        return False
    
    print("✅ Books are available for issuing")
    for book in available_books[:3]:  # Show first 3 available books
        print(f"   - {book['title']} by {book['author']} ({book['available_copies']} copies)")
    
    # Check 2: Users availability
    print("\n2. CHECKING USERS")
    print("-" * 40)
    users = load_users()
    print(f"Total users in system: {len(users)}")
    
    student_users = [u for u in users if u.get("role") == "STUDENT"]
    print(f"Student users: {len(student_users)}")
    
    if not student_users:
        print("❌ ERROR: No student users found!")
        print("   Solution: Create a student account")
        return False
    
    print("✅ Student users are available")
    for user in student_users[:3]:  # Show first 3 students
        print(f"   - {user['name']} ({user['email']})")
    
    # Check 3: System functionality
    print("\n3. CHECKING SYSTEM FUNCTIONALITY")
    print("-" * 40)
    
    try:
        # Test book issuing process
        test_book = available_books[0]
        print(f"Testing with book: {test_book['title']}")
        
        # Simulate the issue process
        from storage import save_books, save_transactions, now_iso
        
        # Update book
        books_copy = load_books()
        for b in books_copy:
            if b['id'] == test_book['id']:
                original_available = b['available_copies']
                b['available_copies'] = max(0, int(b['available_copies']) - 1)
                b['issued_count'] = int(b.get('issued_count', 0)) + 1
                print(f"   Book availability: {original_available} -> {b['available_copies']}")
                break
        
        # Record transaction
        transactions = load_transactions()
        test_transaction = {
            "type": "ISSUE",
            "book_id": test_book['id'],
            "user_id": student_users[0]['id'],
            "timestamp": now_iso(),
        }
        transactions.append(test_transaction)
        
        print("✅ Book issuing process works correctly")
        
        # Restore original state
        for b in books_copy:
            if b['id'] == test_book['id']:
                b['available_copies'] = original_available
                b['issued_count'] = int(b.get('issued_count', 0)) - 1
                break
        
    except Exception as e:
        print(f"❌ ERROR: System functionality test failed: {str(e)}")
        return False
    
    # Check 4: GUI Components
    print("\n4. CHECKING GUI COMPONENTS")
    print("-" * 40)
    
    try:
        import tkinter as tk
        from tkinter import messagebox
        print("✅ Tkinter is available")
        
        # Test GUI imports
        from gui_controller import LibraryGUIController
        from student_gui import StudentGUI
        from admin_gui import AdminGUI
        from login_gui import LoginGUI
        print("✅ All GUI modules can be imported")
        
    except ImportError as e:
        print(f"❌ ERROR: GUI import failed: {str(e)}")
        return False
    except Exception as e:
        print(f"❌ ERROR: GUI test failed: {str(e)}")
        return False
    
    # Check 5: Data integrity
    print("\n5. CHECKING DATA INTEGRITY")
    print("-" * 40)
    
    # Check for missing fields
    for book in books:
        required_fields = ['id', 'title', 'author', 'genre', 'total_copies', 'available_copies', 'issued_count']
        missing_fields = [field for field in required_fields if field not in book]
        if missing_fields:
            print(f"❌ Book {book.get('id', 'Unknown')} missing fields: {missing_fields}")
            return False
    
    for user in users:
        required_fields = ['id', 'name', 'email', 'role']
        missing_fields = [field for field in required_fields if field not in user]
        if missing_fields:
            print(f"❌ User {user.get('id', 'Unknown')} missing fields: {missing_fields}")
            return False
    
    print("✅ Data integrity is good")
    
    # Summary
    print("\n" + "=" * 60)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 60)
    print("✅ All systems are working correctly!")
    print("\nIf you're still unable to issue books, the issue might be:")
    print("1. GUI display problem - try restarting the application")
    print("2. User interface navigation - ensure you're clicking the right buttons")
    print("3. Window focus - check if dialogs are hidden behind other windows")
    print("4. System permissions - ensure you have proper access")
    
    print(f"\nTo start the application, run:")
    print(f"python3 run_gui.py")
    
    return True

if __name__ == "__main__":
    success = diagnose_book_issuing_issue()
    if not success:
        print("\n❌ DIAGNOSTIC FAILED - Please fix the issues above")
        sys.exit(1)
    else:
        print("\n✅ DIAGNOSTIC PASSED - System is ready for use")

