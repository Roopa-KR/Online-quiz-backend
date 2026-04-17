from db.db_connection import DatabaseConnection
from models.admin import Admin
from models.user import User
from utils.io import prompt_non_empty
from services.security import hash_password, verify_password
from utils.validators import validate_email_text, validate_password_strength, password_constraints_text

class AuthService:
    def __init__(self):
        self.connection = DatabaseConnection().get_connection()

    def register_user(self):
        print("Register a new user account")
        name = prompt_non_empty("Enter your name: ")
        email = self._prompt_unique_email()
        print(password_constraints_text())

        while True:
            password = prompt_non_empty("Enter your password: ")
            is_valid, message = validate_password_strength(password)
            if is_valid:
                break
            print(message)

        password_hash = hash_password(password)

        try:
            cursor = self.connection.cursor()
            cursor.execute(
                "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                (name, email, password_hash, "user"),
            )
            self.connection.commit()
            print("Registration successful.")
        except Exception as error:
            print(f"Registration failed: {error}")

    def login_user(self):
        return self._login_with_role("user")

    def login_admin(self):
        email = prompt_non_empty("Enter admin email: ")
        password = prompt_non_empty("Enter admin password: ")

        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE email = ? AND role = 'admin'",
            (email,),
        )
        row = cursor.fetchone()

        if row and verify_password(row["password"], password):
            admin = Admin(row["id"], row["name"], row["email"], row["password"])
            print("Admin login successful.")
            return admin

        print("Invalid admin credentials.")
        return None

    def _login_with_role(self, role):
        email = prompt_non_empty("Enter email: ")
        password = prompt_non_empty("Enter password: ")

        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE email = ? AND role = ?",
            (email, role),
        )
        row = cursor.fetchone()

        if row and verify_password(row["password"], password):
            user = User(row["id"], row["name"], row["email"], row["password"], row["role"])
            print("Login successful.")
            return user

        print("Invalid login credentials.")
        return None

    def _prompt_unique_email(self):
        while True:
            email = prompt_non_empty("Enter your email: ")
            if not validate_email_text(email):
                print("Please enter a valid email address.")
                continue

            cursor = self.connection.cursor()
            cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
            if cursor.fetchone():
                print("Email already exists. Try another one.")
                continue

            return email
