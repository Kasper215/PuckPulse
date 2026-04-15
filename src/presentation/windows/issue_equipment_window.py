import tkinter as tk
from tkinter import ttk, messagebox
from src.domain.entities.issued_equipment import IssuedEquipment
import datetime

class IssueEquipmentWindow:
    def __init__(self, parent, club, on_issue):
        self.club = club
        self.on_issue = on_issue
        
        self.root = tk.Toplevel(parent)
        self.root.title("Выдача экипировки со склада")
        self.root.geometry("450x600")
        self.root.configure(bg="#f8f9fa")
        
        main_frame = tk.Frame(self.root, padx=20, pady=20, bg="#f8f9fa")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 1) Select Equipment
        tk.Label(main_frame, text="1. Выберите экипировку:", font=("Segoe UI", 10, "bold"), bg="#f8f9fa").pack(anchor=tk.W)
        self.equip_var = tk.StringVar()
        self.equip_combo = ttk.Combobox(main_frame, textvariable=self.equip_var, state="readonly", font=("Segoe UI", 10))
        self.refresh_warehouse_combo()
        self.equip_combo.pack(fill=tk.X, pady=(5, 15))
        self.equip_combo.bind("<<ComboboxSelected>>", self.update_stock_label)
        
        self.stock_label = tk.Label(main_frame, text="Доступно: - шт.", font=("Segoe UI", 9, "italic"), bg="#f8f9fa", fg="#666")
        self.stock_label.pack(anchor=tk.W, pady=(0, 15))

        # 2) Select Player
        tk.Label(main_frame, text="2. Выберите игрока (поиск):", font=("Segoe UI", 10, "bold"), bg="#f8f9fa").pack(anchor=tk.W)
        self.search_entry = tk.Entry(main_frame, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.search_entry.pack(fill=tk.X, pady=(5, 10))
        self.search_entry.bind("<KeyRelease>", self.refresh_list)
        
        self.listbox = tk.Listbox(main_frame, font=("Segoe UI", 10), relief=tk.FLAT, bd=1, highlightbackground="#ccc")
        self.listbox.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Actions
        btn_frame = tk.Frame(main_frame, bg="#f8f9fa")
        btn_frame.pack(fill=tk.X)
        
        tk.Button(btn_frame, text="ВЫДАТЬ", command=self.handle_issue, bg="#0d6efd", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, pady=8).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        tk.Button(btn_frame, text="ОТМЕНА", command=self.root.destroy, bg="#6c757d", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, pady=8).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
        
        self.displayed_players = []
        self.refresh_list()

    def refresh_warehouse_combo(self):
        vals = [f"{i.name} ({i.quantity} шт.)" for i in self.club.warehouse]
        self.equip_combo['values'] = vals

    def update_stock_label(self, event=None):
        idx = self.equip_combo.current()
        if idx >= 0:
            item = self.club.warehouse[idx]
            self.stock_label.config(text=f"На складе: {item.quantity} шт.", fg="#198754" if item.quantity > 0 else "#d9534f")

    def refresh_list(self, event=None):
        self.listbox.delete(0, tk.END)
        search = self.search_entry.get().lower()
        self.displayed_players = []
        
        for p in self.club.players:
            if search in p.full_name.lower():
                self.listbox.insert(tk.END, f"{p.full_name} ({p.position})")
                self.displayed_players.append(p)

    def handle_issue(self):
        e_idx = self.equip_combo.current()
        p_idx = self.listbox.curselection()
        
        if e_idx < 0:
            messagebox.showwarning("Внимание", "Выберите экипировку")
            return
        if not p_idx:
            messagebox.showwarning("Внимание", "Выберите игрока из списка")
            return
            
        item = self.club.warehouse[e_idx]
        player = self.displayed_players[p_idx[0]]
        
        if item.quantity <= 0:
            messagebox.showerror("Ошибка", f"Товара '{item.name}' нет в наличии на складе!")
            return
            
        if messagebox.askyesno("Подтверждение", f"Выдать '{item.name}' игроку {player.full_name}?"):
            # Update warehouse
            item.quantity -= 1
            date_str = datetime.datetime.now().strftime("%Y-%m-%d")
            self.on_issue(item.name, date_str, player.person_id)
            self.root.destroy()
