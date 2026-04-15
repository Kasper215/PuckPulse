import tkinter as tk
from tkinter import ttk, messagebox
from src.presentation.windows.add_player_window import AddPlayerWindow
from src.presentation.windows.add_coach_window import AddCoachWindow
from src.presentation.windows.add_match_window import AddMatchWindow
from src.presentation.windows.player_details_window import PlayerDetailsWindow
from src.presentation.windows.issue_equipment_window import IssueEquipmentWindow
from src.domain.entities.player import Player
from src.domain.entities.coach import Coach
from src.domain.entities.match import Match

from src.utils.resource_helper import resource_path

class AdminWindow:
    def __init__(self, club, logger, on_logout, on_save):
        self.club = club
        self.logger = logger
        self.on_logout = on_logout
        self.on_save = on_save
        
        self.root = tk.Tk()
        self.root.title("PuckPulse - Панель Администратора")
        
        try:
            self.root.iconbitmap(resource_path("logo.ico"))
        except:
            pass
            
        self.root.geometry("1024x768")
        self.root.configure(bg="#eef2f5") # nicer background
        
        # Styles
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabelframe", background="#ffffff", borderwidth=2, relief="groove")
        style.configure("TLabelframe.Label", font=("Segoe UI", 11, "bold"), background="#ffffff", foreground="#005b96")
        
        self.font_main = ("Segoe UI", 10)
        self.bg_color = "#eef2f5"
        
        self.setup_ui()

    def setup_ui(self):
        main_frame = tk.Frame(self.root, padx=20, pady=20, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True)

        header_frame = tk.Frame(main_frame, bg=self.bg_color)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(header_frame, text="Управление клубом", font=("Segoe UI", 16, "bold"), bg=self.bg_color, fg="#333333").pack(side=tk.LEFT)
        
        tk.Button(header_frame, text="Выйти", command=self.handle_logout, bg="#d9534f", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, padx=10, pady=5).pack(side=tk.RIGHT, padx=5)
        tk.Button(header_frame, text="Сохранить", command=self.on_save, bg="#5cb85c", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, padx=10, pady=5).pack(side=tk.RIGHT, padx=5)
        tk.Button(header_frame, text="Вернуть экипировку", command=self.open_return_window, bg="#0275d8", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, padx=10, pady=5).pack(side=tk.RIGHT, padx=5)
        tk.Button(header_frame, text="Выдать экипировку", command=self.open_issue_window, bg="#0275d8", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, padx=10, pady=5).pack(side=tk.RIGHT, padx=5)

        # Notebook for Players and Coaches
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)

        # Tab 1: Players
        self.player_tab = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.player_tab, text=" Игроки ")
        
        ps_top = tk.Frame(self.player_tab, padx=15, pady=10, bg="#ffffff")
        ps_top.pack(fill=tk.X)
        tk.Label(ps_top, text="Поиск:", bg="#ffffff", font=self.font_main).pack(side=tk.LEFT)
        self.search_player_entry = tk.Entry(ps_top, font=self.font_main, relief=tk.SOLID, bd=1)
        self.search_player_entry.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        self.search_player_entry.bind("<KeyRelease>", self.refresh_player_list)
        
        self.pos_var = tk.StringVar(value="Все")
        radios = [("Все", "Все"), ("Вратарь", "Вратарь"), ("Защитник", "Защитник"), ("Нападающий", "Нападающий")]
        for text, val in radios:
            tk.Radiobutton(ps_top, text=text, variable=self.pos_var, value=val, bg="#ffffff", command=self.refresh_player_list).pack(side=tk.LEFT, padx=5)
            
        self.player_listbox = tk.Listbox(self.player_tab, height=6, font=self.font_main, relief=tk.FLAT, bd=1, highlightbackground="#ccc")
        self.player_listbox.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        btn_view_p = tk.Frame(self.player_tab, bg="#ffffff")
        btn_view_p.pack(fill=tk.X, padx=15, pady=(0, 10))
        tk.Button(btn_view_p, text="Удалить", command=self.delete_player, bg="#d9534f", fg="white", font=("Segoe UI", 9, "bold"), relief=tk.FLAT).pack(side=tk.RIGHT, padx=2)
        tk.Button(btn_view_p, text="Редактировать", command=self.edit_player, bg="#f0ad4e", fg="white", font=("Segoe UI", 9, "bold"), relief=tk.FLAT).pack(side=tk.RIGHT, padx=2)
        tk.Button(btn_view_p, text="Профиль", command=self.view_player, bg="#17a2b8", fg="white", font=("Segoe UI", 9, "bold"), relief=tk.FLAT).pack(side=tk.RIGHT, padx=2)

        # Tab 2: Coaches
        self.coach_tab = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.coach_tab, text=" Тренеры ")
        
        cs_top = tk.Frame(self.coach_tab, padx=15, pady=10, bg="#ffffff")
        cs_top.pack(fill=tk.X)
        tk.Label(cs_top, text="Поиск:", bg="#ffffff", font=self.font_main).pack(side=tk.LEFT)
        self.search_coach_entry = tk.Entry(cs_top, font=self.font_main, relief=tk.SOLID, bd=1)
        self.search_coach_entry.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        self.search_coach_entry.bind("<KeyRelease>", self.refresh_coach_list)
        
        self.coach_listbox = tk.Listbox(self.coach_tab, height=6, font=self.font_main, relief=tk.FLAT, bd=1, highlightbackground="#ccc")
        self.coach_listbox.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        btn_view_c = tk.Frame(self.coach_tab, bg="#ffffff")
        btn_view_c.pack(fill=tk.X, padx=15, pady=(0, 10))
        tk.Button(btn_view_c, text="Удалить", command=self.delete_coach, bg="#d9534f", fg="white", font=("Segoe UI", 9, "bold"), relief=tk.FLAT).pack(side=tk.RIGHT, padx=2)
        tk.Button(btn_view_c, text="Редактировать", command=self.edit_coach, bg="#f0ad4e", fg="white", font=("Segoe UI", 9, "bold"), relief=tk.FLAT).pack(side=tk.RIGHT, padx=2)
        tk.Button(btn_view_c, text="Детали", command=self.view_coach, bg="#17a2b8", fg="white", font=("Segoe UI", 9, "bold"), relief=tk.FLAT).pack(side=tk.RIGHT, padx=2)

        # Bottom section: 3 columns
        bottom_frame = tk.Frame(main_frame, bg=self.bg_color)
        bottom_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # 2) GroupBox «Add»
        gb_add = ttk.LabelFrame(bottom_frame, text=" Добавление ")
        gb_add.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        inner_add = tk.Frame(gb_add, bg="#ffffff", padx=20, pady=15)
        inner_add.pack(fill=tk.BOTH, expand=True)
        
        tk.Button(inner_add, text="+ Игрок", command=self.open_add_player, bg="#f8f9fa", font=("Segoe UI", 10, "bold"), relief=tk.GROOVE, pady=8).pack(fill=tk.X, pady=5)
        tk.Button(inner_add, text="+ Тренер", command=self.open_add_coach, bg="#f8f9fa", font=("Segoe UI", 10, "bold"), relief=tk.GROOVE, pady=8).pack(fill=tk.X, pady=5)
        tk.Button(inner_add, text="+ Матч", command=self.open_add_match, bg="#f8f9fa", font=("Segoe UI", 10, "bold"), relief=tk.GROOVE, pady=8).pack(fill=tk.X, pady=5)

        # 3) GroupBox «Match Statistics»
        gb_match_stats = ttk.LabelFrame(bottom_frame, text=" Статистика матчей ")
        gb_match_stats.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        ms_top = tk.Frame(gb_match_stats, padx=15, pady=10, bg="#ffffff")
        ms_top.pack(fill=tk.X)
        tk.Label(ms_top, text="Поиск:", bg="#ffffff", font=self.font_main).pack(side=tk.LEFT)
        self.search_match_entry = tk.Entry(ms_top, font=self.font_main, relief=tk.SOLID, bd=1)
        self.search_match_entry.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        self.search_match_entry.bind("<KeyRelease>", self.refresh_match_list)
        
        inner_ms = tk.Frame(gb_match_stats, bg="#ffffff")
        inner_ms.pack(fill=tk.BOTH, expand=True)
        
        self.match_listbox = tk.Listbox(inner_ms, height=6, font=self.font_main, relief=tk.FLAT, bd=1, highlightbackground="#ccc")
        self.match_listbox.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        
        btn_match_frame = tk.Frame(inner_ms, bg="#ffffff")
        btn_match_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        tk.Button(btn_match_frame, text="Удалить", command=self.delete_match, bg="#d9534f", fg="white", font=("Segoe UI", 9, "bold"), relief=tk.FLAT).pack(side=tk.RIGHT, padx=2)
        tk.Button(btn_match_frame, text="Редактировать", command=self.edit_match, bg="#f0ad4e", fg="white", font=("Segoe UI", 9, "bold"), relief=tk.FLAT).pack(side=tk.RIGHT, padx=2)
        tk.Button(btn_match_frame, text="Смотреть", command=self.view_match, bg="#17a2b8", fg="white", font=("Segoe UI", 9, "bold"), relief=tk.FLAT).pack(side=tk.RIGHT, padx=2)

        # 4) GroupBox «Players Overdue»
        gb_overdue = ttk.LabelFrame(bottom_frame, text=" Игроки: Истекший срок/Дисквал. ")
        gb_overdue.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        inner_ov = tk.Frame(gb_overdue, bg="#ffffff")
        inner_ov.pack(fill=tk.BOTH, expand=True)
        self.overdue_listbox = tk.Listbox(inner_ov, height=6, font=self.font_main, relief=tk.FLAT, bd=1, highlightbackground="#ccc")
        self.overdue_listbox.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        self.refresh_player_list()
        self.refresh_coach_list()
        self.refresh_match_list()
        self.refresh_overdue_list()

    def refresh_player_list(self, event=None):
        self.player_listbox.delete(0, tk.END)
        pos = self.pos_var.get()
        search = self.search_player_entry.get().lower()
        
        self.displayed_players = []
        for p in self.club.players:
            if (pos == "Все" or p.position == pos) and (search in p.full_name.lower()):
                self.player_listbox.insert(tk.END, f"{p.full_name} ({p.position})")
                self.displayed_players.append(p)

    def refresh_coach_list(self, event=None):
        self.coach_listbox.delete(0, tk.END)
        search = self.search_coach_entry.get().lower()
        
        self.displayed_coaches = []
        for c in self.club.coaches:
            if search in c.full_name.lower():
                self.coach_listbox.insert(tk.END, f"{c.full_name} ({c.qualification})")
                self.displayed_coaches.append(c)

    def refresh_match_list(self, event=None):
        self.match_listbox.delete(0, tk.END)
        search = self.search_match_entry.get().lower()
        
        self.displayed_matches = []
        for m in self.club.matches:
            # Handle cases where home_team might not exist yet in old data
            h_team = getattr(m, 'home_team', 'Наша команда')
            title = f"{m.date} | {h_team} vs {m.opponent} ({m.home_score}:{m.away_score})"
            if search in title.lower():
                self.match_listbox.insert(tk.END, title)
                self.displayed_matches.append(m)

    def refresh_overdue_list(self):
        self.overdue_listbox.delete(0, tk.END)
        import datetime
        now = datetime.datetime.now()
        
        for p in self.club.players:
            reason = []
            # Check contract
            try:
                end_date = datetime.datetime.strptime(p.contract_end, "%Y-%m-%d")
                if end_date < now:
                    reason.append("Истек контракт")
            except:
                pass
            
            # Check disqualification
            if p.is_disqualified:
                reason.append("Дисквалификация")
                
            if reason:
                self.overdue_listbox.insert(tk.END, f"{p.full_name} ({', '.join(reason)})")

    def view_player(self):
        idx = self.player_listbox.curselection()
        if not idx: return
        player = self.displayed_players[idx[0]]
        PlayerDetailsWindow(self.root, player, self.club.equipment, self.update_player_stats)

    def edit_player(self):
        idx = self.player_listbox.curselection()
        if not idx: 
            messagebox.showwarning("Внимание", "Выберите игрока")
            return
        player = self.displayed_players[idx[0]]
        AddPlayerWindow(self.root, self.edit_player_callback, player=player)

    def delete_player(self):
        idx = self.player_listbox.curselection()
        if not idx: return
        player = self.displayed_players[idx[0]]
        if messagebox.askyesno("Подтверждение", f"Удалить игрока {player.full_name}?"):
            self.club.players.remove(player)
            self.logger.log("admin", f"Удален игрок {player.person_id}")
            self.refresh_player_list()
            self.refresh_overdue_list()

    def view_coach(self):
        idx = self.coach_listbox.curselection()
        if not idx: return
        coach = self.displayed_coaches[idx[0]]
        msg = f"ФИО: {coach.full_name}\nВозраст: {coach.age}\nКвалификация: {coach.qualification}\nОпыт: {coach.experience_years} лет\nКоманда: {coach.team or 'Нет'}\nТелефон: {coach.phone}"
        messagebox.showinfo("Детали тренера", msg)

    def edit_coach(self):
        idx = self.coach_listbox.curselection()
        if not idx: 
            messagebox.showwarning("Внимание", "Выберите тренера")
            return
        coach = self.displayed_coaches[idx[0]]
        AddCoachWindow(self.root, self.edit_coach_callback, coach=coach)

    def delete_coach(self):
        idx = self.coach_listbox.curselection()
        if not idx: return
        coach = self.displayed_coaches[idx[0]]
        if messagebox.askyesno("Подтверждение", f"Удалить тренера {coach.full_name}?"):
            self.club.coaches.remove(coach)
            self.logger.log("admin", f"Удален тренер {coach.person_id}")
            self.refresh_coach_list()

    def view_match(self):
        idx = self.match_listbox.curselection()
        if not idx: return
        match = self.displayed_matches[idx[0]]
        messagebox.showinfo("Детали матча", f"ID: {match.match_id}\nДата: {match.date}\nСоперник: {match.opponent}\nСчет: {match.home_score}:{match.away_score}\nМесто: {match.location}\nУчастников: {len(match.participants)}")

    def edit_match(self):
        idx = self.match_listbox.curselection()
        if not idx: 
            messagebox.showwarning("Внимание", "Выберите матч для редактирования")
            return
        match = self.displayed_matches[idx[0]]
        AddMatchWindow(self.root, self.edit_match_callback, match=match)

    def delete_match(self):
        idx = self.match_listbox.curselection()
        if not idx: 
            messagebox.showwarning("Внимание", "Выберите матч для удаления")
            return
        match = self.displayed_matches[idx[0]]
        if messagebox.askyesno("Подтверждение", f"Вы действительно хотите удалить матч vs {match.opponent}?"):
            self.club.matches.remove(match)
            self.logger.log("admin", f"Удален матч {match.match_id}")
            self.refresh_match_list()

    def open_add_player(self):
        AddPlayerWindow(self.root, self.add_player_callback)

    def add_player_callback(self, data):
        new_p = Player(
            data["id"], 
            data["full_name"], 
            data["age"], 
            data["position"], 
            data["number"],
            data.get("goals", 0),
            data.get("assists", 0),
            data.get("penalty_minutes", 0),
            data.get("contract_end", "2025-01-01"),
            data.get("is_disqualified", False)
        )
        self.club.players.append(new_p)
        self.logger.log("admin", f"Добавлен игрок {new_p.full_name}")
        self.refresh_player_list()
        self.refresh_overdue_list()

    def edit_player_callback(self, data):
        for p in self.club.players:
            if p.person_id == data["id"]:
                p.full_name = data["full_name"]
                p.position = data["position"]
                p.age = int(data["age"])
                p.number = int(data["number"])
                p.goals = int(data["goals"])
                p.assists = int(data["assists"])
                p.penalty_minutes = int(data["penalty_minutes"])
                p.contract_end = data["contract_end"]
                p.is_disqualified = data["is_disqualified"]
                self.logger.log("admin", f"Отредактирован игрок {p.person_id}")
                messagebox.showinfo("Успех", "Данные игрока обновлены")
                self.refresh_player_list()
                self.refresh_overdue_list()
                break

    def update_player_stats(self, p_id, stats):
        for p in self.club.players:
            if p.person_id == p_id:
                p.update_stats(stats)
                self.logger.log("admin", f"Обновлена статистика для {p.full_name}")
                break
        self.refresh_player_list()

    def open_issue_window(self):
        IssueEquipmentWindow(self.root, self.club, self.issue_callback)

    def open_return_window(self):
        from src.presentation.windows.return_equipment_window import ReturnEquipmentWindow
        ReturnEquipmentWindow(self.root, self.club.equipment, self.return_callback)

    def issue_callback(self, item, date, p_id):
        from src.domain.entities.issued_equipment import IssuedEquipment
        new_e = IssuedEquipment(item, date, p_id)
        self.club.equipment.append(new_e)
        self.logger.log("admin", f"Выдана экипировка {item} игроку {p_id}")
        messagebox.showinfo("Успех", f"Выдано: {item}")

    def return_callback(self, equipment_idx):
        if 0 <= equipment_idx < len(self.club.equipment):
            e = self.club.equipment.pop(equipment_idx)
            self.logger.log("admin", f"Возврат {e.equipment_name} от {e.player_id}")
            messagebox.showinfo("Успех", f"Экипировка возвращена: {e.equipment_name}")

    def open_add_coach(self):
        AddCoachWindow(self.root, self.add_coach_callback)

    def add_coach_callback(self, data):
        new_c = Coach(data["id"], data["name"], int(data["age"]), data["qual"], int(data["exp"]), data["phone"])
        self.club.coaches.append(new_c)
        self.logger.log("admin", f"Добавлен тренер {new_c.full_name}")
        messagebox.showinfo("Успех", f"Тренер {new_c.full_name} добавлен")
        self.refresh_coach_list()

    def edit_coach_callback(self, data):
        for c in self.club.coaches:
            if c.person_id == data["id"]:
                c.full_name = data["name"]
                c.age = int(data["age"])
                c.qualification = data["qual"]
                c.experience_years = int(data["exp"])
                c.team = data["team"]
                c.phone = data["phone"]
                self.logger.log("admin", f"Отредактирован тренер {c.person_id}")
                messagebox.showinfo("Успех", "Данные тренера обновлены")
                self.refresh_coach_list()
                break

    def open_add_match(self):
        AddMatchWindow(self.root, self.add_match_callback)

    def add_match_callback(self, data):
        new_m = Match(data["id"], data["date"], data["home_team"], data["opponent"], int(data["h_score"]), int(data["a_score"]), data.get("location", ""))
        
        # Parse participants
        p_list_str = data.get("players_list", "")
        if p_list_str:
            ids = [i.strip() for i in p_list_str.split(",") if i.strip()]
            for p_id in ids:
                found = False
                for p in self.club.players:
                    if p.person_id == p_id:
                        new_m.participants.append(p)
                        found = True
                        break
        
        self.club.matches.append(new_m)
        self.logger.log("admin", f"Добавлен матч vs {new_m.opponent} (участников: {len(new_m.participants)})")
        messagebox.showinfo("Успех", f"Матч добавлен")
        self.refresh_match_list()

    def edit_match_callback(self, data):
        # Find existing match
        for m in self.club.matches:
            if m.match_id == data["id"]:
                m.date = data["date"]
                m.home_team = data["home_team"]
                m.opponent = data["opponent"]
                m.home_score = data["h_score"]
                m.away_score = data["a_score"]
                m.location = data.get("location", "")
                m.participants = [] # Re-fill participants
                p_list_str = data.get("players_list", "")
                if p_list_str:
                    ids = [i.strip() for i in p_list_str.split(",") if i.strip()]
                    for p_id in ids:
                        for p in self.club.players:
                            if p.person_id == p_id:
                                m.participants.append(p)
                                break
                
                self.logger.log("admin", f"Отредактирован матч {m.match_id}")
                messagebox.showinfo("Успех", "Данные матча обновлены")
                self.refresh_match_list()
                break

    def handle_logout(self):
        self.root.destroy()
        self.on_logout()

    def run(self):
        self.root.mainloop()
