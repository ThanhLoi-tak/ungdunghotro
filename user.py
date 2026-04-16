import json

class User:
    def __init__(self, name, age, gender, weight, height, diabetes_type):
        self.name = name
        self.age = age
        self.gender = gender
        self.weight = weight
        self.height = height
        self.diabetes_type = diabetes_type
        self.bmi = self.calculate_bmi()

    def calculate_bmi(self):
        return round(self.weight / ((self.height / 100) ** 2), 2)

    def bmi_status(self):
        if self.bmi < 18.5:
            return "Thiếu cân"
        elif self.bmi < 25:
            return "Bình thường"
        elif self.bmi < 30:
            return "Thừa cân"
        else:
            return "Béo phì"

    def save_to_file(self, filename="user_data.json"):
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(self.__dict__, f, ensure_ascii=False, indent=4)

    @staticmethod
    def load_from_file(filename="user_data.json"):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                return User(**data)
        except FileNotFoundError:
            return None
