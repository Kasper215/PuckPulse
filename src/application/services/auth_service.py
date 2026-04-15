from src.domain.entities.user import User

class AuthService:
    def __init__(self, logger, repo):
        self.logger = logger
        self.repo = repo # JsonHelper used directly here for simplicity
        self.users = []
        self.current_user = None

    def load_users(self, data):
        self.users = [User.from_dict(d) for d in data]

    def login(self, username, password):
        for user in self.users:
            if user.username == username and user.password == password:
                self.current_user = user
                self.logger.log(username, "Logged in")
                return True
        return False

    def register(self, username, password, role="user"):
        if any(u.username == username for u in self.users):
            return None
        new_user = User(username, password, role)
        self.users.append(new_user)
        self.logger.log(username, f"Registered as {role}")
        return new_user
