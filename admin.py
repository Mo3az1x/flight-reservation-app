import tkinter as tk
from tkinter import ttk, messagebox
from database import list_flights, create_flight, update_flight, delete_flight


class AdminFlightsPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=12)
        self.controller = controller
        frame = ttk.Frame(self); frame.pack(expand=True, fill="both")
        ttk.Label(frame, text="🛠️ Manage Flights", font=("Segoe UI", 22, "bold")).pack(pady=16)

        # Table
        cols=("id","flight_number","departure","destination","date","price","total_seats")
        tree_wrap=ttk.Frame(frame); tree_wrap.pack(fill="both", expand=True)
        self.tree=ttk.Treeview(tree_wrap, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c.title()); self.tree.column(c, width=120, anchor="center")
        vsb=ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True, pady=8)
        vsb.pack(side="right", fill="y", pady=8)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.selected_id=None

        # Form
        form = ttk.LabelFrame(frame, text="Flight Details"); form.pack(fill="x", pady=8)
        self.vars = {k: tk.StringVar() for k in ["flight_number","departure","destination","date","price","total_seats"]}
        for k in self.vars:
            row = ttk.Frame(form); row.pack(pady=3)
            ttk.Label(row, text=k.replace('_',' ').title()+":", width=16).pack(side="left")
            ttk.Entry(row, textvariable=self.vars[k], width=30).pack(side="left")

        # Buttons
        btns = ttk.Frame(frame); btns.pack(pady=8)
        ttk.Button(btns, text="New", style="Secondary.TButton", command=self.clear_form).pack(side="left", padx=4)
        ttk.Button(btns, text="Save", style="Primary.TButton", command=self.save).pack(side="left", padx=4)
        ttk.Button(btns, text="Delete", style="Danger.TButton", command=self.delete).pack(side="left", padx=4)
        ttk.Button(btns, text="Back", style="Secondary.TButton", command=lambda: self.controller.show_page('HomePage')).pack(side="left", padx=4)

        self.refresh()

    def refresh(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        for f in list_flights(""):
            self.tree.insert("","end", iid=f["id"], values=(f["id"], f["flight_number"], f["departure"], f["destination"], f["date"], f["price"], f["total_seats"]))

    def clear_form(self):
        self.selected_id=None
        for v in self.vars.values(): v.set("")

    def on_select(self, e=None):
        sel=self.tree.selection()
        if not sel: return
        rid=int(sel[0]); self.selected_id=rid
        vals=self.tree.item(sel[0], 'values')
        keys=["id","flight_number","departure","destination","date","price","total_seats"]
        data=dict(zip(keys, vals))
        for k in self.vars: self.vars[k].set(str(data.get(k, "")))

    def save(self):
        data={k:v.get().strip() for k,v in self.vars.items()}
        if not all(data.values()):
            messagebox.showwarning("Validation","All fields required")
            return
        try:
            if self.selected_id:
                update_flight(self.selected_id, data)
            else:
                create_flight(data)
            self.refresh(); self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete(self):
        if not self.selected_id:
            messagebox.showinfo("Info","Select a flight to delete")
            return
        try:
            delete_flight(self.selected_id); self.refresh(); self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", str(e))


