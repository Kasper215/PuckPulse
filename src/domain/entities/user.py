class User:
    def __init__(self, username, password, role):
        self.username = username
        self.password = password
        self.role = role # admin, user

    def to_dict(self):
        return {
            "username": self.username,
            "password": self.password,
            "role": self.role
        }

    @staticmethod
    def from_dict(data):
        return User(data["username"], data["password"], data["role"])
