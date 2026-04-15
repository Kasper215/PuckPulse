import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

class AddPlayerWindow:
    def __init__(self, parent, on_submit, player=None):
        self.on_submit = on_submit
        self.player = player
        self.root = tk.Toplevel(parent)
        self.root.title("PuckPulse - Редактировать игрока" if player else "PuckPulse - Добавить игрока")
        self.root.geometry("450x700")
        self.root.configure(bg="#f8f9fa")
        self.root.resizable(False, False)
        
        self.font = ("Segoe UI", 10)
        
        # Form
        frame = tk.Frame(self.root, bg="white", padx=20, pady=20, relief=tk.GROOVE, bd=1)
        frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=380)
        
        title_text = "Редактирование игрока" if player else "Добавление игрока"
        tk.Label(frame, text=title_text, bg="white", font=("Segoe UI", 14, "bold")).pack(pady=(0, 10))
        
        # fields generator
        self.entries = {}

        fields = [
            ("ID игрока", "id"),
            ("ФИО", "full_name"),
            ("Амплуа (Вратарь/Защитник/Нападающий)", "position"),
            ("Возраст", "age"),
            ("Игровой номер", "number"),
            ("Голы", "goals"),
            ("Передачи", "assists"),
            ("Штрафные минуты", "penalty_minutes"),
            ("Контракт до (ГГГГ-ММ-ДД)", "contract_end")
        ]
        
        for label, key in fields:
            tk.Label(frame, text=label, bg="white", font=self.font).pack(anchor=tk.W)
            entry = tk.Entry(frame, font=self.font, relief=tk.SOLID, bd=1)
            entry.pack(fill=tk.X, pady=(2, 8))
            self.entries[key] = entry
            
        self.disq_var = tk.BooleanVar()
        tk.Checkbutton(frame, text="Дисквалифицирован", variable=self.disq_var, bg="white", font=self.font).pack(anchor=tk.W)

        if player:
            self.entries["id"].insert(0, player.person_id)
            self.entries["id"].config(state='disabled')
            self.entries["full_name"].insert(0, player.full_name)
            self.entries["position"].insert(0, player.position)
            self.entries["age"].insert(0, str(player.age))
            self.entries["number"].insert(0, str(player.number))
            self.entries["goals"].insert(0, str(player.goals))
            self.entries["assists"].insert(0, str(player.assists))
            self.entries["penalty_minutes"].insert(0, str(player.penalty_minutes))
            self.entries["contract_end"].insert(0, player.contract_end)
            self.disq_var.set(player.is_disqualified)

        # buttons
        btn_label = "Сохранить" if player else "Добавить"
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        tk.Button(btn_frame, text=btn_label, command=self.submit, bg="#0d6efd", fg="white", font=("Segoe UI", 11, "bold"), relief=tk.FLAT, width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Выход", command=self.root.destroy, bg="#6c757d", fg="white", font=("Segoe UI", 11, "bold"), relief=tk.FLAT, width=12).pack(side=tk.RIGHT, padx=5)

    def submit(self):
        data = {k: v.get() for k, v in self.entries.items()}
        if self.player: data["id"] = self.player.person_id

        if not all(data.values()):
            messagebox.showwarning("Внимание", "Заполните все поля")
            return
        
        try:
            data["age"] = int(data["age"])
            data["number"] = int(data["number"])
            data["goals"] = int(data["goals"])
            data["assists"] = int(data["assists"])
            data["penalty_minutes"] = int(data["penalty_minutes"])
            data["is_disqualified"] = self.disq_var.get()
            self.on_submit(data)
            self.root.destroy()
        except ValueError:
            messagebox.showerror("Ошибка", "Числовые поля заполнены неверно")
