import tkinter as tk
from tkinter import messagebox

class RegisterWindow:
    def __init__(self, auth_service, on_back, club=None):
        self.auth_service = auth_service
        self.on_back = on_back
        self.club = club
        
        self.root = tk.Tk()
        self.root.title("PuckPulse - Регистрация")
        self.root.geometry("450x600")
        self.root.resizable(False, False)
        
        self.bg_color = "#f4f7f6"
        self.card_color = "#ffffff"
        self.accent_color = "#198754" # Green for registration
        self.font_main = ("Segoe UI", 11)
        self.font_header = ("Comic Sans MS", 26, "italic")
        
        self.root.configure(bg=self.bg_color)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        card = tk.Frame(self.root, bg=self.card_color, padx=40, pady=30, bd=1, relief=tk.SOLID)
        card.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=380, height=520)
        
        tk.Label(card, text="Регистрация", bg=self.card_color, fg=self.accent_color, font=self.font_header).pack(pady=(0, 20))
        
        tk.Label(card, text="Логин", bg=self.card_color, font=("Segoe UI", 10, "bold")).pack(anchor=tk.W)
        self.entry_login = tk.Entry(card, font=self.font_main, bg="#f0f2f5", relief=tk.FLAT, bd=5)
        self.entry_login.pack(fill=tk.X, pady=(5, 15))
        
        tk.Label(card, text="Пароль", bg=self.card_color, font=("Segoe UI", 10, "bold")).pack(anchor=tk.W)
        self.entry_pass = tk.Entry(card, show="*", font=self.font_main, bg="#f0f2f5", relief=tk.FLAT, bd=5)
        self.entry_pass.pack(fill=tk.X, pady=(5, 15))
        
        tk.Label(card, text="Выберите роль", bg=self.card_color, font=("Segoe UI", 10, "bold")).pack(anchor=tk.W)
        self.role_var = tk.StringVar(value="coach")
        role_frame = tk.Frame(card, bg=self.card_color)
        role_frame.pack(fill=tk.X, pady=10)
        tk.Radiobutton(role_frame, text="Тренер", variable=self.role_var, value="coach", bg=self.card_color, font=("Segoe UI", 10)).pack(side=tk.LEFT)
        tk.Radiobutton(role_frame, text="Админ", variable=self.role_var, value="admin", bg=self.card_color, font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=20)
        
        tk.Button(card, text="Зарегистрироваться", command=self.handle_register, bg=self.accent_color, 
                  fg="white", font=("Segoe UI", 11, "bold"), relief=tk.FLAT, cursor="hand2", pady=10).pack(fill=tk.X, pady=(20, 10))
        
        tk.Button(card, text="Вернуться к входу", command=self.go_back, bg=self.card_color, 
                  fg="#555", font=("Segoe UI", 10, "underline"), relief=tk.FLAT, cursor="hand2").pack(fill=tk.X)

    def on_close(self):
        import sys
        self.root.destroy()
        sys.exit(0)

    def go_back(self):
        self.root.destroy()
        self.on_back()

    def handle_register(self):
        login = self.entry_login.get().strip()
        password = self.entry_pass.get().strip()
        role = self.role_var.get()
        if not login or not password:
            messagebox.showwarning("Внимание", "Заполните все поля")
            return
        
        new_user = self.auth_service.register(login, password, role)
        if new_user:
            if role == "coach" and self.club:
                from src.domain.entities.coach import Coach
                import random
                # Create a coach entity for the new user
                new_coach = Coach(login, login, random.randint(25, 60), "Level 1", 0, "N/A")
                self.club.coaches.append(new_coach)
            
            messagebox.showinfo("Успех", f"Пользователь {login} ({role}) успешно зарегистрирован!")
            self.go_back()
        else:
            messagebox.showerror("Ошибка", "Пользователь уже зарегистрирован!")

    def run(self):
        self.root.mainloop()
