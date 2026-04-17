from db.db_connection import DatabaseConnection
from utils.io import print_table_rows


FALLBACK_RESULT_CATEGORY = "General"


class ResultService:
    def __init__(self):
        self.connection = DatabaseConnection().get_connection()

    def save_result(self, user_id, category, score):
        normalized_category = (category or "").strip() or FALLBACK_RESULT_CATEGORY
        cursor = self.connection.cursor()
        cursor.execute(
            "INSERT INTO results (user_id, category, score, date) VALUES (?, ?, ?, datetime('now', 'localtime'))",
            (user_id, normalized_category, score),
        )
        self.connection.commit()

    def view_user_scores(self, user_id):
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT category, score, date FROM results WHERE user_id = ? ORDER BY date DESC",
            (user_id,),
        )
        rows = cursor.fetchall()

        if not rows:
            print("No quizzes attended yet.")
            return

        print_table_rows(rows)
