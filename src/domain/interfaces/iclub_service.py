from abc import ABC, abstractmethod

class IClubService(ABC):
    @abstractmethod
    def add_item(self, item):
        pass

    @abstractmethod
    def remove_item(self, item_id):
        pass

    @abstractmethod
    def update_item(self, item_id, data):
        pass
