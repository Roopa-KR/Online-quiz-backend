from abc import ABC, abstractmethod
import random

from db.db_connection import DatabaseConnection
from models.question import Question
from utils.io import prompt_non_empty, prompt_text, print_table_rows
from utils.validators import validate_id


class AbstractQuestionService(ABC):
    @abstractmethod
    def add_question(self):
        pass

    @abstractmethod
    def update_question(self):
        pass

    @abstractmethod
    def delete_question(self):
        pass

    @abstractmethod
    def list_questions(self):
        pass

    @abstractmethod
    def list_questions_by_category(self, category=None):
        pass

    @abstractmethod
    def get_random_questions(self, category, limit=10):
        pass


class QuestionService(AbstractQuestionService):
    def __init__(self):
        self.connection = DatabaseConnection().get_connection()
        self.categories = ["Python", "SQL", "Excel", "HTML", "Machine Learning", "Statistics"]

    def add_question(self):
        print("Add a new question")
        category = self._prompt_category()
        question_text = prompt_non_empty("Enter question: ")
        option1 = prompt_non_empty("Option A: ")
        option2 = prompt_non_empty("Option B: ")
        option3 = prompt_non_empty("Option C: ")
        option4 = prompt_non_empty("Option D: ")
        correct_answer = self._prompt_answer()

        cursor = self.connection.cursor()
        cursor.execute(
            """
            INSERT INTO questions (category, question, option1, option2, option3, option4, correct_answer)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (category, question_text, option1, option2, option3, option4, correct_answer),
        )
        self.connection.commit()
        print("Question added successfully.")

    def update_question(self):
        question_id = validate_id(prompt_text("Enter question ID to update: "), "question ID")
        if not question_id:
            return

        question = self.get_question_by_id(question_id)
        if not question:
            print("Question not found.")
            return

        print(f"Current question: {question.question}")
        category = self._prompt_category(default=question.category)
        question_text = prompt_text("Enter new question text (leave blank to keep current): ") or question.question
        option1 = prompt_text("Enter option A (leave blank to keep current): ") or question.option1
        option2 = prompt_text("Enter option B (leave blank to keep current): ") or question.option2
        option3 = prompt_text("Enter option C (leave blank to keep current): ") or question.option3
        option4 = prompt_text("Enter option D (leave blank to keep current): ") or question.option4
        correct_answer = (prompt_text("Enter correct answer A/B/C/D (leave blank to keep current): ").upper() or question.correct_answer)
        if correct_answer not in {"A", "B", "C", "D"}:
            print("Invalid answer. Update cancelled.")
            return

        cursor = self.connection.cursor()
        cursor.execute(
            "UPDATE questions SET category = ?, question = ?, option1 = ?, option2 = ?, option3 = ?, option4 = ?, correct_answer = ? WHERE id = ?",
            (category, question_text, option1, option2, option3, option4, correct_answer, question_id),
        )
        self.connection.commit()
        print("Question updated successfully.")

    def delete_question(self):
        self._show_questions_for_delete()
        question_id = validate_id(prompt_text("Enter question ID to delete: "), "question ID")
        if not question_id:
            return

        cursor = self.connection.cursor()
        cursor.execute("SELECT id FROM questions WHERE id = ?", (question_id,))
        if not cursor.fetchone():
            print("Question not found.")
            return

        cursor.execute("DELETE FROM questions WHERE id = ?", (question_id,))
        self.connection.commit()
        print("Question deleted successfully.")

    def _show_questions_for_delete(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT id, category, question FROM questions ORDER BY category, id")
        rows = cursor.fetchall()

        if not rows:
            print("No questions available to delete.")
            return

        print("Questions by category:")
        current_category = None
        for row in rows:
            if row["category"] != current_category:
                current_category = row["category"]
                print(f"\n{current_category}:")
            print(f"  ID {row['id']}: {row['question']}")
        print()

    def list_questions(self):
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM questions ORDER BY category, id")
        rows = cursor.fetchall()
        print_table_rows(rows)

    def list_questions_by_category(self, category=None):
        if category is None:
            category = self._prompt_category()

        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM questions WHERE category = ? ORDER BY id", (category,))
        rows = cursor.fetchall()
        print_table_rows(rows)

    def get_random_questions(self, category, limit=10):
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM questions WHERE category = ?", (category,))
        rows = cursor.fetchall()
        questions = [self._row_to_question(row) for row in rows]
        if len(questions) < limit:
            raise ValueError(f"Not enough questions in category {category}. Add at least {limit} questions.")
        return random.sample(questions, limit)
    
    def _row_to_question(self, row):
        """Convert database row to Question object."""
        return Question(row["id"], row["category"], row["question"], row["option1"], row["option2"], row["option3"], row["option4"], row["correct_answer"])

    def get_question_by_id(self, question_id):
        cursor = self.connection.cursor()
        cursor.execute("SELECT * FROM questions WHERE id = ?", (question_id,))
        row = cursor.fetchone()
        return self._row_to_question(row) if row else None

    def _prompt_category(self, default=None):
        while True:
            print("Available categories:")
            for index, category in enumerate(self.categories, start=1):
                print(f"{index}. {category}")
            add_option = len(self.categories) + 1
            print(f"{add_option}. Add New Category")
            if default:
                print(f"Press Enter to keep current category: {default}")

            choice = prompt_text("Choose category number: ")
            if choice == "" and default:
                return default
            if choice.isdigit():
                selected = int(choice)
                if 1 <= selected <= len(self.categories):
                    return self.categories[selected - 1]
                if selected == add_option:
                    new_category = prompt_non_empty("Enter new category name: ")
                    if any(existing.lower() == new_category.lower() for existing in self.categories):
                        print("Category already exists. Select it from the list.")
                        continue
                    self.categories.append(new_category)
                    print(f"Category '{new_category}' added.")
                    return new_category
            print("Invalid category choice. Try again.")

    def _prompt_answer(self):
        while True:
            answer = prompt_text("Correct answer (A/B/C/D): ").upper()
            if answer in {"A", "B", "C", "D"}:
                return answer
            print("Invalid answer. Please choose A, B, C, or D.")
