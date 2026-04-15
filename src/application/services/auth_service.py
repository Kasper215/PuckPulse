from src.domain.entities.user import User
from src.domain.interfaces.iauth_service import IAuthService

class AuthService(IAuthService):
    def __init__(self, logger, json_helper):
        self.logger = logger
        self.json_helper = json_helper
        self.users = []
        self.current_user = None

    def logout(self):
        self.current_user = None
        self.logger.log("system", "User logged out")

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
