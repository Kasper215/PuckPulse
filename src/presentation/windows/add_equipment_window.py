import tkinter as tk
from tkinter import ttk, messagebox
from domain.entities.warehouse_item import WarehouseItem

class AddEquipmentWindow:
    def __init__(self, parent, on_save, item=None):
        self.on_save = on_save
        self.item = item
        
        self.root = tk.Toplevel(parent)
        self.root.title("Добавить экипировку" if not item else "Редактировать экипировку")
        self.root.geometry("400x300")
        self.root.configure(bg="#f8f9fa")
        
        # Center the window
        self.root.transient(parent)
        self.root.grab_set()
        
        main_frame = tk.Frame(self.root, padx=20, pady=20, bg="#f8f9fa")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text="Название:", font=("Segoe UI", 10), bg="#f8f9fa").pack(anchor=tk.W)
        self.name_entry = tk.Entry(main_frame, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.name_entry.pack(fill=tk.X, pady=(5, 15))
        
        tk.Label(main_frame, text="Количество:", font=("Segoe UI", 10), bg="#f8f9fa").pack(anchor=tk.W)
        self.quantity_entry = tk.Entry(main_frame, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.quantity_entry.pack(fill=tk.X, pady=(5, 15))
        
        if self.item:
            self.name_entry.insert(0, self.item.name)
            self.quantity_entry.insert(0, str(self.item.quantity))
            
        btn_frame = tk.Frame(main_frame, bg="#f8f9fa")
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(btn_frame, text="СОХРАНИТЬ", command=self.handle_save, bg="#28a745", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, pady=8).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        tk.Button(btn_frame, text="ОТМЕНА", command=self.root.destroy, bg="#6c757d", fg="white", font=("Segoe UI", 10, "bold"), relief=tk.FLAT, pady=8).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

    def handle_save(self):
        name = self.name_entry.get().strip()
        quantity_str = self.quantity_entry.get().strip()
        
        if not name:
            messagebox.showwarning("Внимание", "Введите название")
            return
        
        try:
            quantity = int(quantity_str)
            if quantity < 0:
                raise ValueError()
        except ValueError:
            messagebox.showwarning("Внимание", "Введите корректное количество (целое число >= 0)")
            return
            
        data = {
            "name": name,
            "quantity": quantity
        }
        
        self.on_save(data)
        self.root.destroy()
