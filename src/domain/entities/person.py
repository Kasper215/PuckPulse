from abc import ABC, abstractmethod

class Person(ABC):
    def __init__(self, person_id: str, full_name: str, age: int):
        self.person_id = person_id
        self.full_name = full_name
        self.age = age

    @abstractmethod
    def get_info(self) -> str:
        pass
