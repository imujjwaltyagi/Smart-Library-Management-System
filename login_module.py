from typing import Any, Dict, List, Optional

from storage import (
    generate_id,
    load_users,
    save_users,
    get_user_by_email,
)


class UserType:
    ADMIN = "ADMIN"
    STUDENT = "STUDENT"


def register_user() :
    users = load_users()
    print("\n=== Register ===")
    name = input("Full name: ").strip()
    email = input("Email: ").strip().lower()

    if get_user_by_email(users, email):
        print("Email already registered. Try logging in.")
        return

    role_in = input("Role (1=Admin, 2=Student): ").strip()
    role = UserType.ADMIN if role_in == "1" else UserType.STUDENT

    while True:
        password = input("Password: ").strip()
        confirm = input("Confirm password: ").strip()
        if password == confirm and password:
            break
        print("Passwords do not match or empty. Try again.")

    user = {
        "id": generate_id("usr"),
        "name": name,
        "email": email,
        "password": password,
        "role": role,
    }
    users.append(user)
    save_users(users)
    print(f"User registered as {role}.")


def login_user() -> Optional[Dict[str, Any]]:
    users = load_users()
    print("\n=== Login ===")
    email = input("Email: ").strip().lower()
    password = input("Password: ").strip()

    user = get_user_by_email(users, email)
    if not user:
        print("No account found for that email.")
        return None

    stored = user.get("password", "")
    ok = password == stored
    if not ok:
        print("Incorrect password.")
        return None

    print(f"Welcome, {user.get('name')}!")
    return user
