# ПРИЛОЖЕНИЕ Б

## ФРАГМЕНТЫ ЛИСТИНГА ИСХОДНОГО КОДА СИСТЕМЫ «PUCKPULSE»

### 1. ДОМЕННЫЙ УРОВЕНЬ (DOMAIN ENTITIES)

**Листинг Б.1 — Сущность «Match» и управление участниками игры**

```python
class Match:
    """Модель хоккейного матча с поддержкой списка участников и счета."""
    def __init__(self, match_id, date, home_team, opponent, home_score, away_score, location=""):
        self.match_id = match_id
        self.date = date
        self.home_team = home_team
        self.opponent = opponent
        self.home_score = home_score
        self.away_score = away_score
        self.location = location
        self.participants = []  # Динамический список объектов Player

    def to_dict(self):
        """Сериализация матча в формат для JSON."""
        return {
            "match_id": self.match_id,
            "date": self.date,
            "home_team": self.home_team,
            "opponent": self.opponent,
            "home_score": self.home_score,
            "away_score": self.away_score,
            "location": self.location,
            "participants": [p.person_id for p in self.participants] # Сохраняем только ID
        }
```

**Листинг Б.2 — Сущность «Coach» (Тренерский состав)**

```python
class Coach:
    """Сущность, представляющая тренера с квалификацией и закрепленной командой."""
    def __init__(self, c_id, name, age, qualification, experience, phone, team=None):
        self.person_id = c_id
        self.full_name = name
        self.age = age
        self.qualification = qualification
        self.experience_years = experience
        self.phone = phone
        self.team = team

    @staticmethod
    def from_dict(data):
        """Восстановление объекта тренера из JSON структуры."""
        return Coach(
            data["id"], data["full_name"], data["age"],
            data["qualification"], data["experience_years"],
            data["phone"], data.get("team")
        )
```

**Листинг Б.3 — Сущность «WarehouseItem» (Складской учет)**

```python
class WarehouseItem:
    """Модель предмета на складе с учетом названия и остатка."""
    def __init__(self, name: str, quantity: int):
        self.name = name
        self.quantity = quantity

    def to_dict(self):
        """Преобразование в словарь для сохранения базы данных."""
        return {
            "name": self.name,
            "quantity": self.quantity
        }

    @staticmethod
    def from_dict(data):
        """Создание объекта из сохраненных данных."""
        return WarehouseItem(data["name"], data["quantity"])
```

### 2. ПРИКЛАДНОЙ УРОВЕНЬ (APPLICATION SERVICES)

**Листинг Б.4 — Алгоритм выдачи экипировки со склада игроку**

```python
def handle_issue(self):
    """Метод контроллера для проведения транзакции выдачи инвентаря."""
    e_idx = self.equip_combo.current() # Индекс выбранного товара в комбобоксе
    p_idx = self.listbox.curselection() # Индекс выбранного игрока в списке

    # 1. Проверка корректности выбора
    if e_idx < 0 or not p_idx:
        messagebox.showwarning("Внимание", "Выберите товар и игрока")
        return

    # 2. Получение ссылок на объекты
    item = self.club.warehouse[e_idx]
    player = self.displayed_players[p_idx[0]]

    # 3. Проверка доступности на складе
    if item.quantity <= 0:
        messagebox.showerror("Ошибка", f"'{item.name}' закончился на складе")
        return

    # 4. Подтверждение операции пользователем
    if messagebox.askyesno("Подтверждение", f"Выдать {item.name} игроку {player.full_name}?"):
        item.quantity -= 1  # Списание со склада
        # Фиксация времени выдачи (для системы просрочки)
        issue_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.on_issue(item.name, issue_time, player.person_id)
        self.root.destroy()
```

**Листинг Б.5 — Сервис управления игроками и обновление статистики**

```python
class PlayerService:
    """Бизнес-логика обработки данных об игроках."""
    def __init__(self, logger):
        self.logger = logger
        self.players = []

    def update_player_stats(self, p_id, goals_add, assists_add):
        """Обновление результативности игрока по результатам матча."""
        for p in self.players:
            if p.person_id == p_id:
                p.goals += goals_add
                p.assists += assists_add
                self.logger.log("system", f"Статистика обновлена для {p.full_name}")
                return True
        return False
```

