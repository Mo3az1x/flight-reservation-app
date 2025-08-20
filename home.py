import tkinter as tk
from tkinter import ttk

class HomePage(ttk.Frame):
    def __init__(self,parent,controller):
        super().__init__(parent,padding=12)
        frame=ttk.Frame(self); frame.pack(expand=True)
        ttk.Label(frame,text="✈️ Flight Reservation System",font=("Segoe UI",22,"bold")).pack(pady=16)
        ttk.Label(frame,text="Welcome! Use the buttons below to book or view reservations.",font=("Segoe UI",14)).pack(pady=8)
        btns=ttk.Frame(frame); btns.pack(pady=10)
        ttk.Button(btns,text="Book Flight",style="Primary.TButton",command=lambda:controller.show_page('BookingPage')).pack(side="left",padx=6)
        ttk.Button(btns,text="View Reservations",style="Secondary.TButton",command=lambda:controller.show_page('ReservationsPage')).pack(side="left",padx=6)
        ttk.Button(frame,text="Logout",style="Danger.TButton",command=controller.logout).pack(pady=10)
