import tkinter as tk
from tkinter import messagebox

class ReturnEquipmentWindow:
    def __init__(self, parent, equipment_list, on_return):
        self.equipment_list = equipment_list
        self.on_return = on_return
        
        self.root = tk.Toplevel(parent)
        self.root.title("Окно возврата экипировки")
        self.root.geometry("450x550")
        self.root.configure(bg="#f8f9fa")
        
        frame = tk.Frame(self.root, padx=15, pady=15, bg="#f8f9fa")
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="Список выданной экипировки", bg="#f8f9fa", font=("Segoe UI", 12, "bold")).pack(pady=(0, 10))
        
        self.listbox = tk.Listbox(frame, font=("Segoe UI", 10))
        self.listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        self.listbox.bind("<Double-Button-1>", self.on_double_click)
        
        tk.Label(frame, text="Дважды кликните по записи для возврата", bg="#f8f9fa", fg="gray", font=("Segoe UI", 9)).pack(pady=(0, 10))
        
        tk.Button(frame, text="Закрыть", command=self.root.destroy, bg="#6c757d", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT).pack(fill=tk.X, pady=(10, 0))
        
        self.refresh_list()

    def refresh_list(self):
        self.listbox.delete(0, tk.END)
        for i, e in enumerate(self.equipment_list):
            self.listbox.insert(tk.END, f"Игрок (ID: {e.player_id}): {e.equipment_name} (выдано {e.issue_date})")

    def on_double_click(self, event):
        idx = self.listbox.curselection()
        if not idx: return
        selected_index = idx[0]
        
        ans = messagebox.askyesno("Подтверждение", "Действительно ли вы хотите вернуть эту экипировку?")
        if ans:
            self.on_return(selected_index)
            self.refresh_list()

