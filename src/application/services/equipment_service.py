from src.domain.entities.issued_equipment import IssuedEquipment
import datetime

class EquipmentService:
    def __init__(self, logger):
        self.logger = logger
        self.equipment_list = []

    def set_equipment(self, items):
        self.equipment_list = items

    def issue_equipment(self, name, player_id, actor):
        date_str = datetime.datetime.now().strftime("%Y-%m-%d")
        item = IssuedEquipment(name, date_str, player_id)
        self.equipment_list.append(item)
        self.logger.log(actor, f"Issued {name} to player {player_id}")

    def return_equipment(self, name, player_id, actor):
        for i, item in enumerate(self.equipment_list):
            if item.equipment_name == name and item.player_id == player_id:
                self.equipment_list.pop(i)
                self.logger.log(actor, f"Returned {name} from player {player_id}")
                return True
        return False
