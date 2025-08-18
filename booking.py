import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from database import create_reservation

class BookingPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=12)
        self.controller = controller

        ttk.Label(self, text="📝 Book a Flight", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0,8))

        self.vars = {
            "name": tk.StringVar(),
            "flight_number": tk.StringVar(),
            "departure": tk.StringVar(),
            "destination": tk.StringVar(),
            "date": tk.StringVar(value=str(date.today())),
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
        ttk.Button(btns, text="Submit", command=self.submit).pack(side="left", padx=4)
        ttk.Button(btns, text="Back", command=lambda: self.controller.show_page('HomePage')).pack(side="right", padx=4)

    def _row(self, parent, label, key):
        r = ttk.Frame(parent); r.pack(fill="x", pady=4)
        ttk.Label(r, text=label, width=22).pack(side="left")
        ttk.Entry(r, textvariable=self.vars[key], width=40).pack(side="left", padx=6)

    def _validate(self):
        for k in ("name","flight_number","departure","destination","date","seat_number"):
            if not self.vars[k].get().strip():
                messagebox.showwarning("Validation", f"Field '{k.replace('_',' ').title()}' is required.")
                return False
        # light date format check
        try:
            y,m,d = map(int, self.vars["date"].get().strip().split("-"))
            _ = date(y,m,d)
        except Exception:
            messagebox.showwarning("Validation", "Date must be in format YYYY-MM-DD.")
            return False
        return True

    def submit(self):
        if not self._validate():
            return
        data = {k: v.get().strip() for k,v in self.vars.items()}
        try:
            create_reservation(data)
            messagebox.showinfo("Success", "Reservation created.")
            self.controller.show_page('ReservationsPage')
        except Exception as e:
            messagebox.showerror("Error", str(e))
