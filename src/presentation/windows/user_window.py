import tkinter as tk
from tkinter import ttk, messagebox
import os

class UserWindow:
    def __init__(self, club, current_user, on_logout):
        self.club = club
        self.current_user = current_user
        self.on_logout = on_logout
        
        self.root = tk.Tk()
        self.root.title("PuckPulse - Панель Тренера")
        self.root.geometry("1024x768")
        
        self.bg_color = "#eef2f5"
        self.root.configure(bg=self.bg_color)
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TLabelframe", background="#ffffff", borderwidth=2, relief="groove")
        style.configure("TLabelframe.Label", font=("Segoe UI", 11, "bold"), background="#ffffff", foreground="#005b96")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=25)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#f0f2f5")

        self.setup_ui()

    def setup_ui(self):
        main_frame = tk.Frame(self.root, padx=20, pady=20, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True)

        header_frame = tk.Frame(main_frame, bg=self.bg_color)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        tk.Label(header_frame, text=f"Тренер: {self.current_user.username}", bg=self.bg_color, fg="#333333", font=("Segoe UI", 16, "bold")).pack(side=tk.LEFT)
        tk.Button(header_frame, text="Выход", command=self.handle_logout, bg="#d9534f", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, padx=15, pady=5).pack(side=tk.RIGHT)

        top_frame = tk.Frame(main_frame, bg=self.bg_color)
        top_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # 1) GroupBox «Team Roster»
        gb_roster = ttk.LabelFrame(top_frame, text=" Состав команды ")
        gb_roster.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        inner_rost = tk.Frame(gb_roster, bg="#ffffff", padx=15, pady=15)
        inner_rost.pack(fill=tk.BOTH, expand=True)
        self.roster_listbox = tk.Listbox(inner_rost, font=("Segoe UI", 10), relief=tk.FLAT, bd=1, highlightbackground="#ccc")
        self.roster_listbox.pack(fill=tk.BOTH, expand=True)
        
        # 2) GroupBox «Match Schedule»
        gb_schedule = ttk.LabelFrame(top_frame, text=" Расписание матчей ")
        gb_schedule.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        inner_sch = tk.Frame(gb_schedule, bg="#ffffff", padx=15, pady=15)
        inner_sch.pack(fill=tk.BOTH, expand=True)
        self.schedule_listbox = tk.Listbox(inner_sch, font=("Segoe UI", 10), relief=tk.FLAT, bd=1, highlightbackground="#ccc")
        self.schedule_listbox.pack(fill=tk.BOTH, expand=True)

        bottom_frame = tk.Frame(main_frame, bg=self.bg_color)
        bottom_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # 3) GroupBox «Player Stats»
        gb_stats = ttk.LabelFrame(bottom_frame, text=" Статистика игроков ")
        gb_stats.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        inner_st = tk.Frame(gb_stats, bg="#ffffff", padx=15, pady=15)
        inner_st.pack(fill=tk.BOTH, expand=True)
        
        sort_frame = tk.Frame(inner_st, bg="#ffffff")
        sort_frame.pack(fill=tk.X, pady=(0, 10))
        tk.Label(sort_frame, text="Сортировка:", bg="#ffffff", font=("Segoe UI", 10)).pack(side=tk.LEFT)
        self.sort_var = tk.StringVar(value="Голы")
        for val in ["Голы", "Пасы", "Очки", "Штрафы"]:
            tk.Radiobutton(sort_frame, text=val, variable=self.sort_var, value=val, command=self.refresh_stats, bg="#ffffff", font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=5)

        self.stats_tree = ttk.Treeview(inner_st, columns=("Name", "Goals", "Assists", "Points", "Penalty"), show="headings")
        self.stats_tree.heading("Name", text="Имя")
        self.stats_tree.heading("Goals", text="Голы")
        self.stats_tree.heading("Assists", text="Пасы")
        self.stats_tree.heading("Points", text="Очки")
        self.stats_tree.heading("Penalty", text="Штраф (мин)")
        self.stats_tree.column("Name", width=150)
        self.stats_tree.column("Goals", width=50, anchor=tk.CENTER)
        self.stats_tree.column("Assists", width=50, anchor=tk.CENTER)
        self.stats_tree.column("Points", width=50, anchor=tk.CENTER)
        self.stats_tree.column("Penalty", width=80, anchor=tk.CENTER)
        self.stats_tree.pack(fill=tk.BOTH, expand=True)

        # 4) GroupBox «Game Report»
        gb_report = ttk.LabelFrame(bottom_frame, text=" Отчет по матчам ")
        gb_report.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(10, 0))
        inner_rep = tk.Frame(gb_report, bg="#ffffff", padx=20, pady=20)
        inner_rep.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(inner_rep, text="Экспорт результатов матчей\nв текстовый файл", bg="#ffffff", font=("Segoe UI", 11), fg="#555").pack(pady=(20, 20))
        tk.Button(inner_rep, text="Создать и экспортировать отчет", command=self.generate_report, bg="#5cb85c", fg="white", font=("Segoe UI", 11, "bold"), relief=tk.FLAT, pady=10).pack(fill=tk.X)

        self.refresh_roster()
        self.refresh_schedule()
        self.refresh_stats()

    def refresh_roster(self):
        self.roster_listbox.delete(0, tk.END)
        for p in self.club.players:
            self.roster_listbox.insert(tk.END, f"#{p.number} {p.full_name} ({p.position})")

    def refresh_schedule(self):
        self.schedule_listbox.delete(0, tk.END)
        for m in self.club.matches:
            self.schedule_listbox.insert(tk.END, f"{m.date} - vs {m.opponent} [{m.home_score}:{m.away_score}]")

    def refresh_stats(self):
        for item in self.stats_tree.get_children():
            self.stats_tree.delete(item)
            
        sort_by = self.sort_var.get()
        players = list(self.club.players)
        
        if sort_by == "Голы":
            players.sort(key=lambda x: x.goals, reverse=True)
        elif sort_by == "Пасы":
            players.sort(key=lambda x: x.assists, reverse=True)
        elif sort_by == "Очки":
            players.sort(key=lambda x: x.goals + x.assists, reverse=True)
        elif sort_by == "Штрафы":
            players.sort(key=lambda x: x.penalty_minutes, reverse=True)
            
        for p in players:
            pts = p.goals + p.assists
            self.stats_tree.insert("", tk.END, values=(p.full_name, p.goals, p.assists, pts, p.penalty_minutes))

    def generate_report(self):
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write("СВОДНЫЙ ОТЧЕТ ХОККЕЙНОГО КЛУБА\n")
                    f.write("="*30 + "\n\n")
                    
                    f.write("РЕЗУЛЬТАТЫ МАТЧЕЙ:\n")
                    f.write("-" * 20 + "\n")
                    for m in self.club.matches:
                        f.write(f"{m.date} | Соперник: {m.opponent} | Счет: {m.home_score}:{m.away_score}\n")
                    
                    f.write("\nСТАТИСТИКА ИГРОКОВ:\n")
                    f.write("-" * 20 + "\n")
                    for p in self.club.players:
                        pts = p.goals + p.assists
                        f.write(f"{p.full_name} (#{p.number}) | Г: {p.goals} | П: {p.assists} | Очки: {pts} | Штраф: {p.penalty_minutes} мин.\n")
                    
                    f.write("\n\nОтчет сформирован автоматически системой PuckPulse.\n")
                
                messagebox.showinfo("Успех", f"Отчет успешно сохранен в:\n{path}")
            except Exception as e:
                messagebox.showerror("Ошибка сохранения", f"Не удалось сохранить файл: {e}")

    def handle_logout(self):
        self.root.destroy()
        self.on_logout()

    def run(self):
        self.root.mainloop()
