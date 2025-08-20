import tkinter as tk
from tkinter import ttk,messagebox
from database import list_reservations,delete_reservation

class ReservationsPage(ttk.Frame):
    def __init__(self,parent,controller):
        super().__init__(parent,padding=12)
        self.controller=controller; self.selected_id=None
        frame=ttk.Frame(self); frame.pack(expand=True,fill="both")
        ttk.Label(frame,text="📋 Reservations",font=("Segoe UI",20,"bold")).pack(pady=20)
        search=ttk.Frame(frame); search.pack(pady=10)
        self.search_var=tk.StringVar()
        ttk.Entry(search,textvariable=self.search_var,font=("Segoe UI",14),width=30).pack(side="left",padx=5)
        ttk.Button(search,text="Search",style="TButton",command=self.refresh).pack(side="left")
        cols=("id","name","flight_number","departure","destination","date","seat_number","price")
        tree_wrap=ttk.Frame(frame); tree_wrap.pack(fill="both", expand=True)
        self.tree=ttk.Treeview(tree_wrap,columns=cols,show="headings")
        for c in cols:
            self.tree.heading(c,text=c.title()); self.tree.column(c,width=120,anchor="center")
        vsb=ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True, pady=10)
        vsb.pack(side="right", fill="y", pady=10)
        self.tree.bind("<<TreeviewSelect>>",self.on_select)
        btns=ttk.Frame(frame); btns.pack(pady=10)
        ttk.Button(btns,text="New",style="Primary.TButton",command=lambda:controller.show_page('BookingPage')).pack(side="left",padx=5)
        ttk.Button(btns,text="Edit",style="Secondary.TButton",command=self.edit_selected).pack(side="left",padx=5)
        ttk.Button(btns,text="Delete",style="Danger.TButton",command=self.delete_selected).pack(side="left",padx=5)
        ttk.Button(btns,text="Refresh",style="Secondary.TButton",command=self.refresh).pack(side="left",padx=5)

    def on_show(self): self.refresh()
    def refresh(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        user=self.controller.current_user
        uid = user['id'] if user else None
        for r in list_reservations(self.search_var.get().strip(), user_id=uid):
            self.tree.insert("","end",iid=r['id'],values=(r['id'],r['name'],r['flight_number'],r['departure'],r['destination'],r['date'],r['seat_number'],r.get('price','')))
    def on_select(self,e=None):
        sel=self.tree.selection(); self.selected_id=int(sel[0]) if sel else None
    def edit_selected(self):
        if not self.selected_id: messagebox.showinfo("Info","Select a reservation"); return
        self.controller.show_page('EditReservationPage',res_id=self.selected_id)
    def delete_selected(self):
        if not self.selected_id: messagebox.showinfo("Info","Select a reservation"); return
        if messagebox.askyesno("Confirm","Delete reservation?"):
            delete_reservation(self.selected_id); self.refresh()
