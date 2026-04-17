class Question:
    def __init__(self, question_id, category, question, option1, option2, option3, option4, correct_answer):
        self.id = question_id
        self.category = category
        self.question = question
        self.option1 = option1
        self.option2 = option2
        self.option3 = option3
        self.option4 = option4
        self.correct_answer = correct_answer

    def __str__(self):
        return f"Question(id={self.id}, category={self.category}, question={self.question})"
