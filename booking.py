import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from database import (
    create_reservation,
    list_flights,
    get_flight_by_number_date,
    seats_booked_for_flight,
    available_seats_for_flight,
    reserved_seat_numbers,
)


class BookingPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=12)
        self.controller = controller

        # Top-level container
        frame = ttk.Frame(self)
        frame.pack(expand=True, fill="both")
        ttk.Label(frame, text="📝 Book a Flight", font=("Segoe UI", 22, "bold")).pack(pady=16)

        # Split layout: left = form, right = flights table (50% / 50%) using grid
        content = ttk.Frame(frame)
        content.pack(fill="both", expand=True)

        # Configure a two-column grid so both sides take equal width when resized
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=1)

        left_col = ttk.Frame(content, padding=(8, 8))
        left_col.grid(row=0, column=0, sticky="nsew", padx=20, pady=8)

        right_col = ttk.Frame(content, padding=(8, 8))
        right_col.grid(row=0, column=1, sticky="nsew", padx=20, pady=8)

        # Form variables
        self.vars = {
            k: tk.StringVar()
            for k in [
                "name",
                "flight_number",
                "departure",
                "destination",
                "date",
                "time",
                "seat_number",
                "price",
                "flight_class",
            ]
        }
        self.vars["date"].set(str(date.today()))

        # Form (left column) - center vertically using three-row grid in left_col
        left_col.grid_rowconfigure(0, weight=1)
        left_col.grid_rowconfigure(1, weight=0)
        left_col.grid_rowconfigure(2, weight=1)

        form = ttk.Frame(left_col)
        # Place form in the middle row so it stays centered vertically
        form.grid(row=1, column=0, sticky="n", padx=10)
        self.entries = {}
        self.rows = {}

        # Use grid for consistent alignment: labels in col 0, inputs in col 1
        field_order = [
            "name",
            "flight_number",
            "departure",
            "destination",
            "date",
            "time",
            "seat_number",
            "price",
            "flight_class",
        ]
        for i, f in enumerate(field_order):
            lbl = ttk.Label(form, text=f.replace("_", " ").title() + ":", font=("Segoe UI", 14), anchor="e")
            lbl.grid(row=i, column=0, sticky="e", padx=(0, 8), pady=6)
            ent = ttk.Entry(form, textvariable=self.vars[f], font=("Segoe UI", 14), width=30)
            ent.grid(row=i, column=1, sticky="w", pady=6)
            self.entries[f] = ent
            self.rows[f] = (lbl, ent)

        # Seat combobox (replace entry)
        seat_cb = ttk.Combobox(form, textvariable=self.vars["seat_number"], state="readonly", width=28, font=("Segoe UI", 14))
        self.entries["seat_number"].grid_forget()
        self.entries["seat_number"] = seat_cb
        seat_cb.grid(row=field_order.index("seat_number"), column=1, sticky="w", pady=6)

        # Price (readonly)
        try:
            self.entries["price"].configure(state="readonly")
        except Exception:
            pass

        # Flight class chooser (readonly combobox)
        class_cb = ttk.Combobox(form, textvariable=self.vars["flight_class"], state="readonly", values=["Economy", "Business", "First"], width=28, font=("Segoe UI", 14))
        try:
            self.entries["flight_class"].grid_forget()
        except Exception:
            pass
        self.entries["flight_class"] = class_cb
        class_cb.grid(row=field_order.index("flight_class"), column=1, sticky="w", pady=6)
        class_cb.bind("<<ComboboxSelected>>", lambda e: self._on_class_change())

        # Autocomplete suggestion list
        self.suggest_list = tk.Listbox(
            self, height=6, bg="#ffffff", fg="#000000", font=("Segoe UI", 12), borderwidth=1, highlightthickness=1
        )
        self.suggest_list.bind("<ButtonRelease-1>", self._on_suggest_click)
        self.suggest_list.bind("<Return>", self._on_suggest_click)
        self.suggest_for = None

        # Bindings
        self.entries["departure"].bind(
            "<KeyRelease>", lambda e: self._update_field_suggestions("departure")
        )
        self.entries["destination"].bind(
            "<KeyRelease>", lambda e: self._update_field_suggestions("destination")
        )
        self.entries["flight_number"].bind(
            "<KeyRelease>", lambda e: self._update_flightnumber_suggestions()
        )
        self.entries["date"].bind("<FocusOut>", lambda e: self._update_availability_label())
        self.entries["time"].bind("<FocusOut>", lambda e: self._update_availability_label())
        for ent in [
            self.entries["departure"],
            self.entries["destination"],
            self.entries["flight_number"],
        ]:
            ent.bind("<Escape>", lambda e: self._hide_suggestions())

        # Success and availability labels (inside form, below fields)
        self.success_var = tk.StringVar(value="")
        self.success_lbl = ttk.Label(form, textvariable=self.success_var, style="Success.TLabel")
        self.success_lbl.grid(row=len(field_order), column=0, columnspan=2, pady=(6, 0))

        self.avail_var = tk.StringVar(value="")
        ttk.Label(form, textvariable=self.avail_var).grid(row=len(field_order) + 1, column=0, columnspan=2, pady=(4, 8))

        # Primary buttons (keep inside form for consistent alignment)
        btns = ttk.Frame(form)
        btns.grid(row=len(field_order) + 2, column=0, columnspan=2, pady=12)
        ttk.Button(btns, text="Book Flight", style="Primary.TButton", command=self.submit).pack(side="left", padx=6)
        ttk.Button(btns, text="Back", style="Secondary.TButton", command=lambda: controller.show_page("HomePage")).pack(side="left", padx=6)
        ttk.Button(btns, text="Cancel", style="Danger.TButton", command=self._clear_form).pack(side="left", padx=6)

        # Flights table on right column
        table_wrap = ttk.LabelFrame(right_col, text="Available Flights")
        table_wrap.grid(row=0, column=0, sticky="nsew")
        # row 0 = filter, row 1 = table
        table_wrap.grid_rowconfigure(0, weight=0)
        table_wrap.grid_rowconfigure(1, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)

        # Search / filter bar above the table
        filter_row = ttk.Frame(table_wrap)
        filter_row.grid(row=0, column=0, sticky="ew", padx=8, pady=(6, 0))
        ttk.Label(filter_row, text="Search:", font=("Segoe UI", 11)).pack(side="left")
        self.filter_var = tk.StringVar()
        filter_ent = ttk.Entry(filter_row, textvariable=self.filter_var, width=30)
        filter_ent.pack(side="left", padx=(6, 8))
        filter_ent.bind("<KeyRelease>", lambda e: self._apply_filter())

        # move the actual table down one grid row
        table_holder = ttk.Frame(table_wrap)
        table_holder.grid(row=1, column=0, sticky="nsew")
        table_holder.grid_rowconfigure(0, weight=1)
        table_holder.grid_columnconfigure(0, weight=1)

        cols = ("flight_number", "route", "date_time", "available", "price", "class")
        # Treeview fills the full width of the right panel
        self.table = ttk.Treeview(table_holder, columns=cols, show="headings")
        for c in cols:
            self.table.heading(c, text=c.replace("_", " ").title())

        # Fixed column widths as requested (pixels)
        self.table.column("flight_number", width=100, anchor="center", stretch=False)
        self.table.column("route", width=220, anchor="center", stretch=False)
        self.table.column("date_time", width=150, anchor="center", stretch=False)
        self.table.column("available", width=100, anchor="center", stretch=False)
        self.table.column("price", width=100, anchor="center", stretch=False)
        self.table.column("class", width=120, anchor="center", stretch=False)

        # Only vertical scrollbar for rows; columns are fixed so horizontal scrollbar is not needed
        vsb = ttk.Scrollbar(table_holder, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=vsb.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        self.table.bind("<<TreeviewSelect>>", self._on_table_select)

        self._load_flights_table()

        # store base price for class calculations
        self._base_price = None

    def submit(self):
        # Basic required check
        if any(not v.get().strip() for k, v in self.vars.items() if k != "price"):
            messagebox.showwarning("Validation", "All fields required")
            return

        try:
            seat_str = self.vars["seat_number"].get().strip()
            if not seat_str.isdigit() or int(seat_str) <= 0:
                messagebox.showwarning("Validation", "Seat Number must be a positive number")
                return
            from datetime import datetime

            dt_str = self.vars["date"].get().strip()
            dt = datetime.strptime(dt_str, "%Y-%m-%d").date()
            if dt <= date.today():
                messagebox.showwarning("Validation", "Date must be in the future")
                return
            tm_str = self.vars["time"].get().strip()
            datetime.strptime(tm_str, "%H:%M")
            price_val = float(self.vars["price"].get().strip() or 0)
            if price_val <= 0:
                messagebox.showwarning("Validation", "Price must be positive")
                return
        except Exception:
            messagebox.showwarning("Validation", "Check that Date is YYYY-MM-DD and Price is a number")
            return

        try:
            flight = get_flight_by_number_date(
                self.vars["flight_number"].get().strip(), self.vars["date"].get().strip(), self.vars["time"].get().strip()
            )
            if flight:
                booked = seats_booked_for_flight(flight["flight_number"], flight["date"], flight["time"])
                available = int(flight["total_seats"]) - int(booked)
                if available <= 0:
                    messagebox.showerror("No seats", "No seats available for this flight on selected date")
                    return
                taken = reserved_seat_numbers(flight["flight_number"], flight["date"], flight["time"])
                if self.vars["seat_number"].get().strip() in taken:
                    messagebox.showwarning("Validation", "Seat already booked for this flight/time")
                    return
                if not self.vars["seat_number"].get().strip():
                    next_seat = str(booked + 1)
                    self.vars["seat_number"].set(next_seat)

            payload = {k: v.get().strip() for k, v in self.vars.items()}
            user = self.controller.current_user
            payload["user_id"] = user["id"] if user else None
            # Keep price & class as selected by user
            payload["price"] = payload.get("price")
            payload["flight_class"] = payload.get("flight_class") or "Economy"

            create_reservation(payload)
            self.success_var.set("Reservation confirmed ✅")

            # show detailed confirmation popup
            try:
                fn = payload.get("flight_number")
                route = f"{payload.get('departure')} → {payload.get('destination')}"
                dt_tm = f"{payload.get('date')} {payload.get('time')}"
                seat = payload.get('seat_number')
                price = payload.get('price')
                msg = f"Reservation confirmed ✅\nFlight: {fn}\nRoute: {route}\nDate/Time: {dt_tm}\nSeat: {seat}\nPrice: ${price}"
                messagebox.showinfo("Reservation confirmed", msg)
            except Exception:
                pass

            # Clear form except keep today's date
            today_str = str(date.today())
            for k in self.vars:
                if k == "date":
                    self.vars[k].set(today_str)
                elif k == "price":
                    self.vars[k].set("")
                else:
                    self.vars[k].set("")

            messagebox.showinfo("Success", "Reservation created")
            self._update_availability_label()
            self._load_flights_table()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _apply_filter(self):
        txt = self.filter_var.get().strip()
        # reload table with filter applied
        for iid in self.table.get_children():
            self.table.delete(iid)
        for f in list_flights(txt):
            avail = available_seats_for_flight(f["flight_number"], f["date"], f.get("time", "09:00"))
            route = f"{f['departure']} → {f['destination']}"
            dt = f"{f['date']} {f.get('time','09:00')}"
            iid = f"{f['flight_number']}|{f['date']}|{f.get('time','09:00')}"
            self.table.insert("", "end", iid=iid, values=(f["flight_number"], route, dt, avail, f["price"], f.get("flight_class", "Economy")))

    # ---------- Autocomplete logic ----------
    def _place_suggestions_below(self, widget):
        try:
            self.update_idletasks()
            x = widget.winfo_rootx() - self.winfo_rootx()
            y = widget.winfo_rooty() - self.winfo_rooty() + widget.winfo_height()
            w = widget.winfo_width()
            self.suggest_list.place(x=x, y=y, width=w)
        except Exception:
            self.suggest_list.place_forget()

    def _hide_suggestions(self):
        self.suggest_list.place_forget()
        self.suggest_for = None

    def _fill_entry(self, field: str, value: str):
        self.vars[field].set(value)
        self._hide_suggestions()
        if field in ("departure", "destination", "flight_number"):
            self._update_flightnumber_suggestions()

    def _on_suggest_click(self, e=None):
        if self.suggest_for is None:
            return
        sel = self.suggest_list.curselection()
        if not sel:
            return
        value = self.suggest_list.get(sel[0])
        if self.suggest_for == "flight_option":
            try:
                parts = value.split("|")
                fn = parts[0].strip()
                dt_tm = parts[1].strip()
                price = parts[2].strip().lstrip("$")
                if " " in dt_tm:
                    dt, tm = dt_tm.split(" ", 1)
                else:
                    dt, tm = dt_tm, "09:00"
                f = get_flight_by_number_date(fn, dt, tm)
                if f:
                    self.vars["flight_number"].set(f["flight_number"])
                    self.vars["departure"].set(f["departure"])
                    self.vars["destination"].set(f["destination"])
                    self.vars["date"].set(f["date"])
                    self.vars["time"].set(f.get("time", "09:00"))
                    # Fill price & class
                    try:
                        self.entries["price"].configure(state="normal")
                    except Exception:
                        pass
                    self.vars["price"].set(str(f["price"]))
                    self.vars["flight_class"].set(str(f.get("flight_class", "Economy")))
                    try:
                        self.entries["price"].configure(state="readonly")
                    except Exception:
                        pass
                    # remember base price
                    try:
                        self._base_price = float(f["price"])
                    except Exception:
                        self._base_price = None
                    self._update_availability_label()
            except Exception:
                pass
            finally:
                self._hide_suggestions()
                return
        self._fill_entry(self.suggest_for, value)

    def _update_field_suggestions(self, field: str):
        text = self.vars[field].get().strip()
        if not text:
            self._hide_suggestions()
            return
        flights = list_flights(text)
        values = []
        seen = set()
        key = field
        for f in flights:
            v = f[key]
            if text.lower() in str(v).lower() and v not in seen:
                seen.add(v)
                values.append(v)
        if not values:
            self._hide_suggestions()
            return
        self.suggest_list.delete(0, tk.END)
        for v in values:
            self.suggest_list.insert(tk.END, v)
        self.suggest_for = field
        self._place_suggestions_below(self.entries[field])
        self._update_flightnumber_suggestions()

    def _update_flightnumber_suggestions(self):
        dep = self.vars["departure"].get().strip()
        dst = self.vars["destination"].get().strip()
        if not dep or not dst:
            txt = self.vars["flight_number"].get().strip()
            if not txt:
                return
            flights = list_flights(txt)
            seen = set()
            values = []
            for f in flights:
                fn = f["flight_number"]
                if txt.lower() in fn.lower() and fn not in seen:
                    seen.add(fn)
                    values.append(fn)
            if values:
                self.suggest_list.delete(0, tk.END)
                for v in values:
                    self.suggest_list.insert(tk.END, v)
                self.suggest_for = "flight_number"
                self._place_suggestions_below(self.entries["flight_number"])
            return

        flights = [
            f
            for f in list_flights("")
            if f["departure"].lower().startswith(dep.lower()) and f["destination"].lower().startswith(dst.lower())
        ]
        if not flights:
            self._hide_suggestions()
            return
        options = []
        for f in flights:
            try:
                avail = available_seats_for_flight(f["flight_number"], f["date"], f.get("time", "09:00"))
            except Exception:
                avail = 0
            options.append(f"{f['flight_number']} | {f['date']} {f.get('time','09:00')} | ${f['price']} | avail {avail}")
        self.suggest_list.delete(0, tk.END)
        for opt in options:
            self.suggest_list.insert(tk.END, opt)
        self.suggest_for = "flight_option"
        self._place_suggestions_below(self.entries["flight_number"])

    def _update_availability_label(self):
        fn = self.vars["flight_number"].get().strip()
        dt = self.vars["date"].get().strip()
        tm = self.vars["time"].get().strip()
        if not (fn and dt and tm):
            self.avail_var.set("")
            return
        try:
            avail = available_seats_for_flight(fn, dt, tm)
            self.avail_var.set(f"Available seats: {avail}")
        except Exception:
            self.avail_var.set("")

    def _load_flights_table(self):
        if not hasattr(self, "table"):
            return
        for iid in self.table.get_children():
            self.table.delete(iid)
        for f in list_flights(""):
            avail = available_seats_for_flight(f["flight_number"], f["date"], f.get("time", "09:00"))
            route = f"{f['departure']} → {f['destination']}"
            dt = f"{f['date']} {f.get('time','09:00')}"
            iid = f"{f['flight_number']}|{f['date']}|{f.get('time','09:00')}"
            self.table.insert("", "end", iid=iid, values=(f["flight_number"], route, dt, avail, f["price"], f.get("flight_class", "Economy")))

    def _on_table_select(self, e=None):
        sel = self.table.selection()
        if not sel:
            return
        key = sel[0]
        fn, dt, tm = key.split("|", 2)
        f = get_flight_by_number_date(fn, dt, tm)
        if not f:
            return
        self.vars["flight_number"].set(f["flight_number"])
        self.vars["departure"].set(f["departure"])
        self.vars["destination"].set(f["destination"])
        self.vars["date"].set(f["date"])
        self.vars["time"].set(f.get("time", "09:00"))
        try:
            self.entries["price"].configure(state="normal")
        except Exception:
            pass
        # store base price and compute display price according to selected class
        try:
            self._base_price = float(f["price"])
        except Exception:
            self._base_price = None
        cur_class = self.vars.get("flight_class").get().strip()
        if not cur_class:
            self.vars["flight_class"].set(str(f.get("flight_class", "Economy")))
        self._on_class_change()
        try:
            self.entries["price"].configure(state="readonly")
        except Exception:
            pass
        self.vars["flight_class"].set(str(f.get("flight_class", "Economy")))
        taken = reserved_seat_numbers(f["flight_number"], f["date"], f.get("time", "09:00"))
        total = int(f["total_seats"])
        options = [str(i) for i in range(1, total + 1) if str(i) not in taken]
        self.entries["seat_number"]["values"] = options
        if options:
            self.vars["seat_number"].set(options[0])
        self._update_availability_label()

    def _on_class_change(self):
        """Recompute price when class changes using simple multipliers."""
        sel_class = self.vars["flight_class"].get().strip()
        mult = {"Economy": 1.0, "Business": 1.5, "First": 2.0}
        try:
            base = float(self._base_price) if self._base_price is not None else float(self.vars["price"].get() or 0)
        except Exception:
            base = 0.0
        price = base * mult.get(sel_class, 1.0)
        try:
            self.entries["price"].configure(state="normal")
        except Exception:
            pass
        self.vars["price"].set(f"{price:.2f}")
        try:
            self.entries["price"].configure(state="readonly")
        except Exception:
            pass

    def _clear_form(self):
        today_str = str(date.today())
        for k in self.vars:
            if k == "date":
                self.vars[k].set(today_str)
            else:
                self.vars[k].set("")
