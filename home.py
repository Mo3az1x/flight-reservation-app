import tkinter as tk
from tkinter import ttk

class HomePage(ttk.Frame):
    def __init__(self,parent,controller):
        super().__init__(parent,padding=12)
        frame=ttk.Frame(self); frame.pack(expand=True)
        ttk.Label(frame,text="✈️ Flight Reservation System",font=("Segoe UI",20,"bold")).pack(pady=20)
        ttk.Label(frame,text="Welcome! Use the buttons below to book or view reservations.",font=("Segoe UI",14)).pack(pady=10)
        ttk.Button(frame,text="Book Flight",command=lambda:controller.show_page('BookingPage')).pack(pady=6)
        ttk.Button(frame,text="View Reservations",command=lambda:controller.show_page('ReservationsPage')).pack(pady=6)
        ttk.Button(frame,text="Logout",command=controller.logout).pack(pady=6)
