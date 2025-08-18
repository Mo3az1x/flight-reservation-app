import tkinter as tk
from tkinter import ttk, messagebox
from database import list_reservations, delete_reservation

class ReservationsPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=12)
        self.controller = controller
        self.selected_id = None

        ttk.Label(self, text="📋 Reservations", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0,8))

        top = ttk.Frame(self); top.pack(fill="x", pady=6)
        ttk.Label(top, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        entry = ttk.Entry(top, textvariable=self.search_var, width=30)
        entry.pack(side="left", padx=6)
        entry.bind("<Return>", lambda e: self.refresh())
        ttk.Button(top, text="Search", command=self.refresh).pack(side="left", padx=4)
        ttk.Button(top, text="Clear", command=self._clear).pack(side="left", padx=4)

        cols = ("id","name","flight_number","departure","destination","date","seat_number")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=16)
        for c in cols:
            self.tree.heading(c, text=c.replace("_"," ").title())
            self.tree.column(c, width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, pady=8)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        btns = ttk.Frame(self); btns.pack(fill="x", pady=6)
        ttk.Button(btns, text="New", command=lambda: controller.show_page('BookingPage')).pack(side="left", padx=4)
        ttk.Button(btns, text="Edit", command=self.edit_selected).pack(side="left", padx=4)
        ttk.Button(btns, text="Delete", command=self.delete_selected).pack(side="left", padx=4)
        ttk.Button(btns, text="Refresh", command=self.refresh).pack(side="right", padx=4)

    def _clear(self):
        self.search_var.set("")
        self.refresh()

    def on_show(self):
        self.refresh()

    def refresh(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = list_reservations(self.search_var.get().strip())
        for r in rows:
            self.tree.insert("", "end", iid=r["id"], values=(
                r["id"], r["name"], r["flight_number"], r["departure"], r["destination"], r["date"], r["seat_number"]
            ))

    def on_select(self, event=None):
        sel = self.tree.selection()
        self.selected_id = int(sel[0]) if sel else None

    def edit_selected(self):
        if not self.selected_id:
            messagebox.showinfo("Info", "Select a reservation to edit.")
            return
        self.controller.show_page('EditReservationPage', res_id=self.selected_id)

    def delete_selected(self):
        if not self.selected_id:
            messagebox.showinfo("Info", "Select a reservation to delete.")
            return
        if messagebox.askyesno("Confirm", "Delete selected reservation?"):
            delete_reservation(self.selected_id)
            self.refresh()
            self.selected_id = None
