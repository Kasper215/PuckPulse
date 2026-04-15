class WarehouseItem:
    def __init__(self, name: str, quantity: int):
        self.name = name
        self.quantity = quantity

    def to_dict(self):
        return {
            "name": self.name,
            "quantity": self.quantity
        }

    @staticmethod
    def from_dict(data):
        return WarehouseItem(data["name"], data["quantity"])
