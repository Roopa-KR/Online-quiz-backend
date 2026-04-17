from db.database import initialize_database
from services.auth_service import AuthService
from services.admin_service import AdminService
from services.quiz_service import QuizService
from utils.io import clear_screen, print_banner, print_line, prompt_text


class ExHubApp:
    def __init__(self):
        self.auth_service = None
        self.admin_service = None
        self.quiz_service = None

    def run(self):
        initialize_database()
        self.auth_service = AuthService()
        self.admin_service = AdminService()
        self.quiz_service = QuizService()
        while True:
            clear_screen()
            print_banner(" Welcome to ExHub!")
            print("1. Register")
            print("2. User Login")
            print("3. Admin Login")
            print("4. Exit")
            print_line()

            choice = prompt_text("Enter your choice: ")

            if choice == "1":
                self.register_user()
            elif choice == "2":
                self.user_login()
            elif choice == "3":
                self.admin_login()
            elif choice == "4":
                print("Thank you for using ExHub. Goodbye!")
                break
            else:
                print("Invalid menu choice. Please try again.")
                input("Press Enter to continue...")

    def register_user(self):
        clear_screen()
        print_banner("User Registration")
        self.auth_service.register_user()
        input("Press Enter to continue...")

    def user_login(self):
        clear_screen()
        print_banner("User Login")
        user = self.auth_service.login_user()
        if user:
            self.user_menu(user)
        input("Press Enter to continue...")

    def admin_login(self):
        clear_screen()
        print_banner("Admin Login")
        admin = self.auth_service.login_admin()
        if admin:
            self.admin_menu(admin)
        input("Press Enter to continue...")

    def user_menu(self, user):
        while True:
            clear_screen()
            print_banner(f"Welcome {user.name}")
            print("1. Start Quiz")
            print("2. View Score")
            print("3. Request Account Deletion")
            print("4. Logout")
            print_line()

            choice = prompt_text("Enter your choice: ")

            if choice == "1":
                self.quiz_service.start_quiz(user)
            elif choice == "2":
                self.quiz_service.result_service.view_user_scores(user.id)
                input("Press Enter to continue...")
            elif choice == "3":
                self.admin_service.request_account_deletion(user)
            elif choice == "4":
                break
            else:
                print("Invalid choice. Please try again.")
                input("Press Enter to continue...")

    def admin_menu(self, admin):
        while True:
            clear_screen()
            print_banner(f"Admin Panel - {admin.name}")
            print("1. Manage Users")
            print("2. Manage Questions")
            print("3. View Deletion Requests")
            print("4. Logout")
            print_line()

            choice = prompt_text("Enter your choice: ")

            if choice == "1":
                self.admin_service.manage_users_menu()
            elif choice == "2":
                self.admin_service.manage_questions_menu()
            elif choice == "3":
                self.admin_service.view_deletion_requests()
            elif choice == "4":
                break
            else:
                print("Invalid choice. Please try again.")
                input("Press Enter to continue...")


if __name__ == "__main__":
    try:
        ExHubApp().run()
    except KeyboardInterrupt:
        print("\nInterrupted by user. Exiting ExHub. Goodbye!")
    finally:
        print_line()
        print("Application closed.")