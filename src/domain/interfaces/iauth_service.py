from abc import ABC, abstractmethod

class IAuthService(ABC):
    @abstractmethod
    def login(self, username, password):
        pass

    @abstractmethod
    def register(self, username, password, role):
        pass

    @abstractmethod
    def logout(self):
        pass
