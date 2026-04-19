from typing import List
from domain.entities.player import Player
from domain.entities.coach import Coach
from domain.entities.match import Match
from domain.entities.issued_equipment import IssuedEquipment
from domain.entities.user import User
from domain.entities.warehouse_item import WarehouseItem

class HockeyClub:
    def __init__(self):
        self.players: List[Player] = []
        self.coaches: List[Coach] = []
        self.matches: List[Match] = []
        self.equipment: List[IssuedEquipment] = []
        self.users: List[User] = []
        self.warehouse: List[WarehouseItem] = []
