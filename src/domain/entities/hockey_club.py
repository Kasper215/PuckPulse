from typing import List
from src.domain.entities.player import Player
from src.domain.entities.coach import Coach
from src.domain.entities.match import Match
from src.domain.entities.issued_equipment import IssuedEquipment
from src.domain.entities.user import User
from src.domain.entities.warehouse_item import WarehouseItem

class HockeyClub:
    def __init__(self):
        self.players: List[Player] = []
        self.coaches: List[Coach] = []
        self.matches: List[Match] = []
        self.equipment: List[IssuedEquipment] = []
        self.users: List[User] = []
        self.warehouse: List[WarehouseItem] = []
