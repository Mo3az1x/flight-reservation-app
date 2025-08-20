import tkinter as tk
from tkinter import ttk,messagebox
from database import get_reservation,update_reservation

class EditReservationPage(ttk.Frame):
    def __init__(self,parent,controller):
        super().__init__(parent,padding=12); self.controller=controller; self.res_id=None
        frame=ttk.Frame(self); frame.pack(expand=True)
        ttk.Label(frame,text="✏️ Edit Reservation",font=("Segoe UI",22,"bold")).pack(pady=16)
        self.vars={k:tk.StringVar() for k in ["name","flight_number","departure","destination","date","seat_number","price"]}
        for f in self.vars:
            row=ttk.Frame(frame); row.pack(pady=8)
            ttk.Label(row,text=f.replace('_',' ').title()+":",font=("Segoe UI",16),width=18).pack(side="left")
            ttk.Entry(row,textvariable=self.vars[f],font=("Segoe UI",16),width=32).pack(side="left")
        ttk.Button(frame,text="Save",style="Primary.TButton",command=self.save).pack(pady=10)
        ttk.Button(frame,text="Back",style="Secondary.TButton",command=lambda:controller.show_page('ReservationsPage')).pack()

    def on_show(self,res_id=None):
        self.res_id=res_id
        if res_id:
            data=get_reservation(res_id)
            if not data: messagebox.showerror("Error","Reservation not found"); return
            for k in self.vars: self.vars[k].set(str(data.get(k,"")))
    def save(self):
        if not self.res_id: return
        try:
            update_reservation(self.res_id,{k:v.get().strip() for k,v in self.vars.items()})
            messagebox.showinfo("Success","Updated"); self.controller.show_page('ReservationsPage')
        except Exception as e: messagebox.showerror("Error",str(e))
