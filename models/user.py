class User:
    def __init__(self, user_id, name, email, password, role="user"):
        self.id = user_id
        self.name = name
        self.email = email
        self.password = password
        self.role = role

    def __str__(self):
        return f"User(id={self.id}, name={self.name}, email={self.email}, role={self.role})"
