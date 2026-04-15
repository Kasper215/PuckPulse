import tkinter as tk
from tkinter import messagebox

class NotificationWindow:
    @staticmethod
    def show_info(title, message):
        messagebox.showinfo(title, message)

    @staticmethod
    def show_error(title, message):
        messagebox.showerror(title, message)
