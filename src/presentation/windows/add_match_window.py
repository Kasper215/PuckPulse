import tkinter as tk
from tkinter import messagebox

class AddMatchWindow:
    def __init__(self, parent, on_submit, match=None):
        self.on_submit = on_submit
        self.match = match
        self.root = tk.Toplevel(parent)
        self.root.title("PuckPulse - Редактировать матч" if match else "PuckPulse - Запланировать матч")
        self.root.geometry("450x650")
        self.root.configure(bg="#f8f9fa")
        self.root.resizable(False, False)
        
        frame = tk.Frame(self.root, bg="white", padx=20, pady=20, relief=tk.GROOVE, bd=1)
        frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=380)
        
        title_text = "Редактирование матча" if match else "Добавление матча"
        tk.Label(frame, text=title_text, bg="white", font=("Segoe UI", 14, "bold")).pack(pady=(0, 20))
        
        self.entries = {}
        fields = [
            ("ID матча", "id"),
            ("Дата проведения", "date"),
            ("Наша команда", "home_team"),
            ("Соперник", "opponent"),
            ("Счет (Свои/Соперник)", "score"),
            ("Место проведения (дома/в гостях)", "location"),
            ("Список игроков (через запятую)", "players_list")
        ]
        
        self.font = ("Segoe UI", 10)
        
        for label, key in fields:
            tk.Label(frame, text=label, bg="white", font=self.font).pack(anchor=tk.W)
            e = tk.Entry(frame, font=self.font, relief=tk.SOLID, bd=1)
            e.pack(fill=tk.X, pady=(2, 8))
            self.entries[key] = e
            
        # Pre-fill data if editing
        if match:
            self.entries["id"].insert(0, match.match_id)
            self.entries["id"].config(state='disabled') # Don't allow ID change
            self.entries["date"].insert(0, match.date)
            self.entries["home_team"].insert(0, getattr(match, 'home_team', 'Наша команда'))
            self.entries["opponent"].insert(0, match.opponent)
            self.entries["score"].insert(0, f"{match.home_score}/{match.away_score}")
            # Location and players list need to be prefilled if stored
            if hasattr(match, 'location'): self.entries["location"].insert(0, match.location)
            p_ids = [p.person_id for p in match.participants]
            self.entries["players_list"].insert(0, ",".join(p_ids))

        btn_label = "Сохранить" if match else "Добавить"
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        tk.Button(btn_frame, text=btn_label, command=self.submit, bg="#0d6efd", fg="white", font=("Segoe UI", 11, "bold"), relief=tk.FLAT, width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Выход", command=self.root.destroy, bg="#6c757d", fg="white", font=("Segoe UI", 11, "bold"), relief=tk.FLAT, width=12).pack(side=tk.RIGHT, padx=5)

    def submit(self):
        data = {k: v.get() for k, v in self.entries.items()}
        # If disabled, v.get() might be empty or we need to get it from match
        if self.match:
            data["id"] = self.match.match_id

        if not all([data["id"], data["date"], data["home_team"], data["opponent"], data["score"]]):
            messagebox.showwarning("Ошибка", "Заполните обязательные поля")
            return
            
        score_split = data["score"].split("/")
        if len(score_split) != 2:
            messagebox.showerror("Ошибка", "Счет должен быть в формате Свои/Соперник")
            return
        
        try:
            data["h_score"] = int(score_split[0].strip())
            data["a_score"] = int(score_split[1].strip())
        except ValueError:
            messagebox.showerror("Ошибка", "Очки должны быть числами")
            return
            
        self.on_submit(data)
        self.root.destroy()

