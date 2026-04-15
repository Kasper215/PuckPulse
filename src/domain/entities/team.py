from typing import List
from src.domain.entities.club_entity import ClubEntity
from src.domain.entities.player import Player
from src.domain.entities.coach import Coach

class Team(ClubEntity):
    def __init__(self, club_id: str, name: str, head_coach: Coach = None):
        super().__init__(club_id)
        self.name = name
        self.players: List[Player] = []
        self.head_coach = head_coach

    def get_short_name(self) -> str:
        return self.name[:3].upper()

    def to_dict(self):
        return {
            "id": self.club_id,
            "name": self.name,
            "head_coach_id": self.head_coach.person_id if self.head_coach else None,
            "player_ids": [p.person_id for p in self.players]
        }
