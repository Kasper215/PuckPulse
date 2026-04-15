from src.domain.entities.player import Player

class PlayerService:
    def __init__(self, logger):
        self.logger = logger
        self.players = []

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
