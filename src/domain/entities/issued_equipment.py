class IssuedEquipment:
    def __init__(self, equipment_name: str, issue_date: str, player_id: str):
        self.equipment_name = equipment_name
        self.issue_date = issue_date
        self.player_id = player_id

    def to_dict(self):
        return {
            "equipment_name": self.equipment_name,
            "issue_date": self.issue_date,
            "player_id": self.player_id
        }

    @staticmethod
    def from_dict(data):
        # We handle both old (date only) and new (with time) formats
        return IssuedEquipment(data["equipment_name"], data["issue_date"], data["player_id"])
