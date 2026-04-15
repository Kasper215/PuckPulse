import tkinter as tk

class CoachDetailsWindow:
    def __init__(self, coach):
        self.root = tk.Toplevel()
        self.root.title(f"Coach: {coach.full_name}")
        tk.Label(self.root, text=f"Qualification: {coach.qualification}").pack()
        tk.Button(self.root, text="Close", command=self.root.destroy).pack()
