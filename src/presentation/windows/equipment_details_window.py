import tkinter as tk
from tkinter import messagebox
from presentation.windows.issue_equipment_window import IssueEquipmentWindow

class EquipmentDetailsWindow:
    def __init__(self, parent, club, item, on_issue, on_refresh):
        self.club = club
        self.item = item
        self.on_issue = on_issue
        self.on_refresh = on_refresh
        
        self.root = tk.Toplevel(parent)
        self.root.title(f"Детали: {item.name}")
        self.root.geometry("400x350")
        self.root.configure(bg="#ffffff")
        
        main_frame = tk.Frame(self.root, padx=30, pady=30, bg="#ffffff")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text=item.name, font=("Segoe UI", 16, "bold"), bg="#ffffff", fg="#005b96").pack(pady=(0, 20))
        
        info_frame = tk.Frame(main_frame, bg="#ffffff")
        info_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(info_frame, text=f"Количество на складе: {item.quantity}", font=("Segoe UI", 12), bg="#ffffff").pack(anchor=tk.W)
        
        # In a real app we might show who has this equipment issued
        issued_count = len([e for e in self.club.equipment if e.equipment_name == item.name])
        tk.Label(info_frame, text=f"Выдано игрокам: {issued_count}", font=("Segoe UI", 12), bg="#ffffff").pack(anchor=tk.W, pady=5)

        btn_frame = tk.Frame(main_frame, bg="#ffffff")
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM, pady=(20, 0))
        
        tk.Button(btn_frame, text="ВЫДАТЬ ИГРОКУ", command=self.open_issue, bg="#0275d8", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, pady=10).pack(fill=tk.X)
        tk.Button(btn_frame, text="ЗАКРЫТЬ", command=self.root.destroy, bg="#f8f9fa", font=("Segoe UI", 10), relief=tk.GROOVE, pady=5).pack(fill=tk.X, pady=(10, 0))

    def open_issue(self):
        if self.item.quantity <= 0:
            messagebox.showwarning("Внимание", "Этой экипировки нет в наличии")
            return
        
        # We can pass pre-selected item to IssueEquipmentWindow or just open it
        # To match the logic of IssueEquipmentWindow, we'll just open it
        IssueEquipmentWindow(self.root, self.club, self.handle_issue_callback)

    def handle_issue_callback(self, name, date, p_id):
        self.on_issue(name, date, p_id)
        # Update local UI
        self.on_refresh()
        self.root.destroy()
