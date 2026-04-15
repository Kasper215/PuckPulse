from src.domain.entities.person import Person
from src.domain.entities.stats_holder import StatsHolder

class Player(Person, StatsHolder):
    def __init__(self, person_id: str, full_name: str, age: int, position: str, number: int, goals: int = 0, assists: int = 0, penalty_minutes: int = 0, contract_end: str = "2025-01-01", is_disqualified: bool = False):
        super().__init__(person_id, full_name, age)
        self.position = position
        self.number = number
        self.goals = goals
        self.assists = assists
        self.penalty_minutes = penalty_minutes
        self.contract_end = contract_end
        self.is_disqualified = is_disqualified

    def get_info(self) -> str:
        return f"Player: {self.full_name} (#{self.number}), Position: {self.position}"

    def get_stats(self) -> dict:
        return {
            "goals": self.goals,
            "assists": self.assists,
            "penalty_minutes": self.penalty_minutes,
            "points": self.goals + self.assists
        }

    def update_stats(self, data: dict):
        self.goals = data.get("goals", self.goals)
        self.assists = data.get("assists", self.assists)
        self.penalty_minutes = data.get("penalty_minutes", self.penalty_minutes)

    def to_dict(self):
        return {
            "id": self.person_id,
            "full_name": self.full_name,
            "age": self.age,
            "position": self.position,
            "number": self.number,
            "goals": self.goals,
            "assists": self.assists,
            "penalty_minutes": self.penalty_minutes,
            "contract_end": self.contract_end,
            "is_disqualified": self.is_disqualified
        }

    @staticmethod
    def from_dict(data):
        return Player(
            data["id"], 
            data["full_name"], 
            data["age"], 
            data["position"], 
            data["number"],
            data.get("goals", 0),
            data.get("assists", 0),
            data.get("penalty_minutes", 0),
            data.get("contract_end", "2025-01-01"),
            data.get("is_disqualified", False)
        )

