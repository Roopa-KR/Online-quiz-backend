import csv
from datetime import datetime
from pathlib import Path

from db.db_connection import DatabaseConnection
from services.question_service import QuestionService
from utils.io import prompt_text, print_banner, print_line, print_table_rows
from services.security import hash_password
from utils.validators import validate_id, validate_password_strength, password_constraints_text


class AdminService:
    def __init__(self):
        self.connection = DatabaseConnection().get_connection()
        self.question_service = QuestionService()

    def manage_users_menu(self):
        while True:
            print_banner("Manage Users")
            print("1. View All Users")
            print("2. Delete User")
            print("3. Update User Details")
            print("4. Export Users to CSV")
            print("5. Back")
            print_line()

            choice = prompt_text("Enter your choice: ")
            if choice == "1":
                self.view_all_users()
            elif choice == "2":
                self.delete_user()
            elif choice == "3":
                self.update_user_details()
            elif choice == "4":
                self.export_users_to_csv()
            elif choice == "5":
                break
            else:
                print("Invalid choice. Please try again.")

    def manage_questions_menu(self):
        while True:
            print_banner("Manage Questions")
            print("1. Add Question")
            print("2. Update Question")
            print("3. Delete Question")
            print("4. View All Questions")
            print("5. View Questions by Category")
            print("6. Back")
            print_line()

            choice = prompt_text("Enter your choice: ")
            if choice == "1":
                self.question_service.add_question()
            elif choice == "2":
                self.question_service.update_question()
            elif choice == "3":
                self.question_service.delete_question()
            elif choice == "4":
                self.question_service.list_questions()
            elif choice == "5":
                self.question_service.list_questions_by_category()
            elif choice == "6":
                break
            else:
                print("Invalid choice. Please try again.")

    def view_all_users(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT id, name, email, role FROM users ORDER BY id")
        rows = cursor.fetchall()
        print_table_rows(rows)

    def export_users_to_csv(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT id, name, email, role FROM users ORDER BY id")
        rows = cursor.fetchall()

        if not rows:
            print("No users found to export.")
            return

        export_dir = Path(__file__).resolve().parent.parent / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = export_dir / f"users_{timestamp}.csv"

        with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["id", "name", "email", "role"])
            for row in rows:
                writer.writerow([row["id"], row["name"], row["email"], row["role"]])

        print(f"Users exported successfully: {output_path}")

    def delete_user(self):
        user_id = validate_id(prompt_text("Enter user ID to delete: "), "user ID")
        if not user_id:
            return

        cursor = self.connection.cursor()
        cursor.execute("SELECT id FROM users WHERE id = ? AND role = 'user'", (user_id,))
        if not cursor.fetchone():
            print("User not found.")
            return

        cursor.execute("DELETE FROM users WHERE id = ? AND role = 'user'", (user_id,))
        self.connection.commit()
        print("User deleted successfully.")

    def update_user_details(self):
        user_id = validate_id(prompt_text("Enter user ID to update: "), "user ID")
        if not user_id:
            return

        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if not row:
            print("User not found.")
            return

        name = prompt_text("Enter new name (leave blank to keep current): ") or row["name"]
        email = prompt_text("Enter new email (leave blank to keep current): ") or row["email"]
        print(password_constraints_text())
        print("Leave password blank to keep current.")
        password_input = prompt_text("Enter new password (leave blank to keep current): ")

        while password_input:
            is_valid, message = validate_password_strength(password_input)
            if is_valid:
                break
            print(message)
            password_input = prompt_text("Enter new password (leave blank to keep current): ")

        password = hash_password(password_input) if password_input else row["password"]

        cursor.execute("SELECT id FROM users WHERE email = ? AND id != ?", (email, user_id))
        if cursor.fetchone():
            print("Email already exists. Update cancelled.")
            return

        cursor.execute(
            "UPDATE users SET name = ?, email = ?, password = ? WHERE id = ?",
            (name, email, password, user_id),
        )
        self.connection.commit()
        print("User updated successfully.")

    def request_account_deletion(self, user):
        cursor = self.connection.cursor()
        cursor.execute(
            "INSERT INTO deletion_requests (user_id, reason, status, created_at) VALUES (?, ?, 'Pending', datetime('now', 'localtime'))",
            (user.id, "User requested account deletion"),
        )
        self.connection.commit()
        print("Your deletion request has been sent to the admin.")

    def view_deletion_requests(self):
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT dr.id, dr.user_id, u.name, u.email, dr.reason, dr.status, dr.created_at FROM deletion_requests dr JOIN users u ON u.id = dr.user_id ORDER BY dr.id DESC"
        )
        rows = cursor.fetchall()
        print_table_rows(rows)

        choice = prompt_text("Enter request ID to approve and delete user, or press Enter to go back: ")
        if not choice:
            return

        request_id = validate_id(choice, "request ID")
        if not request_id:
            return

        cursor.execute("SELECT user_id FROM deletion_requests WHERE id = ? AND status = 'Pending'", (request_id,))
        row = cursor.fetchone()
        if not row:
            print("Request not found or already processed.")
            return

        cursor.execute("DELETE FROM users WHERE id = ? AND role = 'user'", (row["user_id"],))
        cursor.execute("UPDATE deletion_requests SET status = 'Approved' WHERE id = ?", (request_id,))
        self.connection.commit()
        print("Deletion request approved and user removed.")
