import sys
from pathlib import Path

from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QComboBox, QDateEdit, QFormLayout, QLineEdit,
    QListWidget, QListWidgetItem, QMessageBox, QPushButton, QSpinBox,
    QFrame, QHBoxLayout, QLabel, QStackedWidget, QVBoxLayout, QWidget,
)
from shiboken6 import isValid
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from src.application.services.club_operations import ClubOperations
from src.presentation.legacy_features import LegacyFeatures
from src.presentation.auth_dialogs import login
from src.application.services.competition_service import CompetitionService
from src.infrastructure.database.connection import make_session_factory


class ClubWindow(QWidget, LegacyFeatures):
    sections = {
        "Игроки": ("Карточки игроков клуба", "Список игроков", "Игроков пока нет"),
        "Команды": ("Команды клуба и соперники", "Список команд", "Команд пока нет"),
        "Составы": ("Распределение игроков по командам", "Игроки команды", "Выберите команду или добавьте игрока в состав"),
        "Матчи": ("Результаты встреч и составы на игру", "Журнал матчей", "Матчей пока нет"),
        "Контракты": ("Сроки и история договоров игроков", "История контрактов", "Контрактов пока нет"),
        "Тренеры": ("Тренерский штаб клуба", "Список тренеров", "Тренеров пока нет"),
        "Склад": ("Остатки экипировки", "Инвентарь", "Склад пуст"),
        "Выдачи": ("Экипировка у игроков и история возвратов", "Журнал выдач", "Выдач пока нет"),
        "Статистика": ("Результативность и штрафные минуты", "Статистика игроков", "Игроков пока нет"),
        "Контроль": ("Просрочки, договоры и дисквалификации", "Требуют внимания", "Нет уведомлений"),
    }

    def __init__(self, service, role="admin"):
        super().__init__()
        self.service = service
        self.operations = ClubOperations(service.sessions)
        self.is_admin = role == "admin"
        self.role = role
        self.logged_out = False
        self.match_edit_id = None
        self.setWindowTitle("PuckPulse 2.0")
        self.setWindowIcon(QIcon(str(Path(__file__).with_name("logo.ico"))))
        self.setMinimumSize(900, 640)
        self.resize(1120, 730)
        self.setStyleSheet(Path(__file__).with_name("src").joinpath(
            "presentation", "club.qss"
        ).read_text(encoding="utf-8"))

        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        sidebar = QFrame(objectName="sidebar")
        sidebar.setFixedWidth(213)
        rail = QVBoxLayout(sidebar)
        rail.setContentsMargins(18, 30, 18, 22)
        rail.setSpacing(8)
        rail.addWidget(QLabel("PuckPulse", objectName="brand"))
        rail.addWidget(QLabel("Управление клубом", objectName="muted"))
        rail.addSpacing(26)
        self.navigation = QListWidget(objectName="navigation")
        self.navigation.setAccessibleName("Разделы клуба")
        rail.addWidget(self.navigation, 1)
        logout = QPushButton("Выйти")
        logout.clicked.connect(self.logout)
        rail.addWidget(logout)
        root.addWidget(sidebar)
        self.pages = QStackedWidget()
        root.addWidget(self.pages, 1)
        self.navigation.currentItemChanged.connect(
            lambda item, _: self.pages.setCurrentIndex(item.data(Qt.ItemDataRole.UserRole)) if item else None
        )

        self.player_name = QLineEdit()
        self.player_name.setPlaceholderText("Имя и фамилия")
        self.age = self.spin(1, 120, 20)
        self.position = QComboBox()
        self.position.addItems(["Нападающий", "Защитник", "Вратарь"])
        self.number = self.spin(0, 99)
        self.players = QListWidget()
        self.page("Игроки", [
            ("ФИО", self.player_name), ("Возраст", self.age),
            ("Амплуа", self.position), ("Номер", self.number),
        ], "Добавить игрока", self.add_player, self.players)

        self.team_name = QLineEdit()
        self.team_name.setPlaceholderText("Название команды")
        self.teams = QListWidget()
        self.page("Команды", [("Название", self.team_name)], "Добавить команду",
                  lambda: self.save(lambda: self.service.add_team(self.team_name.text()),
                                    self.team_name.clear), self.teams)

        self.roster_team, self.roster_player = QComboBox(), QComboBox()
        self.roster = QListWidget()
        self.page("Составы", [("Команда", self.roster_team), ("Игрок", self.roster_player)],
                  "Добавить в состав", self.add_to_roster, self.roster)

        self.home, self.away = QComboBox(), QComboBox()
        self.day = QDateEdit(QDate.currentDate())
        self.day.setCalendarPopup(True)
        self.home_score, self.away_score = self.spin(0, 999), self.spin(0, 999)
        self.location = QLineEdit()
        self.location.setPlaceholderText("Арена или город")
        self.participants = QListWidget()
        self.participants.setFixedHeight(86)
        self.participants.setSelectionMode(QAbstractItemView.SelectionMode.MultiSelection)
        self.matches = QListWidget()
        self.page("Матчи", [
            ("Дата", self.day), ("Хозяева", self.home), ("Гости", self.away),
            ("Голы хозяев", self.home_score), ("Голы гостей", self.away_score),
            ("Место", self.location), ("Участники", self.participants),
        ], "Создать матч", self.add_match, self.matches)

        self.contract_player = QComboBox()
        self.contract_start = QDateEdit(QDate.currentDate())
        self.contract_end = QDateEdit(QDate.currentDate().addYears(1))
        self.contract_start.setCalendarPopup(True)
        self.contract_end.setCalendarPopup(True)
        self.contracts = QListWidget()
        self.page("Контракты", [
            ("Игрок", self.contract_player), ("Начало", self.contract_start),
            ("Окончание", self.contract_end),
        ], "Добавить контракт", self.add_contract, self.contracts)

        self.roster_team.currentIndexChanged.connect(self.render_roster)
        self.home.currentIndexChanged.connect(self.render_participants)
        self.away.currentIndexChanged.connect(self.render_participants)
        self.add_legacy_pages()
        self.refresh()

    def logout(self):
        self.logged_out = True
        self.close()

    @staticmethod
    def spin(minimum, maximum, value=0):
        field = QSpinBox()
        field.setRange(minimum, maximum)
        field.setValue(value)
        return field

    def page(self, title, fields, action, callback, listing, *, admin=True, button_text="Сохранить"):
        description, list_title, empty_text = self.sections[title]
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(32, 27, 32, 28)
        layout.setSpacing(8)
        layout.addWidget(QLabel(title, objectName="pageTitle"))
        layout.addWidget(QLabel(description, objectName="muted"))
        layout.addSpacing(14)

        columns = QHBoxLayout()
        columns.setSpacing(18)
        layout.addLayout(columns, 1)

        records = QFrame(objectName="panel")
        records_layout = QVBoxLayout(records)
        records_layout.setContentsMargins(17, 15, 17, 17)
        header = QHBoxLayout()
        header.addWidget(QLabel(list_title, objectName="sectionTitle"))
        count = QLabel(objectName="count")
        header.addWidget(count, 0, Qt.AlignmentFlag.AlignRight)
        records_layout.addLayout(header)
        empty = QLabel(empty_text, objectName="muted")
        empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty.setWordWrap(True)
        records_layout.addWidget(empty, 1)
        listing.setAccessibleName(list_title)
        listing.setAlternatingRowColors(True)
        listing.setUniformItemSizes(True)
        records_layout.addWidget(listing, 1)
        columns.addWidget(records, 1)

        def update_list_state(*_):
            if not all(map(isValid, (listing, count, empty))):
                return
            total = listing.count()
            count.setText(str(total))
            empty.setVisible(total == 0)
            listing.setVisible(total > 0)

        for signal in (listing.model().rowsInserted, listing.model().rowsRemoved,
                       listing.model().modelReset):
            signal.connect(update_list_state)
        update_list_state()

        editor = QFrame(objectName="panel")
        editor.setFixedWidth(344)
        editor_layout = QVBoxLayout(editor)
        editor_layout.setContentsMargins(17, 15, 17, 17)
        editor_layout.setSpacing(12)
        editor_layout.addWidget(QLabel(action, objectName="sectionTitle"))
        form = QFormLayout()
        form.setHorizontalSpacing(10)
        form.setVerticalSpacing(9)
        form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        for label, field in fields:
            field.setAccessibleName(label)
            if isinstance(field, QDateEdit):
                field.setDisplayFormat("dd.MM.yyyy")
            form.addRow(label, field)
        editor_layout.addLayout(form)
        button = QPushButton(button_text, objectName="primary")
        if callback:
            button.clicked.connect(callback)
        editor_layout.addWidget(button)
        editor_layout.addStretch()
        columns.addWidget(editor)
        if not callback or (admin and not self.is_admin):
            editor.hide()

        self.pages.addWidget(page)
        if self.is_admin or title in {"Игроки", "Матчи"} or (self.role == "coach" and title == "Статистика"):
            item = QListWidgetItem(title, self.navigation)
            item.setData(Qt.ItemDataRole.UserRole, self.pages.indexOf(page))
            if self.navigation.currentRow() < 0:
                self.navigation.setCurrentRow(0)

    def save(self, operation, reset=lambda: None):
        try:
            operation()
        except ValueError as exc:
            QMessageBox.warning(self, "Проверьте данные", str(exc))
            return
        except IntegrityError:
            QMessageBox.warning(self, "Запись не сохранена", "Проверьте уникальность и связи записи.")
            return
        except SQLAlchemyError:
            QMessageBox.critical(self, "Ошибка базы данных", "Операция не подтверждена сервером.")
            return
        reset()
        try:
            self.refresh()
        except SQLAlchemyError:
            QMessageBox.warning(self, "Данные сохранены", "Не удалось обновить списки.")

    def add_player(self):
        self.save(lambda: self.service.add_player(
            self.player_name.text(), self.age.value(), self.position.currentText(), self.number.value()
        ), self.player_name.clear)

    def add_to_roster(self):
        self.save(lambda: self.service.add_to_roster(
            self.roster_team.currentData(), self.roster_player.currentData()
        ))

    def cancel_match_edit(self):
        self.match_edit_id = None
        self.location.clear()
        button = self.matches.parentWidget().parentWidget().findChild(QPushButton, "primary")
        button.setText("Сохранить")

    def add_match(self):
        participants = [item.data(Qt.ItemDataRole.UserRole) for item in self.participants.selectedItems()]
        self.save(lambda: self.service.add_match(
            self.day.date().toPython(), self.home.currentData(), self.away.currentData(),
            self.home_score.value(), self.away_score.value(), self.location.text(), participants,
            match_id=self.match_edit_id,
        ), self.cancel_match_edit)

    def add_contract(self):
        self.save(lambda: self.service.add_contract(
            self.contract_player.currentData(), self.contract_start.date().toPython(),
            self.contract_end.date().toPython(),
        ))

    @staticmethod
    def fill_combo(combo, rows):
        previous = combo.currentData()
        combo.blockSignals(True)
        combo.clear()
        combo.addItem("Выберите…", None)
        for key, label in rows:
            combo.addItem(label, key)
        combo.setCurrentIndex(max(0, combo.findData(previous)))
        combo.blockSignals(False)

    def refresh(self):
        players, teams, roster, matches = self.service.snapshot()
        self.player_names = {p.player_id: f"{p.full_name} · №{p.number}" for p in players}
        team_names = {team.team_id: team.name for team in teams}
        self.team_names = team_names
        self.team_rows = teams
        self.player_rows = players
        self.match_rows = matches
        self.members = {(row.team_id, row.player_id) for row in roster}
        self.players.clear()
        self.players.addItems([f"{self.player_names[p.player_id]} · {p.position}" for p in players])
        self.teams.clear()
        self.teams.addItems(list(team_names.values()))
        self.fill_combo(self.roster_player, self.player_names.items())
        for combo in (self.roster_team, self.home, self.away):
            self.fill_combo(combo, team_names.items())
        self.render_roster()
        self.render_participants()
        self.fill_combo(self.contract_player, self.player_names.items())
        self.contracts.clear()
        today = QDate.currentDate().toPython()
        self.contract_rows = self.service.contracts()
        for contract in self.contract_rows:
            player = self.player_names.get(contract.player_id, contract.player_id)
            if contract.ends_on < today:
                status = "Истёк"
            elif contract.starts_on > today:
                status = "Ещё не начался"
            else:
                status = "Действует"
            self.contracts.addItem(
                f"{player} · {contract.starts_on:%d.%m.%Y} – {contract.ends_on:%d.%m.%Y} · {status}"
            )

        self.refresh_legacy()

    def render_roster(self):
        team = self.roster_team.currentData()
        self.roster.clear()
        self.roster.addItems([name for key, name in self.player_names.items() if (team, key) in self.members])

    def render_participants(self):
        teams = {self.home.currentData(), self.away.currentData()}
        eligible = {player for team, player in self.members if team in teams}
        self.participants.clear()
        for key, name in self.player_names.items():
            if key in eligible:
                item = QListWidgetItem(name, self.participants)
                item.setData(Qt.ItemDataRole.UserRole, key)


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    try:
        sessions = make_session_factory()
        while True:
            identity = login(ClubOperations(sessions))
            if identity is None:
                return 0
            username, role = identity
            sessions.configure(info={"actor": username})
            window = ClubWindow(CompetitionService(sessions), role)
            window.show()
            code = app.exec()
            if not window.logged_out:
                return code
            window.deleteLater()
            sessions.configure(info={})
    except (RuntimeError, ValueError, SQLAlchemyError):
        QMessageBox.critical(None, "PuckPulse 2.0", "Не удалось открыть базу клуба. Проверьте подключение и схему.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