### 3. СЛОЙ ПРЕДСТАВЛЕНИЯ (PRESENTATION / GUI)

**Листинг Б.6 — Инициализация главного окна Администратора (Tkinter)**

```python
class AdminWindow:
    def __init__(self, club, logger, on_logout, on_save):
        self.club = club
        self.logger = logger
        self.root = tk.Tk()
        self.root.title("PuckPulse - Панель Администратора")
        self.root.geometry("1024x768")

        # Настройка стилей ttk для графического соответствия современным стандартам
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabelframe", background="#ffffff", relief="groove")
        style.configure("TLabelframe.Label", font=("Segoe UI", 11, "bold"), background="#ffffff")

        # Инициализация интерфейса
        self.setup_ui()
        # Запуск фонового процесса мониторинга просроченных возвратов
        self.start_auto_refresh()
```

**Листинг Б.7 — Глобальный алгоритм поиска и фильтрации игроков**

```python
def refresh_player_list(self, event=None):
    """Динамическое обновление Listbox на основе поискового запроса и фильтрации позиций."""
    self.player_listbox.delete(0, tk.END)
    pos_filter = self.pos_var.get() # Значение из Radiobutton (Все/Вратарь/...)
    search_query = self.search_player_entry.get().lower()

    self.displayed_players = []
    for p in self.club.players:
        # Условия фильтрации
        matches_pos = (pos_filter == "Все" or p.position == pos_filter)
        matches_search = (search_query in p.full_name.lower())

        if matches_pos and matches_search:
            self.player_listbox.insert(tk.END, f"{p.full_name} ({p.position})")
            self.displayed_players.append(p)
```

**Листинг Б.8 — Коллбэк для добавления нового тренера через GUI**

```python
def add_coach_callback(self, data):
    """Метод обратного вызова для сохранения тренера из окна добавления."""
    new_c = Coach(
        data["id"],
        data["name"],
        int(data["age"]),
        data["qual"],
        int(data["exp"]),
        data["phone"]
    )
    # Добавление в коллекцию клуба
    self.club.coaches.append(new_c)
    self.logger.log("admin", f"Добавлен тренер {new_c.full_name}")
    messagebox.showinfo("Успех", f"Тренер {new_c.full_name} успешно добавлен")
    self.refresh_coach_list() # Визуальное обновление списка
```

**Листинг Б.9 — Логика безопасного обновления интерфейса (Auto-refresh)**

```python
def start_auto_refresh(self):
    """
    Периодический вызов обновления данных.
    Используется try-except для предотвращения аварийного завершения при закрытии окна.
    """
    try:
        # Проверка, что окно еще не было закрыто пользователем
        if self.root.winfo_exists():
            self.refresh_overdue_list()
            # Рекурсивный запуск таймера через 5 секунд
            self.root.after(5000, self.start_auto_refresh)
    except Exception:
        # Скрытое завершение цикла при логаутах или уничтожении окна
        pass
```

### 4. ИНФРАСТРУКТУРНЫЙ УРОВЕНЬ (INFRASTRUCTURE)

**Листинг Б.10 — Компонент работы с файловой системой и кодировками (JsonHelper)**

```python
class JsonHelper:
    """Класс-утилита для персистентного хранения данных в формате JSON."""
    @staticmethod
    def save(file_path, data):
        """Сохранение структуры данных в файл с поддержкой UTF-8."""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            return True
        except Exception as e:
            print(f"Критическая ошибка сохранения: {e}")
            return False

    @staticmethod
    def load(file_path):
        """Загрузка данных из файла с проверкой его наличия."""
        if not os.path.exists(file_path):
            return []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            return []
```

**Листинг Б.11 — Формирование событийного лога (FileLogger)**

```python
class FileLogger:
    """Регистратор системных событий для внутреннего аудита и отладки."""
    def __init__(self, file_path):
        self.file_path = file_path

    def log(self, user, message):
        """Запись действия пользователя в хронологическом порядке."""
        # Получение текущего системного времени
        dt = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{dt}] Пользователь: {user} -> {message}\n"

        try:
            with open(self.file_path, 'a', encoding='utf-8') as f:
                f.write(entry)
        except:
            pass
```

