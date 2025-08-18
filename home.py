import tkinter as tk
from tkinter import ttk

class HomePage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=12)
        self.controller = controller

        ttk.Label(self, text="✈️ Flight Reservation - Home", font=("Segoe UI", 16, "bold")).pack(anchor="w", pady=(0,8))

        ttk.Label(self, text=(
            "Welcome! Use the buttons below to book a new flight or view all reservations.\n"
            "This app was built with Tkinter and SQLite and supports full CRUD operations."
        ), justify="left").pack(anchor="w")

        btns = ttk.Frame(self)
        btns.pack(pady=16, fill="x")
        ttk.Button(btns, text="Book Flight", command=lambda: controller.show_page('BookingPage')).pack(side="left", padx=4)
        ttk.Button(btns, text="View Reservations", command=lambda: controller.show_page('ReservationsPage')).pack(side="left", padx=4)
