from abc import ABC, abstractmethod

class StatsHolder(ABC):
    @abstractmethod
    def get_stats(self) -> dict:
        pass

    @abstractmethod
    def update_stats(self, data: dict):
        pass
