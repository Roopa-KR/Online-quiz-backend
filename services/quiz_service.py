from services.question_service import QuestionService
from services.result_service import ResultService
from utils.io import prompt_text, print_banner, print_line


def _feedback_message(score):
    if score >= 9:
        return "Excellent 🎉"
    if score >= 7:
        return "Good 👍"
    if score >= 5:
        return "Average 🙂"
    return "Needs Improvement 📚"


class Quiz:
    def __init__(self, user, category, questions):
        self.user = user
        self.category = category
        self.questions = questions
        self.answers = {}
        self.score = 0
        self.skipped = 0

    def __str__(self):
        return f"Quiz(user={self.user.name}, category={self.category}, score={self.score})"


class QuizService:
    def __init__(self):
        self.question_service = QuestionService()
        self.result_service = ResultService()

    def start_quiz(self, user):
        print("Choose a subject for your quiz")
        category = self.question_service._prompt_category()

        try:
            questions = self.question_service.get_random_questions(category, 10)
        except ValueError as error:
            print(error)
            input("Press Enter to continue...")
            return

        quiz = Quiz(user, category, questions)

        print_banner(f"{category} Quiz")
        print("Answer with A, B, C, or D. Type S to skip a question.")
        print_line()

        for index, question in enumerate(quiz.questions, start=1):
            print(f"Question {index}/10")
            print(question.question)
            print(f"A. {question.option1}")
            print(f"B. {question.option2}")
            print(f"C. {question.option3}")
            print(f"D. {question.option4}")

            while True:
                answer = prompt_text("Your answer (A/B/C/D or S to skip): ").upper()
                if answer in {"A", "B", "C", "D"}:
                    quiz.answers[question.id] = answer
                    if answer == question.correct_answer:
                        quiz.score += 1
                    break
                if answer == "S":
                    quiz.answers[question.id] = "SKIPPED"
                    quiz.skipped += 1
                    break
                print("Invalid input. Please enter A, B, C, D, or S.")

            print_line()

        correct = quiz.score
        wrong = 10 - correct
        feedback = _feedback_message(correct)

        print_banner("Quiz Result")
        print(f"Name: {user.name}")
        print(f"Subject: {category}")
        print(f"Score out of 10: {quiz.score}")
        print(f"Correct answers: {correct}")
        print(f"Wrong answers: {wrong}")
        print(f"Skipped questions: {quiz.skipped}")
        print(f"Feedback: {feedback}")
        print_line()

        self.result_service.save_result(user.id, category, quiz.score)
        input("Press Enter to continue...")
