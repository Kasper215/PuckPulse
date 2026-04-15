from src.infrastructure.file_system.json_helper import JsonHelper
from src.domain.entities.player import Player

class JsonPlayerRepository:
    def __init__(self, file_path):
        self.file_path = file_path

    def get_all(self):
        data = JsonHelper.load(self.file_path)
        return [Player.from_dict(d) for d in data]

    def save_all(self, players):
        JsonHelper.save(self.file_path, [p.to_dict() for p in players])
