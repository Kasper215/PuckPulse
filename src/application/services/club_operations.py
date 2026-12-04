from datetime import datetime
from hashlib import scrypt
from hmac import compare_digest
from secrets import token_bytes

from sqlalchemy import select, text
from sqlalchemy.exc import DBAPIError
from src.infrastructure.database.models import EquipmentIssue, User, WarehouseItem


class ClubOperations:
    def __init__(self, sessions):
        self.sessions = sessions

    @staticmethod
    def digest(password, salt):
        return scrypt(password.encode(), salt=salt, n=16384, r=8, p=1).hex()

    def has_administrator(self):
        with self.sessions() as session:
            return session.scalar(select(User.username).where(User.role == "admin").limit(1)) is not None

    def register(self, username, password, role="coach"):
        username = username.strip()
        if not 1 <= len(username) <= 80 or not 8 <= len(password) <= 128:
            raise ValueError("Введите логин и пароль длиной от 8 до 128 символов.")
        if role not in {"admin", "coach", "observer"}:
            raise ValueError("Неизвестная роль.")
        salt = token_bytes(16)
        with self.sessions.begin() as session:
            if session.get(User, username):
                raise ValueError("Этот логин уже занят.")
            session.add(User(username=username, role=role,
                             password_hash=f"{salt.hex()}:{self.digest(password, salt)}"))

    def register_from_login(self, username, password, role, approver="", approver_password=""):
        if role == "admin" and self.has_administrator():
            if self.authenticate(approver, approver_password) != "admin":
                raise ValueError("Для создания администратора подтвердите права действующего администратора.")
        self.register(username, password, role)

    def authenticate(self, username, password):
        if not 1 <= len(password) <= 128:
            return None
        with self.sessions() as session:
            account = session.get(User, username.strip())
            if account is not None:
                salt, expected = account.password_hash.split(":", 1)
                if compare_digest(expected, self.digest(password, bytes.fromhex(salt))):
                    return account.role
        return None

    def rows(self, model):
        with self.sessions() as session:
            return list(session.scalars(select(model)))

    def save_record(self, model, key, values, creating=False):
        with self.sessions.begin() as session:
            if creating:
                session.add(model(**key, **values))
            else:
                record = session.get(model, key)
                if record is None:
                    raise ValueError("Запись не найдена.")
                for field, value in values.items():
                    setattr(record, field, value)

    def remove(self, model, key):
        with self.sessions.begin() as session:
            record = session.get(model, key)
            if record is None:
                raise ValueError("Запись не найдена.")
            session.delete(record)

    def replenish(self, name, count):
        name = name.strip()
        if not name or len(name) > 160 or count <= 0:
            raise ValueError("Введите название и положительное количество.")
        with self.sessions.begin() as session:
            item = session.scalar(select(WarehouseItem).where(WarehouseItem.name == name).with_for_update())
            if item:
                item.quantity += count
            else:
                session.add(WarehouseItem(name=name, quantity=count))

    @staticmethod
    def call_inventory_procedure(session, statement, params, rejection, message):
        try:
            session.execute(text(statement), {**params, "actor": session.info.get("actor", "system")}).close()
        except DBAPIError as exc:
            if exc.orig.args == (1644, rejection):
                raise ValueError(message) from exc
            raise

    def issue(self, item_id, player_id):
        if not item_id or not player_id:
            raise ValueError("Выберите экипировку и игрока.")
        with self.sessions.begin() as session:
            if session.get_bind().dialect.name == "mysql":
                self.call_inventory_procedure(session, "CALL issue_equipment(:item, :player, :actor)",
                                              {"item": item_id, "player": player_id}, "OUT_OF_STOCK",
                                              "Экипировки нет в наличии.")
                return
            item = session.get(WarehouseItem, item_id, with_for_update=True)
            if item is None or item.quantity <= 0:
                raise ValueError("Экипировки нет в наличии.")
            item.quantity -= 1
            session.add(EquipmentIssue(item_id=item_id, player_id=player_id,
                                       issue_date=datetime.now().replace(microsecond=0)))

    def return_item(self, issue_id):
        if not issue_id:
            raise ValueError("Выберите активную выдачу.")
        with self.sessions.begin() as session:
            if session.get_bind().dialect.name == "mysql":
                self.call_inventory_procedure(session, "CALL return_equipment(:issue, :actor)",
                                              {"issue": issue_id}, "ISSUE_NOT_OPEN",
                                              "Выдача уже закрыта или не найдена.")
                return
            issue = session.get(EquipmentIssue, issue_id, with_for_update=True)
            if issue is None or issue.returned_at is not None:
                raise ValueError("Выдача уже закрыта или не найдена.")
            item = session.get(WarehouseItem, issue.item_id, with_for_update=True)
            issue.returned_at = datetime.now().replace(microsecond=0)
            item.quantity += 1
