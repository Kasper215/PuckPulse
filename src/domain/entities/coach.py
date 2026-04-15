from src.domain.entities.person import Person

class Coach(Person):
    def __init__(self, person_id: str, full_name: str, age: int, qualification: str, experience_years: int, phone: str):
        super().__init__(person_id, full_name, age)
        self.qualification = qualification
        self.experience_years = experience_years
        self.phone = phone
        self.team = None

    def get_info(self) -> str:
        return f"Coach: {self.full_name}, Qualification: {self.qualification}"

    def to_dict(self):
        return {
            "id": self.person_id,
            "full_name": self.full_name,
            "age": self.age,
            "qualification": self.qualification,
            "experience_years": self.experience_years,
            "phone": self.phone
        }

    @staticmethod
    def from_dict(data):
        return Coach(data["id"], data["full_name"], data["age"], data["qualification"], data["experience_years"], data["phone"])
