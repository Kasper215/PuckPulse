from typing import List
from src.domain.entities.player import Player

class Match:
    def __init__(self, match_id: str, date: str, home_team: str, opponent: str, home_score: int, away_score: int, location: str = ""):
        self.match_id = match_id
        self.home_team = home_team
        self.date = date
        self.opponent = opponent
        self.home_score = home_score
        self.away_score = away_score
        self.location = location
        self.participants: List[Player] = []

    def to_dict(self):
        return {
            "id": self.match_id,
            "home_team": self.home_team,
            "date": self.date,
            "opponent": self.opponent,
            "home_score": self.home_score,
            "away_score": self.away_score,
            "location": self.location,
            "participant_ids": [p.person_id for p in self.participants]
        }

    @staticmethod
    def from_dict(data, players_map):
        m = Match(data["id"], data["date"], data.get("home_team", "Наша команда"), data["opponent"], data["home_score"], data["away_score"], data.get("location", ""))
        for pid in data.get("participant_ids", []):
            if pid in players_map:
                m.participants.append(players_map[pid])
        return m
