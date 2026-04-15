import tkinter as tk
from tkinter import messagebox
from src.utils.resource_helper import resource_path

class LoginWindow:
    def __init__(self, auth_service, on_success, club=None):
        self.auth_service = auth_service
        self.on_success = on_success
        self.club = club
        
        self.root = tk.Tk()
        self.root.title("PuckPulse - Авторизация")
        self.root.geometry("450x550")
        self.root.resizable(False, False)
        
        # Set icon
        try:
            self.root.iconbitmap(resource_path("logo.ico"))
        except:
            pass
        
        self.bg_color = "#f4f7f6"
        self.card_color = "#ffffff"
        self.accent_color = "#005b96"
        self.font_main = ("Segoe UI", 11)
        self.font_header = ("Comic Sans MS", 26, "italic")
        
        self.root.configure(bg=self.bg_color)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Center card
        card = tk.Frame(self.root, bg=self.card_color, padx=40, pady=40, bd=1, relief=tk.SOLID)
        card.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=380, height=450)
        
        tk.Label(card, text="Авторизация", bg=self.card_color, fg=self.accent_color, font=self.font_header).pack(pady=(0, 30))
        
        tk.Label(card, text="Логин", bg=self.card_color, font=("Segoe UI", 10, "bold")).pack(anchor=tk.W)
        self.entry_login = tk.Entry(card, font=self.font_main, bg="#f0f2f5", relief=tk.FLAT, bd=5)
        self.entry_login.pack(fill=tk.X, pady=(5, 20))
        
        tk.Label(card, text="Пароль", bg=self.card_color, font=("Segoe UI", 10, "bold")).pack(anchor=tk.W)
        self.entry_pass = tk.Entry(card, show="*", font=self.font_main, bg="#f0f2f5", relief=tk.FLAT, bd=5)
        self.entry_pass.pack(fill=tk.X, pady=(5, 5))
        
        self.show_pass_var = tk.BooleanVar(value=True)
        tk.Checkbutton(card, text="Скрыть пароль", variable=self.show_pass_var, 
                       command=self.toggle_pass, bg=self.card_color, font=("Segoe UI", 9)).pack(anchor=tk.E)
        
        tk.Button(card, text="Войти", command=self.handle_login, bg=self.accent_color, 
                  fg="white", font=("Segoe UI", 12, "bold"), relief=tk.FLAT, cursor="hand2", pady=10).pack(fill=tk.X, pady=(30, 10))
        
        tk.Button(card, text="Создать аккаунт", command=self.open_register, bg=self.card_color, 
                  fg=self.accent_color, font=("Segoe UI", 10, "underline"), relief=tk.FLAT, cursor="hand2").pack(fill=tk.X)

    def on_close(self):
        import sys
        self.root.destroy()
        sys.exit(0)

    def toggle_pass(self):
        self.entry_pass.config(show="*" if self.show_pass_var.get() else "")

    def handle_login(self):
        if self.auth_service.login(self.entry_login.get(), self.entry_pass.get()):
            user = self.auth_service.current_user
            messagebox.showinfo("Успех", f"Добро пожаловать, {user.username}!")
            self.root.destroy()
            self.on_success(user)
        else:
            messagebox.showerror("Ошибка", "Неверный логин или пароль")

    def open_register(self):
        from src.presentation.windows.register_window import RegisterWindow
        self.root.destroy()
        reg_win = RegisterWindow(self.auth_service, self.go_to_login, club=self.club)
        reg_win.run()

    def go_to_login(self):
        # This is a bit recursive in logic but works for the flow in main.py if handled there
        # but here we can just restart the login window flow
        self.__init__(self.auth_service, self.on_success, club=self.club)
        self.run()

    def run(self):
        self.root.mainloop()
