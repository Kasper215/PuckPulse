from pathlib import Path

from PySide6.QtWidgets import (
    QComboBox, QDialog, QFormLayout, QLabel, QLineEdit, QMessageBox, QPushButton, QWidget,
)
from sqlalchemy.exc import IntegrityError, SQLAlchemyError


def password_field():
    field = QLineEdit()
    field.setEchoMode(QLineEdit.EchoMode.Password)
    field.setMaxLength(128)
    return field


def styled_dialog(title, parent=None):
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    dialog.setMinimumWidth(440)
    dialog.setStyleSheet(Path(__file__).with_name("club.qss").read_text(encoding="utf-8"))
    layout = QFormLayout(dialog)
    layout.setContentsMargins(25, 22, 25, 24)
    layout.setSpacing(12)
    return dialog, layout


def registration(operations, parent):
    dialog, layout = styled_dialog("Регистрация в PuckPulse", parent)
    layout.addRow(QLabel("Новая учётная запись", objectName="sectionTitle"))

    role = QComboBox()
    for text, value in (("Тренер", "coach"), ("Наблюдатель", "observer"),
                        ("Администратор", "admin")):
        role.addItem(text, value)
    layout.addRow("Роль", role)

    info = QLabel(objectName="muted")
    info.setWordWrap(True)
    layout.addRow(info)
    username = QLineEdit(maxLength=80)
    password, repeat = password_field(), password_field()
    password.setPlaceholderText("От 8 символов")
    layout.addRow("Логин", username)
    layout.addRow("Пароль", password)
    layout.addRow("Повторите пароль", repeat)

    approval = QWidget()
    approval_layout = QFormLayout(approval)
    approval_layout.setContentsMargins(0, 0, 0, 0)
    approver = QLineEdit(maxLength=80)
    approver_password = password_field()
    approval_layout.addRow("Логин администратора", approver)
    approval_layout.addRow("Пароль администратора", approver_password)
    layout.addRow(approval)

    has_admin = operations.has_administrator()
    if not has_admin:
        role.setCurrentIndex(role.findData("admin"))

    def describe_role():
        selected = role.currentData()
        approval.setVisible(selected == "admin" and has_admin)
        if selected == "admin":
            description = ("Управление клубом. Подтвердите права действующего администратора."
                           if has_admin else "Вы создаёте первую учётную запись администратора.")
        elif selected == "coach":
            description = "Просмотр игроков, матчей и статистики. Экспорт отчёта."
        else:
            description = "Просмотр игроков и результатов матчей."
        info.setText(description)

    role.currentIndexChanged.connect(describe_role)
    describe_role()

    create = QPushButton("Создать аккаунт", objectName="primary")
    cancel = QPushButton("Назад")
    layout.addRow(cancel, create)
    create.setDefault(True)
    cancel.clicked.connect(dialog.reject)

    def submit():
        if password.text() != repeat.text():
            QMessageBox.warning(dialog, "Регистрация", "Пароли не совпадают.")
            return
        selected = role.currentData()
        try:
            operations.register_from_login(username.text(), password.text(), selected,
                                           approver.text(), approver_password.text())
        except ValueError as exc:
            QMessageBox.warning(dialog, "Регистрация", str(exc))
            return
        except IntegrityError:
            QMessageBox.warning(dialog, "Регистрация", "Не удалось создать запись. Проверьте, свободен ли логин.")
            return
        except SQLAlchemyError:
            QMessageBox.warning(dialog, "Регистрация", "Не удалось сохранить учётную запись.")
            return
        dialog.identity = username.text().strip(), selected
        dialog.accept()

    create.clicked.connect(submit)
    if dialog.exec() == QDialog.DialogCode.Accepted:
        return dialog.identity
    return None


def login(operations):
    dialog, layout = styled_dialog("Вход в PuckPulse")
    layout.addRow(QLabel("Вход в PuckPulse", objectName="sectionTitle"))
    username, password = QLineEdit(maxLength=80), password_field()
    layout.addRow("Логин", username)
    layout.addRow("Пароль", password)
    enter = QPushButton("Войти", objectName="primary")
    register = QPushButton("Регистрация")
    enter.setDefault(True)
    layout.addRow(register, enter)

    def submit():
        try:
            role = operations.authenticate(username.text(), password.text())
        except SQLAlchemyError:
            QMessageBox.warning(dialog, "Вход", "Не удалось подключиться к базе данных.")
            return
        if not role:
            QMessageBox.warning(dialog, "Вход", "Неверный логин или пароль.")
            return
        dialog.identity = username.text().strip(), role
        dialog.accept()

    def sign_up():
        try:
            identity = registration(operations, dialog)
        except SQLAlchemyError:
            QMessageBox.warning(dialog, "Регистрация", "Не удалось подключиться к базе данных.")
            return
        if identity:
            dialog.identity = identity
            dialog.accept()

    enter.clicked.connect(submit)
    register.clicked.connect(sign_up)
    if dialog.exec() == QDialog.DialogCode.Accepted:
        return dialog.identity
    return None
