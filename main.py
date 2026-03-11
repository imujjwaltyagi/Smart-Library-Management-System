
from storage import ensure_storage
from login_module import register_user, login_user, UserType
from admin_module import admin_menu
from student_module import student_menu

def main():
    ensure_storage()
    while True:
        print("\n=== Smart Library Management System ===")
        print("1. Register")
        print("2. Login")
        print("3. Exit")
        choice = input("Choose: ").strip()
        match choice:
            case "1":
                register_user()
            case "2":
                user = login_user()
                if user:
                    if user['role'] == UserType.ADMIN:
                        admin_menu(user)
                    else:
                        student_menu(user)
            case "3":
                print("Exiting. Goodbye.")
                break
            case _:
                print("Invalid option. Try again.")

if __name__ == '__main__':
    main()
