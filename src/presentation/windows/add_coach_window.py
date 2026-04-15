import tkinter as tk
from tkinter import messagebox

class AddCoachWindow:
    def __init__(self, parent, on_submit, coach=None):
        self.on_submit = on_submit
        self.coach = coach
        self.root = tk.Toplevel(parent)
        self.root.title("PuckPulse - Редактировать тренера" if coach else "PuckPulse - Добавить тренера")
        self.root.geometry("450x650")
        self.root.configure(bg="#f8f9fa")
        self.root.resizable(False, False)
        
        self.font = ("Segoe UI", 10)
        
        frame = tk.Frame(self.root, bg="white", padx=20, pady=20, relief=tk.GROOVE, bd=1)
        frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=380)
        
        title_text = "Редактирование тренера" if coach else "Новый тренер"
        tk.Label(frame, text=title_text, bg="white", font=("Segoe UI", 14, "bold")).pack(pady=(0, 15))
        
        self.entries = {}
        fields = [
            ("ID тренера", "id"),
            ("ФИО", "name"),
            ("Возраст", "age"),
            ("Квалификация", "qual"),
            ("Опыт работы (лет)", "exp"),
            ("Закрепленная команда", "team"),
            ("Контактный телефон", "phone")
        ]
        
        for label, key in fields:
            tk.Label(frame, text=label, bg="white", font=self.font).pack(anchor=tk.W)
            e = tk.Entry(frame, font=self.font, relief=tk.SOLID, bd=1)
            e.pack(fill=tk.X, pady=(2, 8))
            self.entries[key] = e

        if coach:
            self.entries["id"].insert(0, coach.person_id)
            self.entries["id"].config(state='disabled')
            self.entries["name"].insert(0, coach.full_name)
            self.entries["age"].insert(0, str(coach.age))
            self.entries["qual"].insert(0, coach.qualification)
            self.entries["exp"].insert(0, str(coach.experience_years))
            if coach.team: self.entries["team"].insert(0, coach.team)
            self.entries["phone"].insert(0, coach.phone)

        btn_label = "Сохранить" if coach else "Добавить"
        btn_frame = tk.Frame(frame, bg="white")
        btn_frame.pack(fill=tk.X, pady=(15, 0))
        tk.Button(btn_frame, text=btn_label, command=self.submit, bg="#198754", fg="white", font=("Segoe UI", 11, "bold"), relief=tk.FLAT, width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Выход", command=self.root.destroy, bg="#6c757d", fg="white", font=("Segoe UI", 11, "bold"), relief=tk.FLAT, width=12).pack(side=tk.RIGHT, padx=5)

    def submit(self):
        data = {k: v.get() for k, v in self.entries.items()}
        if self.coach: data["id"] = self.coach.person_id

        if not all(data.values()):
            messagebox.showwarning("Ошибка", "Заполните все поля")
            return
        
        try:
            data["exp"] = int(data["exp"])
            data["age"] = int(data["age"])
        except ValueError:
            messagebox.showerror("Ошибка", "Опыт работы и возраст должны быть числами")
            return
            
        self.on_submit(data)
        self.root.destroy()


