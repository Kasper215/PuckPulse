from abc import ABC, abstractmethod

class ILogger(ABC):
    @abstractmethod
    def log(self, user: str, message: str):
        pass

    @abstractmethod
    def get_logs(self):
        pass
