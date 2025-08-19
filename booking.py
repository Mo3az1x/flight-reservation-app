import tkinter as tk
from tkinter import ttk,messagebox
from datetime import date
from database import create_reservation, list_flights, get_flight_by_number_date, seats_booked_for_flight

class BookingPage(ttk.Frame):
    def __init__(self,parent,controller):
        super().__init__(parent,padding=12)
        self.controller = controller
        frame=ttk.Frame(self); frame.pack(expand=True)
        ttk.Label(frame,text="📝 Book a Flight",font=("Segoe UI",20,"bold")).pack(pady=20)
        self.vars={k:tk.StringVar() for k in ["name","flight_number","departure","destination","date","seat_number","price"]}
        self.vars['date'].set(str(date.today()))
        for f in ["name","flight_number","departure","destination","date","seat_number","price"]:
            row=ttk.Frame(frame); row.pack(pady=4)
            ttk.Label(row,text=f.replace('_',' ').title()+":",font=("Segoe UI",14),width=15).pack(side="left")
            # simple enhancement: lock price editing when suggested flight selected
            ent=ttk.Entry(row,textvariable=self.vars[f],font=("Segoe UI",14),width=30)
            if f=="price": ent.configure(state="normal")
            ent.pack(side="left")
        # Suggested flights list
        suggest_frame=ttk.LabelFrame(frame,text="Suggested Flights")
        suggest_frame.pack(pady=10, fill="both", expand=True)
        self.search_var=tk.StringVar()
        srow=ttk.Frame(suggest_frame); srow.pack(fill="x", pady=4)
        ttk.Entry(srow,textvariable=self.search_var,width=40).pack(side="left", padx=5)
        ttk.Button(srow,text="Find",command=self.refresh_flights).pack(side="left")
        cols=("flight_number","departure","destination","date","price","available")
        tree_wrap=ttk.Frame(suggest_frame); tree_wrap.pack(fill="both", expand=True)
        self.flights_tree=ttk.Treeview(tree_wrap,columns=cols,show="headings")
        for c in cols: self.flights_tree.heading(c,text=c.title()); self.flights_tree.column(c,width=140,anchor="center")
        vsb=ttk.Scrollbar(tree_wrap, orient="vertical", command=self.flights_tree.yview)
        self.flights_tree.configure(yscrollcommand=vsb.set)
        self.flights_tree.pack(side="left", fill="both", expand=True, pady=4)
        vsb.pack(side="right", fill="y", pady=4)
        self.flights_tree.bind("<<TreeviewSelect>>", self.on_flight_select)

        ttk.Button(frame,text="Submit",command=self.submit).pack(pady=10)
        ttk.Button(frame,text="Back",command=lambda:controller.show_page('HomePage')).pack()
        self.refresh_flights()

    def submit(self):
        if any(not v.get().strip() for v in self.vars.values()):
            messagebox.showwarning("Validation","All fields required"); return
        try:
            # seat availability check
            flight=get_flight_by_number_date(self.vars['flight_number'].get().strip(), self.vars['date'].get().strip())
            if flight:
                booked=seats_booked_for_flight(flight['flight_number'], flight['date'])
                available=int(flight['total_seats'])-int(booked)
                if available<=0:
                    messagebox.showerror("No seats","No seats available for this flight on selected date")
                    return
                # Auto-assign seat if not provided
                if not self.vars['seat_number'].get().strip():
                    taken = {str(i) for i in range(1, booked+1)}  # simplified assumption
                    # pick first free seat number
                    next_seat = str(booked+1)
                    self.vars['seat_number'].set(next_seat)
            payload={k:v.get().strip() for k,v in self.vars.items()}
            user=self.controller.current_user
            payload['user_id']=user['id'] if user else None
            if not payload.get('price') and flight:
                payload['price']=str(flight['price'])
            create_reservation(payload)
            messagebox.showinfo("Success","Reservation created")
            self.controller.show_page('ReservationsPage')
        except Exception as e: messagebox.showerror("Error",str(e))

    def refresh_flights(self):
        if hasattr(self,'flights_tree'):
            for i in self.flights_tree.get_children():
                self.flights_tree.delete(i)
        for f in list_flights(self.search_var.get().strip()):
            booked=seats_booked_for_flight(f['flight_number'], f['date'])
            available=int(f['total_seats'])-int(booked)
            self.flights_tree.insert("","end",iid=f"{f['flight_number']}|{f['date']}",values=(f['flight_number'],f['departure'],f['destination'],f['date'],f['price'],available))

    def on_flight_select(self, e=None):
        sel=self.flights_tree.selection()
        if not sel: return
        key=sel[0]
        fn, dt = key.split('|',1)
        f=get_flight_by_number_date(fn, dt)
        if not f: return
        self.vars['flight_number'].set(f['flight_number'])
        self.vars['departure'].set(f['departure'])
        self.vars['destination'].set(f['destination'])
        self.vars['date'].set(f['date'])
        self.vars['price'].set(str(f['price']))
