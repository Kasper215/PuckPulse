from abc import ABC, abstractmethod

class ClubEntity(ABC):
    def __init__(self, club_id: str):
        self.club_id = club_id

    @abstractmethod
    def get_short_name(self) -> str:
        pass
