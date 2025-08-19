import tkinter as tk
from tkinter import ttk
from database import init_db
from home import HomePage
from booking import BookingPage
from reservations import ReservationsPage
from edit_reservation import EditReservationPage
from auth import LoginPage, SignupPage
from admin import AdminFlightsPage

PAGES={'HomePage':HomePage,'BookingPage':BookingPage,'ReservationsPage':ReservationsPage,'EditReservationPage':EditReservationPage,'LoginPage':LoginPage,'SignupPage':SignupPage,'AdminFlightsPage':AdminFlightsPage}

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("Flight Reservation App"); self.geometry("1000x700"); self.state("zoomed")
        self.style=ttk.Style(); self.is_light=True; self.configure_theme(light=True)
        self.current_user=None
        container=ttk.Frame(self); container.pack(fill="both",expand=True)
        nav=ttk.Frame(container,style="Nav.TFrame"); nav.pack(fill="x")
        self.brand_lbl=ttk.Label(nav,text="🌍 skyBooker",style="Nav.TLabel",font=("Segoe UI",18,"bold")); self.brand_lbl.pack(side="left",padx=12,pady=8)
        ttk.Button(nav,text="Home",style="Nav.TButton",command=lambda:self.show_page('HomePage')).pack(side="left",padx=4,pady=8)
        ttk.Button(nav,text="Book",style="Nav.TButton",command=lambda:self.show_page('BookingPage')).pack(side="left",padx=4,pady=8)
        ttk.Button(nav,text="Reservations",style="Nav.TButton",command=lambda:self.show_page('ReservationsPage')).pack(side="left",padx=4,pady=8)
        ttk.Button(nav,text="Admin",style="Nav.TButton",command=lambda:self.show_page('AdminFlightsPage')).pack(side="left",padx=4,pady=8)
        self.user_lbl=ttk.Label(nav,text="Not signed in",style="Nav.TLabel",font=("Segoe UI",12)); self.user_lbl.pack(side="left",padx=12)
        ttk.Button(nav,text="Toggle Theme",style="Nav.TButton",command=self.toggle_theme).pack(side="left",padx=4,pady=8)
        self.logout_btn=ttk.Button(nav,text="Logout",style="Nav.TButton",command=self.logout)
        self.login_btn=ttk.Button(nav,text="Login",style="Nav.TButton",command=lambda:self.show_page('LoginPage'))
        self.signup_btn=ttk.Button(nav,text="Sign Up",style="Nav.TButton",command=lambda:self.show_page('SignupPage'))
        self.signup_btn.pack(side="left",padx=4,pady=8)
        self.login_btn.pack(side="left",padx=4,pady=8)
        self.stack=ttk.Frame(container); self.stack.pack(fill="both",expand=True)
        self.pages={}
        for k,P in PAGES.items():
            frame=P(self.stack,self); self.pages[k]=frame; frame.grid(row=0,column=0,sticky="nsew")
        self.show_page('LoginPage')

    def show_page(self,key,**kwargs):
        page=self.pages[key]
        if hasattr(page,"on_show"): page.on_show(**kwargs)
        page.tkraise()

    def set_current_user(self,user):
        self.current_user=user
        self.user_lbl.config(text=f"Signed in: {user['username']}")
        try:
            self.logout_btn.pack_forget()
        except Exception: pass
        self.login_btn.pack_forget(); self.signup_btn.pack_forget()
        self.logout_btn.pack(side="left",padx=4,pady=8)

    def logout(self):
        self.current_user=None
        self.user_lbl.config(text="Not signed in")
        try:
            self.logout_btn.pack_forget()
        except Exception: pass
        self.login_btn.pack(side="left",padx=4,pady=8); self.signup_btn.pack(side="left",padx=4,pady=8)
        self.show_page('LoginPage')

    def configure_theme(self,light=True):
        if light:
            self.style.theme_use("clam")
            self.style.configure("TFrame",background="#f5f5f5")
            self.style.configure("TLabel",background="#f5f5f5",foreground="black",font=("Segoe UI",14))
            self.style.configure("TButton",font=("Segoe UI",14),padding=10)
            # Nav styles
            self.style.configure("Nav.TFrame",background="#ffffff")
            self.style.configure("Nav.TLabel",background="#ffffff",foreground="#333333")
            self.style.configure("Nav.TButton",padding=8)
        else:
            self.style.theme_use("clam")
            self.style.configure("TFrame",background="#2b2b2b")
            self.style.configure("TLabel",background="#2b2b2b",foreground="white",font=("Segoe UI",14))
            self.style.configure("TButton",font=("Segoe UI",14),padding=10)
            # Nav styles (dark)
            self.style.configure("Nav.TFrame",background="#1f1f1f")
            self.style.configure("Nav.TLabel",background="#1f1f1f",foreground="#e0e0e0")
            self.style.configure("Nav.TButton",padding=8)

    def toggle_theme(self):
        self.is_light=not self.is_light; self.configure_theme(light=self.is_light)

def main():
    init_db(); app=App(); app.mainloop()

if __name__=="__main__": main()
