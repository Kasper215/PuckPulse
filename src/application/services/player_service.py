from src.domain.entities.player import Player
from src.domain.interfaces.iclub_service import IClubService

class PlayerService(IClubService):
    def __init__(self, logger):
        self.logger = logger
        self.players = []

    def add_item(self, item):
        self.players.append(item)

    def remove_item(self, item_id):
        self.players = [p for p in self.players if p.person_id != item_id]

    def update_item(self, item_id, data):
        return self.update_player(item_id, data, "system")

    def set_players(self, players):
        self.players = players

    def add_player(self, player, actor):
        self.players.append(player)
        self.logger.log(actor, f"Added player {player.full_name}")

    def update_player(self, player_id, data, actor):
        for p in self.players:
            if p.person_id == player_id:
                p.full_name = data.get("full_name", p.full_name)
                p.age = data.get("age", p.age)
                p.position = data.get("position", p.position)
                p.number = data.get("number", p.number)
                self.logger.log(actor, f"Updated player {p.full_name}")
                return True
        return False
