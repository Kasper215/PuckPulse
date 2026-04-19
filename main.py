import sys
import os

# Добавляем src в путь поиска модулей
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from domain.entities.hockey_club import HockeyClub
from domain.entities.player import Player
from domain.entities.coach import Coach
from domain.entities.match import Match
from domain.entities.issued_equipment import IssuedEquipment
from domain.entities.user import User
from domain.entities.warehouse_item import WarehouseItem

from application.services.auth_service import AuthService
from application.services.file_logger import FileLogger
from application.services.player_service import PlayerService
from application.services.equipment_service import EquipmentService

from infrastructure.file_system.json_helper import JsonHelper

from presentation.windows.login_window import LoginWindow
from presentation.windows.admin_window import AdminWindow
from presentation.windows.user_window import UserWindow

from utils.resource_helper import resource_path

class Application:
    def __init__(self):
        # Храним данные в папке пользователя, чтобы не было ошибок доступа
        self.data_dir = os.path.join(os.environ.get('APPDATA', os.path.expanduser('~')), "PuckPulse")

        self.club = HockeyClub()
        
        # Ensure data dir exists locally for saving
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
            # If bundled, copy default data from internal storage to local folder
            internal_data = resource_path("data")
            if os.path.exists(internal_data) and os.path.abspath(internal_data) != os.path.abspath(self.data_dir):
                import shutil
                for item in os.listdir(internal_data):
                    s = os.path.join(internal_data, item)
                    d = os.path.join(self.data_dir, item)
                    if os.path.isfile(s):
                        shutil.copy2(s, d)

        self.logger = FileLogger(os.path.join(self.data_dir, "app.log"))
        
        self.auth_service = AuthService(self.logger, JsonHelper)
        self.player_service = PlayerService(self.logger)
        self.equipment_service = EquipmentService(self.logger)
        
        self.load_data()

    def load_data(self):
        # Загрузка пользователей
        users_data = JsonHelper.load(os.path.join(self.data_dir, "users.json"))
        if not users_data:
            # Первый запуск: создаем админа по умолчанию
            admin = User("admin", "admin", "admin")
            self.auth_service.users = [admin]
            JsonHelper.save(os.path.join(self.data_dir, "users.json"), [admin.to_dict()])
        else:
            self.auth_service.load_users(users_data)

        # Загрузка игроков
        players_data = JsonHelper.load(os.path.join(self.data_dir, "players.json"))
        if not players_data:
            # Демо-данные на русском
            p1 = Player("1", "Иван Иванов", 20, "Нападающий", 10)
            p2 = Player("2", "Сергей Петров", 22, "Вратарь", 1)
            self.club.players = [p1, p2]
        else:
            self.club.players = [Player.from_dict(d) for d in players_data]
        self.player_service.set_players(self.club.players)

        # Загрузка экипировки
        equip_data = JsonHelper.load(os.path.join(self.data_dir, "issued_equipment.json"))
        self.club.equipment = [IssuedEquipment.from_dict(d) for d in equip_data]
        self.equipment_service.set_equipment(self.club.equipment)

        # Загрузка тренеров
        coaches_data = JsonHelper.load(os.path.join(self.data_dir, "coaches.json"))
        self.club.coaches = [Coach.from_dict(d) for d in coaches_data]

        # Загрузка матчей
        matches_data = JsonHelper.load(os.path.join(self.data_dir, "matches.json"))
        # Need map of players for Match.from_dict
        players_map = {p.person_id: p for p in self.club.players}
        self.club.matches = [Match.from_dict(d, players_map) for d in matches_data]

        # Загрузка склада
        warehouse_data = JsonHelper.load(os.path.join(self.data_dir, "warehouse.json"))
        if not warehouse_data:
            # Демо-данные для склада
            items = [
                WarehouseItem("Коньки Bauer", 10),
                WarehouseItem("Клюшка Warrior", 20),
                WarehouseItem("Шлем CCM", 5),
                WarehouseItem("Нагрудник", 15)
            ]
            self.club.warehouse = items
        else:
            self.club.warehouse = [WarehouseItem.from_dict(d) for d in warehouse_data]

    def save_data(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
        JsonHelper.save(os.path.join(self.data_dir, "users.json"), [u.to_dict() for u in self.auth_service.users])
        JsonHelper.save(os.path.join(self.data_dir, "players.json"), [p.to_dict() for p in self.club.players])
        JsonHelper.save(os.path.join(self.data_dir, "issued_equipment.json"), [e.to_dict() for e in self.club.equipment])
        JsonHelper.save(os.path.join(self.data_dir, "coaches.json"), [c.to_dict() for c in self.club.coaches])
        JsonHelper.save(os.path.join(self.data_dir, "matches.json"), [m.to_dict() for m in self.club.matches])
        JsonHelper.save(os.path.join(self.data_dir, "warehouse.json"), [i.to_dict() for i in self.club.warehouse])
        print("Данные успешно сохранены.")
        from tkinter import messagebox
        messagebox.showinfo("Сохранение", "Все данные успешно сохранены в JSON файлы.")

    def start(self):
        self.show_login()

    def show_login(self):
        login_win = LoginWindow(self.auth_service, self.on_login_success, club=self.club)
        login_win.run()

    def on_login_success(self, user):
        if user.role == "admin":
            admin_win = AdminWindow(self.club, self.logger, self.show_login, self.save_data)
            admin_win.run()
        else:
            user_win = UserWindow(self.club, user, self.show_login)
            user_win.run()

def main():
    app = Application()
    app.start()

if __name__ == "__main__":
    main()

