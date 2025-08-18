import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from database import get_reservation, update_reservation

class EditReservationPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=12)
        self.controller = controller
        self.res_id = None

        ttk.Label(self, text="✏️ Edit Reservation", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0,8))

        self.vars = {
            "name": tk.StringVar(),
            "flight_number": tk.StringVar(),
            "departure": tk.StringVar(),
            "destination": tk.StringVar(),
            "date": tk.StringVar(),
            "seat_number": tk.StringVar(),
        }

        form = ttk.LabelFrame(self, text="Reservation Details", padding=12)
        form.pack(fill="x", pady=8)

        self._row(form, "Passenger Name *", "name")
        self._row(form, "Flight Number *", "flight_number")
        self._row(form, "Departure *", "departure")
        self._row(form, "Destination *", "destination")
        self._row(form, "Date (YYYY-MM-DD) *", "date")
        self._row(form, "Seat Number *", "seat_number")

        btns = ttk.Frame(self)
        btns.pack(fill="x", pady=8)
        ttk.Button(btns, text="Save", command=self.save).pack(side="left", padx=4)
        ttk.Button(btns, text="Back", command=lambda: self.controller.show_page('ReservationsPage')).pack(side="right", padx=4)

    def _row(self, parent, label, key):
        r = ttk.Frame(parent); r.pack(fill="x", pady=4)
        ttk.Label(r, text=label, width=22).pack(side="left")
        ttk.Entry(r, textvariable=self.vars[key], width=40).pack(side="left", padx=6)

    def on_show(self, res_id=None):
        self.res_id = res_id
        if not res_id:
            return
        data = get_reservation(res_id)
        if not data:
            messagebox.showerror("Error", "Reservation not found.")
            self.controller.show_page('ReservationsPage')
            return
        for k in self.vars:
            self.vars[k].set(data.get(k, ""))

    def _validate(self):
        if not self.res_id:
            return False
        for k in self.vars:
            if not self.vars[k].get().strip():
                messagebox.showwarning("Validation", f"Field '{k.replace('_',' ').title()}' is required.")
                return False
        try:
            y,m,d = map(int, self.vars["date"].get().strip().split("-"))
            _ = date(y,m,d)
        except Exception:
            messagebox.showwarning("Validation", "Date must be in format YYYY-MM-DD.")
            return False
        return True

    def save(self):
        if not self._validate():
            return
        data = {k: v.get().strip() for k,v in self.vars.items()}
        try:
            update_reservation(self.res_id, data)
            messagebox.showinfo("Success", "Reservation updated.")
            self.controller.show_page('ReservationsPage')
        except Exception as e:
            messagebox.showerror("Error", str(e))
