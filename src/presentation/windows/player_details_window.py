import tkinter as tk
from tkinter import messagebox

class PlayerDetailsWindow:
    def __init__(self, parent, player, equipment, on_edit_stats):
        self.player = player
        self.on_edit_stats = on_edit_stats
        
        self.root = tk.Toplevel(parent)
        self.root.title(f"Выбранный игрок: {player.full_name}")
        self.root.geometry("450x550")
        self.root.configure(bg="#f8f9fa")
        
        # Info
        info_frame = tk.Frame(self.root, bg="white", padx=20, pady=20, relief=tk.GROOVE, bd=1)
        info_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        tk.Label(info_frame, text="Информация об игроке", bg="white", font=("Segoe UI", 16, "bold")).pack(pady=(0, 15))
        
        status_text = "Дисквалифицирован" if player.is_disqualified else "Активен"
        fields = [
            ("ФИО", player.full_name),
            ("Амплуа", player.position),
            ("Возраст", str(player.age)),
            ("Игровой номер", str(player.number)),
            ("Статистика за сезон", f"Г: {player.goals}, П: {player.assists}, Штр: {player.penalty_minutes} мин."),
            ("Контракт до", player.contract_end),
            ("Статус", status_text)
        ]
        
        for label, val in fields:
            row = tk.Frame(info_frame, bg="white", pady=5)
            row.pack(fill=tk.X)
            tk.Label(row, text=f"{label}: ", font=("Segoe UI", 10, "bold"), bg="white", width=25, anchor="w").pack(side=tk.LEFT)
            tk.Label(row, text=val, font=("Segoe UI", 10), bg="white").pack(side=tk.LEFT)

        # Buttons
        btn_frame = tk.Frame(self.root, bg="#f8f9fa", pady=15)
        btn_frame.pack(fill=tk.X, padx=15)
        
        tk.Button(btn_frame, text="Обновить стат.", command=self.edit_stats_prompt, bg="#0d6efd", fg="white", font=("Segoe UI", 11)).pack(side=tk.LEFT, expand=True, padx=5)
        tk.Button(btn_frame, text="Контракт", command=lambda: messagebox.showinfo("Контракт", f"Контракт для {player.full_name}"), bg="#198754", fg="white", font=("Segoe UI", 11)).pack(side=tk.LEFT, expand=True, padx=5)
        tk.Button(btn_frame, text="Закрыть", command=self.root.destroy, bg="#6c757d", fg="white", font=("Segoe UI", 11)).pack(side=tk.RIGHT, expand=True, padx=5)

    def edit_stats_prompt(self):
        edit_win = tk.Toplevel(self.root)
        edit_win.title("Редактировать статистику")
        edit_win.geometry("300x250")
        
        tk.Label(edit_win, text="Голы:").pack()
        g_e = tk.Entry(edit_win)
        g_e.insert(0, str(self.player.goals))
        g_e.pack(pady=5)
        
        tk.Label(edit_win, text="Пасы:").pack()
        a_e = tk.Entry(edit_win)
        a_e.insert(0, str(self.player.assists))
        a_e.pack(pady=5)
        
        tk.Label(edit_win, text="Штраф:").pack()
        p_e = tk.Entry(edit_win)
        p_e.insert(0, str(self.player.penalty_minutes))
        p_e.pack(pady=5)
        
        def save():
            try:
                data = {
                    "goals": int(g_e.get()),
                    "assists": int(a_e.get()),
                    "penalty_minutes": int(p_e.get())
                }
                self.on_edit_stats(self.player.person_id, data)
                messagebox.showinfo("Успех", "Статистика обновлена", parent=edit_win)
                self.root.destroy()
            except ValueError:
                messagebox.showerror("Ошибка", "Введите числа", parent=edit_win)
                
        tk.Button(edit_win, text="Сохранить", command=save, bg="#198754", fg="white").pack(pady=15)

