from datetime import datetime
from pathlib import Path
from uuid import uuid4

from PySide6.QtCore import QDate, QTimer, Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFileDialog, QFormLayout,
    QLineEdit, QListWidget, QListWidgetItem, QMessageBox, QPushButton, QVBoxLayout,
)
from sqlalchemy.exc import SQLAlchemyError

from src.infrastructure.database.models import Coach, EquipmentIssue, Match, Player, Team, WarehouseItem


class LegacyFeatures:
    def add_legacy_pages(self):
        self.coaches = QListWidget()
        self.coach_name, self.coach_qual, self.coach_phone = QLineEdit(), QLineEdit(), QLineEdit()
        self.coach_age, self.coach_exp = self.spin(1, 120, 35), self.spin(0, 100)
        self.page("Тренеры", [
            ("ФИО", self.coach_name), ("Возраст", self.coach_age),
            ("Квалификация", self.coach_qual), ("Стаж", self.coach_exp), ("Телефон", self.coach_phone),
        ], "Добавить тренера", self.add_coach, self.coaches)

        self.stock = QListWidget()
        self.stock_name, self.stock_quantity = QLineEdit(), self.spin(1, 100000, 1)
        self.page("Склад", [("Название", self.stock_name), ("Количество", self.stock_quantity)],
                  "Пополнить склад", lambda: self.save(lambda: self.operations.replenish(
                      self.stock_name.text(), self.stock_quantity.value()), self.stock_name.clear), self.stock)
        self.issue_item, self.issue_player = QComboBox(), QComboBox()
        self.issues = QListWidget()
        self.page("Выдачи", [("Экипировка", self.issue_item), ("Игрок", self.issue_player)],
                  "Выдать экипировку", lambda: self.save(lambda: self.operations.issue(
                      self.issue_item.currentData(), self.issue_player.currentData())), self.issues)
        self.list_action(self.issues, "Принять возврат", lambda: self.save(
            lambda: self.operations.return_item(self.selected(self.issues))), admin=True)
        self.issues.itemDoubleClicked.connect(lambda item: QMessageBox.information(
            self, "Выдача", item.text()))

        self.stats = QListWidget()
        self.stats_sort = QComboBox()
        self.stats_sort.addItems(["Очки", "Голы", "Пасы", "Штрафы"])
        self.page("Статистика", [("Сортировка", self.stats_sort)],
                  "Отчёт клуба", self.export_report, self.stats, admin=False, button_text="Экспорт TXT")
        self.stats_sort.currentIndexChanged.connect(self.render_stats)
        self.alerts = QListWidget()
        self.page("Контроль", [], "", None, self.alerts)
        timer = QTimer(self)
        timer.timeout.connect(self.render_alerts)
        timer.start(5000)

        for listing, model in ((self.players, Player), (self.coaches, Coach), (self.matches, Match)):
            self.list_action(listing, "Удалить", lambda w=listing, m=model: self.delete_record(w, m), admin=True)
        self.list_action(self.players, "Профиль", self.player_details, admin=True)
        self.list_action(self.coaches, "Детали", self.coach_details)
        self.list_action(self.matches, "Детали", self.match_details)
        self.list_action(self.players, "Редактировать", self.edit_player, admin=True)
        self.list_action(self.coaches, "Редактировать", self.edit_coach, admin=True)
        self.list_action(self.matches, "Редактировать", self.edit_match, admin=True)
        self.list_action(self.matches, "Отменить редактирование", self.cancel_match_edit, admin=True)
        self.list_action(self.coaches, "Закрепить команду", self.assign_team, admin=True)
        handlers = [(self.matches, self.match_details)]
        if self.is_admin:
            handlers += [(self.players, self.player_details), (self.coaches, self.coach_details)]
        for listing, handler in handlers:
            listing.itemDoubleClicked.connect(lambda _, callback=handler: callback())

        self.search(self.players, self.render_players)
        self.player_filter = QComboBox()
        self.player_filter.addItems(["Все амплуа", "Нападающий", "Защитник", "Вратарь"])
        self.players.parentWidget().layout().insertWidget(2, self.player_filter)
        self.player_filter.currentIndexChanged.connect(self.render_players)
        self.search(self.coaches, self.render_coaches)
        self.search(self.stock, self.render_stock)
        self.search(self.matches, self.render_matches)
        self.list_action(self.stock, "Детали", lambda: self.show_selected(self.stock, "Остаток на складе"))

    @staticmethod
    def list_action(listing, title, action, admin=False):
        window = listing.window()
        if admin and not window.is_admin:
            return
        button = QPushButton(title)
        button.clicked.connect(action)
        listing.parentWidget().layout().addWidget(button)

    @staticmethod
    def search(listing, callback):
        field = QLineEdit(placeholderText="Поиск")
        listing.search_field = field
        listing.parentWidget().layout().insertWidget(1, field)
        field.textChanged.connect(callback)

    @staticmethod
    def selected(listing):
        item = listing.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    @staticmethod
    def fill_list(listing, rows):
        selected = LegacyFeatures.selected(listing)
        query = listing.search_field.text().strip().casefold() if hasattr(listing, "search_field") else ""
        listing.clear()
        for key, text in rows:
            if query not in text.casefold():
                continue
            item = QListWidgetItem(text, listing)
            item.setData(Qt.ItemDataRole.UserRole, key)
            if key == selected:
                listing.setCurrentItem(item)

    def render_players(self, *_):
        position = self.player_filter.currentText()
        self.fill_list(self.players, (
            (p.player_id, f"{self.player_names[p.player_id]} · {p.position}")
            for p in self.player_rows if self.player_filter.currentIndex() == 0 or p.position == position
        ))

    def render_coaches(self, *_):
        self.fill_list(self.coaches, ((c.coach_id, f"{c.full_name} · {c.qualification}") for c in self.coach_rows))

    def render_stock(self, *_):
        self.fill_list(self.stock, ((i.item_id, f"{i.name} · {i.quantity} шт.") for i in self.stock_rows))

    def render_matches(self, *_):
        self.fill_list(self.matches, ((m.match_id, self.match_text(m)) for m in self.match_rows))

    def match_text(self, match):
        home, away = self.team_names[match.home_team_id], self.team_names[match.away_team_id]
        return f"{match.date:%d.%m.%Y} · {home} {match.home_score}:{match.away_score} {away}"

    def render_stats(self, *_):
        criteria = (lambda p: p.goals+p.assists, lambda p: p.goals,
                    lambda p: p.assists, lambda p: p.penalty_minutes)
        ordered = sorted(self.player_rows, key=criteria[self.stats_sort.currentIndex()], reverse=True)
        self.fill_list(self.stats, ((p.player_id, self.stats_text(p)) for p in ordered))

    @staticmethod
    def stats_text(p):
        return f"{p.full_name} · голы {p.goals} · пасы {p.assists} · очки {p.goals+p.assists} · штраф {p.penalty_minutes} мин."

    def render_alerts(self):
        now = datetime.now()
        alerts = [f"Дисквалификация · {p.full_name}" for p in self.player_rows if p.is_disqualified]
        alerts += [f"Договор истёк · {self.player_names[c.player_id]} · {c.ends_on:%d.%m.%Y}"
                   for c in self.contract_rows if c.ends_on < now.date() and c.player_id in self.player_names]
        alerts += [f"Просрочка · {self.issue_text(i)}" for i in self.issue_rows
                   if i.returned_at is None and (now-i.issue_date).total_seconds() > 20]
        if [self.alerts.item(i).text() for i in range(self.alerts.count())] != alerts:
            self.alerts.clear()
            self.alerts.addItems(alerts)

    def issue_text(self, issue):
        item = self.stock_names.get(issue.item_id, str(issue.item_id))
        player = self.player_names.get(issue.player_id, issue.player_id)
        return f"{item} · {player} · {issue.issue_date:%d.%m.%Y %H:%M}"

    def refresh_legacy(self):
        self.coach_rows = self.operations.rows(Coach)
        self.stock_rows = self.operations.rows(WarehouseItem)
        self.issue_rows = self.operations.rows(EquipmentIssue)
        self.stock_names = {i.item_id: i.name for i in self.stock_rows}
        self.render_players()
        self.render_coaches()
        self.render_stock()
        self.render_matches()
        self.render_stats()
        self.render_alerts()
        self.fill_combo(self.issue_item, ((i.item_id, f"{i.name} · {i.quantity} шт.") for i in self.stock_rows))
        self.fill_combo(self.issue_player, self.player_names.items())
        self.fill_list(self.issues, ((i.issue_id, self.issue_text(i) +
                                      (" · выдано" if i.returned_at is None else " · возвращено"))
                                     for i in self.issue_rows))

    def export_report(self):
        name, _ = QFileDialog.getSaveFileName(self, "Сохранить отчёт", "puckpulse.txt", "Текст (*.txt)")
        if not name:
            return
        lines = ["Сводный отчёт хоккейного клуба", "", "Результаты матчей"]
        lines += [self.match_text(m) for m in self.match_rows]
        lines += ["", "Статистика игроков", *(self.stats_text(p) for p in self.player_rows)]
        try:
            Path(name).write_text("\n".join(lines) + "\n", encoding="utf-8")
        except OSError as exc:
            QMessageBox.warning(self, "Отчёт", str(exc))
        else:
            QMessageBox.information(self, "Отчёт", "Отчёт сохранён.")

    def show_selected(self, listing, title):
        if listing.currentItem():
            QMessageBox.information(self, title, listing.currentItem().text())

    def delete_record(self, listing, model):
        selected = self.selected(listing)
        if selected and QMessageBox.question(self, "Удаление", "Удалить выбранную запись?") == QMessageBox.StandardButton.Yes:
            self.save(lambda: self.operations.remove(model, selected))

    def player_details(self):
        player = self.find_selected(self.players, self.player_rows, "player_id")
        if player:
            contracts = [f"{c.starts_on:%d.%m.%Y} — {c.ends_on:%d.%m.%Y}" for c in self.contract_rows
                         if c.player_id == player.player_id]
            items = [self.issue_text(i) for i in self.issue_rows
                     if i.player_id == player.player_id and i.returned_at is None]
            QMessageBox.information(self, "Профиль игрока", "\n".join([
                self.stats_text(player), f"{player.position} · №{player.number} · {player.age} лет",
                "Дисквалифицирован" if player.is_disqualified else "Допущен к игре",
                "Контракты: " + (", ".join(contracts) or "нет"),
                "Экипировка: " + (", ".join(items) or "нет"),
            ]))

    def coach_details(self):
        coach = self.find_selected(self.coaches, self.coach_rows, "coach_id")
        if coach:
            teams = ", ".join(t.name for t in self.team_rows if t.head_coach_id == coach.coach_id) or "нет"
            QMessageBox.information(self, "Тренер", f"{coach.full_name}\n{coach.qualification}\n"
                                    f"Возраст: {coach.age}\nСтаж: {coach.experience_years}\nТелефон: {coach.phone}\nКоманды: {teams}")

    def match_details(self):
        match = self.find_selected(self.matches, self.match_rows, "match_id")
        if match:
            names = [self.player_names[key] for key in self.service.match_players(match.match_id)
                     if key in self.player_names]
            QMessageBox.information(self, "Матч", self.match_text(match) + "\n" + match.location
                                    + "\n\nУчастники:\n" + ("\n".join(names) or "Нет"))

    def find_selected(self, listing, rows, key):
        selected = self.selected(listing)
        return next((row for row in rows if getattr(row, key) == selected), None)

    def edit_fields(self, title, fields, submit):
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        layout = QFormLayout(dialog)
        for label, field in fields:
            layout.addRow(label, field)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.save(submit)

    def edit_player(self):
        player = self.find_selected(self.players, self.player_rows, "player_id")
        if not player:
            return
        name = QLineEdit(player.full_name, maxLength=160)
        age, number = self.spin(1, 120, player.age), self.spin(0, 99, player.number)
        position = QComboBox()
        position.addItems(["Нападающий", "Защитник", "Вратарь"])
        position.setCurrentText(player.position)
        goals, assists, penalty = [self.spin(0, 100000, n) for n in
                                   (player.goals, player.assists, player.penalty_minutes)]
        banned = QCheckBox()
        banned.setChecked(player.is_disqualified)

        def submit():
            if not name.text().strip():
                raise ValueError("Введите имя игрока.")
            self.operations.save_record(Player, player.player_id, dict(
                full_name=name.text().strip(), age=age.value(), number=number.value(), position=position.currentText(),
                goals=goals.value(), assists=assists.value(), penalty_minutes=penalty.value(), is_disqualified=banned.isChecked(),
            ))

        self.edit_fields("Игрок", [("ФИО", name), ("Возраст", age), ("Номер", number), ("Амплуа", position),
                                   ("Голы", goals), ("Пасы", assists), ("Штраф", penalty), ("Дисквалификация", banned)], submit)

    def add_coach(self):
        self.save(lambda: self.save_coach(uuid4().hex, self.coach_name, self.coach_age, self.coach_qual,
                                         self.coach_exp, self.coach_phone, creating=True), self.coach_name.clear)

    def save_coach(self, coach_id, name, age, qual, exp, phone, creating=False):
        if not name.text().strip() or not qual.text().strip() or exp.value() > age.value():
            raise ValueError("Проверьте имя, квалификацию и стаж.")
        self.operations.save_record(Coach, {"coach_id": coach_id}, dict(
            full_name=name.text().strip(), age=age.value(), qualification=qual.text().strip(),
            experience_years=exp.value(), phone=phone.text().strip()), creating=creating)

    def edit_coach(self):
        coach = self.find_selected(self.coaches, self.coach_rows, "coach_id")
        if not coach:
            return
        name, qual, phone = QLineEdit(coach.full_name), QLineEdit(coach.qualification), QLineEdit(coach.phone)
        age, exp = self.spin(1, 120, coach.age), self.spin(0, 100, coach.experience_years)
        self.edit_fields("Тренер", [("ФИО", name), ("Возраст", age), ("Квалификация", qual),
                                    ("Стаж", exp), ("Телефон", phone)],
                         lambda: self.save_coach(coach.coach_id, name, age, qual, exp, phone))

    def assign_team(self):
        coach = self.find_selected(self.coaches, self.coach_rows, "coach_id")
        if not coach:
            return
        team = QComboBox()
        self.fill_combo(team, self.team_names.items())

        def submit():
            if not team.currentData():
                raise ValueError("Выберите команду.")
            self.operations.save_record(Team, team.currentData(), {"head_coach_id": coach.coach_id})

        self.edit_fields("Закрепить команду", [("Команда", team)], submit)

    def edit_match(self):
        match = self.find_selected(self.matches, self.match_rows, "match_id")
        if not match:
            return
        self.match_edit_id = match.match_id
        button = self.matches.parentWidget().parentWidget().findChild(QPushButton, "primary")
        button.setText("Сохранить изменения")
        self.day.setDate(QDate(match.date.year, match.date.month, match.date.day))
        self.home.setCurrentIndex(self.home.findData(match.home_team_id))
        self.away.setCurrentIndex(self.away.findData(match.away_team_id))
        self.home_score.setValue(match.home_score)
        self.away_score.setValue(match.away_score)
        self.location.setText(match.location)
        selected = self.service.match_players(match.match_id)
        for i in range(self.participants.count()):
            item = self.participants.item(i)
            item.setSelected(item.data(Qt.ItemDataRole.UserRole) in selected)