### 5. ВСПОМОГАТЕЛЬНЫЕ МОДУЛИ И ВАЛИДАЦИЯ

**Листинг Б.12 — Алгоритм симуляции прохождения дней для просрочки**

```python
def check_overdue_logic(self):
    """Алгоритм определения 'просроченных' предметов на основе секунд (имитация дней)."""
    now = datetime.datetime.now()
    self.overdue_listbox.delete(0, tk.END)

    for item in self.club.equipment:
        try:
            # Парсинг строковой даты обратно в объект datetime
            issued_at = datetime.datetime.strptime(item.issue_date, "%Y-%m-%d %H:%M:%S")
            # Если прошло более 20 секунд - оборудование считается просроченным для возврата
            if (now - issued_at).total_seconds() > 20:
                owner = self.get_player_name(item.player_id)
                self.overdue_listbox.insert(tk.END, f"ЭКИП: {item.equipment_name} у {owner}!")
        except:
            continue
```

**Листинг Б.13 — Обработка исключений при вводе некорректных типов данных**

```python
def validate_and_save_equipment(self):
    """Пример валидации числового ввода количества предметов на складе."""
    name = self.name_entry.get().strip()
    qty_str = self.quantity_entry.get().strip()

    if not name:
        messagebox.showwarning("Ошибка", "Введите название!")
        return

    try:
        # Попытка приведения строки к целому числу
        qty = int(qty_str)
        if qty < 0: raise ValueError()
    except ValueError:
        messagebox.showerror("Ошибка", "Количество должно быть положительным числом!")
        return

    self.on_save({"name": name, "quantity": qty})
```

**Листинг Б.14 — Интеграция с иконками приложения (resource_path)**

```python
def resource_path(relative_path):
    """Адаптация путей к файлам ресурсов для EXE-файла и режима разработки."""
    try:
        # Путь при запуске из скомпилированного PyInstaller пакета
        base_path = sys._MEIPASS
    except Exception:
        # Путь при запуске из среды разработки Python
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)
```

**Листинг Б.15 — Метод синхронизации всех данных клуба с диском (Persistence Root)**

```python
def save_data(self):
    """Групповое сохранение всех коллекций сущностей в формате JSON."""
    data_map = {
        "users.json": [u.to_dict() for u in self.auth_service.users],
        "players.json": [p.to_dict() for p in self.club.players],
        "warehouse.json": [i.to_dict() for i in self.club.warehouse],
        "issued_equipment.json": [e.to_dict() for e in self.club.equipment],
        "matches.json": [m.to_dict() for m in self.club.matches]
    }

    for filename, data in data_map.items():
        path = os.path.join(self.data_dir, filename)
        JsonHelper.save(path, data)
```

**Листинг Б.16 — Окно детальной информации и управления выданной экипировкой**

```python
class EquipmentDetailsWindow:
    """Окно для просмотра статуса конкретной единицы инвентаря на складе."""
    def __init__(self, parent, club, item, on_issue, on_refresh):
        self.item = item
        self.root = tk.Toplevel(parent)
        self.root.title(f"Детали: {item.name}")

        # Отображение информации
        tk.Label(self.root, text=item.name, font=("Segoe UI", 12, "bold")).pack(pady=10)
        tk.Label(self.root, text=f"Остаток: {item.quantity}").pack()

        # Кнопка быстрой выдачи из деталей
        tk.Button(self.root, text="Выдать игроку", command=self.open_issue_window).pack(pady=20)
```

**Листинг Б.17 — Обработка события двойного клика для быстрого возврата**

```python
def handle_overdue_double_click(self, event):
    """Событийная логика: переход к возврату экипировки при клике по списку просрочки."""
    selection = self.overdue_listbox.curselection()
    if not selection: return

    item_text = self.overdue_listbox.get(selection[0])
    # Если строка содержит тег экипировки
    if "ЭКИП:" in item_text:
        # Открываем универсальное окно возврата для завершения операции
        self.open_return_window()
```
