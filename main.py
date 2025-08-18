#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk
from database import init_db
from home import HomePage
from booking import BookingPage
from reservations import ReservationsPage
from edit_reservation import EditReservationPage

PAGES = {
    'HomePage': HomePage,
    'BookingPage': BookingPage,
    'ReservationsPage': ReservationsPage,
    'EditReservationPage': EditReservationPage,
}

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simple Flight Reservation")
        self.geometry("980x620")
        self.resizable(True, True)

        container = ttk.Frame(self, padding=12)
        container.pack(fill="both", expand=True)

        # Navbar
        nav = ttk.Frame(container)
        nav.pack(fill="x", pady=(0,6))
        ttk.Label(nav, text="✈️ Flight Reservation System", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Button(nav, text="Home", command=lambda: self.show_page('HomePage')).pack(side="right", padx=4)
        ttk.Button(nav, text="Reservations", command=lambda: self.show_page('ReservationsPage')).pack(side="right", padx=4)
        ttk.Button(nav, text="Book Flight", command=lambda: self.show_page('BookingPage')).pack(side="right", padx=4)

        self.stack = ttk.Frame(container)
        self.stack.pack(fill="both", expand=True)

        self.pages = {}
        for key, Page in PAGES.items():
            frame = Page(self.stack, self)
            self.pages[key] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_page('HomePage')

    def show_page(self, key, **kwargs):
        page = self.pages[key]
        if hasattr(page, "on_show"):
            page.on_show(**kwargs)
        page.tkraise()

def main():
    init_db()
    app = App()
    try:
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
    except Exception:
        pass
    app.mainloop()

if __name__ == "__main__":
    main()
