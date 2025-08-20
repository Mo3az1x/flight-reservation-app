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
        super().__init__()
        self.title("Flight Reservation App")
        self.geometry("1000x700")
        self.state("zoomed")
        self.style = ttk.Style()
        self.is_light = True
        # Configure initial theme (this sets ttk styles). We also set widget-level colors after creation.
        self.configure_theme(light=self.is_light)

        self.current_user = None
        container = ttk.Frame(self)
        container.pack(fill="both", expand=True)
        nav = ttk.Frame(container, style="Nav.TFrame")
        nav.pack(fill="x")
        # Grid columns: [brand][spacer][center buttons][spacer][right controls]
        nav.grid_columnconfigure(1, weight=1)
        nav.grid_columnconfigure(3, weight=1)

        self.brand_lbl = ttk.Label(nav, text="🌍 skyBooker", style="Nav.TLabel", font=("Segoe UI", 18, "bold"))
        self.brand_lbl.grid(row=0, column=0, padx=12, pady=8, sticky="w")

        self.center_nav = ttk.Frame(nav, style="Nav.TFrame")
        self.center_nav.grid(row=0, column=2, pady=0)
        ttk.Button(self.center_nav, text="Home", style="Nav.TButton", command=lambda: self.show_page('HomePage')).pack(side="left", padx=4, pady=8)
        ttk.Button(self.center_nav, text="Book", style="Nav.TButton", command=lambda: self.show_page('BookingPage')).pack(side="left", padx=4, pady=8)
        ttk.Button(self.center_nav, text="Reservations", style="Nav.TButton", command=lambda: self.show_page('ReservationsPage')).pack(side="left", padx=4, pady=8)
        # Admin button is hidden until a user logs in
        self.admin_btn = ttk.Button(self.center_nav, text="Admin", style="Nav.TButton", command=lambda: self.show_page('AdminFlightsPage'))

        right_frame = ttk.Frame(nav, style="Nav.TFrame")
        right_frame.grid(row=0, column=4, sticky="e")
        self.user_lbl = ttk.Label(right_frame, text="Not signed in", style="Nav.TLabel", font=("Segoe UI", 12))
        self.user_lbl.pack(side="left", padx=12)
        # Theme toggle button placed at top-right. Text updates depending on current theme.
        self.theme_btn = ttk.Button(right_frame, text=("🌙 Dark" if self.is_light else "☀️ Light"), style="Theme.TButton", command=self.toggle_theme)
        self.theme_btn.pack(side="left", padx=4, pady=8)

        self.logout_btn = ttk.Button(right_frame, text="Logout", style="Nav.TButton", command=self.logout)
        self.login_btn = ttk.Button(right_frame, text="Login", style="AuthNav.TButton", command=lambda: self.show_page('LoginPage'))
        self.signup_btn = ttk.Button(right_frame, text="Sign Up", style="AuthNav.TButton", command=lambda: self.show_page('SignupPage'))
        self.signup_btn.pack(side="left", padx=4, pady=8)
        self.login_btn.pack(side="left", padx=4, pady=8)

        self.stack = ttk.Frame(container)
        self.stack.pack(fill="both", expand=True)
        # Create a center wrapper that uses a 3x3 grid to center page content
        self.stack.grid_rowconfigure(0, weight=1)
        self.stack.grid_columnconfigure(0, weight=1)
        self.center_wrapper = ttk.Frame(self.stack, style="TFrame")
        self.center_wrapper.grid(row=0, column=0, sticky="nsew")
        # Spacer rows/cols to center content in middle cell (1,1)
        self.center_wrapper.grid_rowconfigure(0, weight=1)
        self.center_wrapper.grid_rowconfigure(2, weight=1)
        self.center_wrapper.grid_columnconfigure(0, weight=1)
        self.center_wrapper.grid_columnconfigure(2, weight=1)

        self.pages = {}
        for k, P in PAGES.items():
            frame = P(self.center_wrapper, self)
            self.pages[k] = frame
            frame.grid(row=1, column=1, sticky="nsew")
            frame.grid_remove()
        self.show_page('LoginPage')

    def show_page(self,key,**kwargs):
        # Hide all pages, then show the requested one to avoid overlap
        for f in self.pages.values():
            try:
                f.grid_remove()
            except Exception:
                pass
        page=self.pages[key]
        page.grid(row=1,column=1,sticky="nsew")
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
        # Show Admin button when logged in
        try:
            self.admin_btn.pack_forget()
        except Exception:
            pass
        self.admin_btn.pack(side="left",padx=4,pady=8)

    def logout(self):
        self.current_user=None
        self.user_lbl.config(text="Not signed in")
        try:
            self.logout_btn.pack_forget()
        except Exception: pass
        self.login_btn.pack(side="left",padx=4,pady=8); self.signup_btn.pack(side="left",padx=4,pady=8)
        # Hide Admin when logged out
        try:
            self.admin_btn.pack_forget()
        except Exception:
            pass
        self.show_page('LoginPage')

    def configure_theme(self,light=True):
        # Apply a consistent, professional palette depending on light/dark
        self.style.theme_use("clam")
        if light:
            # Light mode palette
            bg = "#f5f5f5"
            text = "#000000"
            primary = "#0078D7"
            secondary = "#E0E0E0"
            danger = "#D32F2F"
            tree_bg = "#FFFFFF"
            tree_text = "#000000"
            nav_bg = primary
            nav_text = "#ffffff"
        else:
            # Dark mode palette
            bg = "#1e1e1e"
            panel = "#2d2d2d"
            text = "#FFFFFF"
            primary = "#0A84FF"
            secondary = "#3a3a3a"
            danger = "#FF5F56"
            tree_bg = "#252526"
            tree_text = "#FFFFFF"
            nav_bg = panel
            nav_text = "#e0e0e0"

        # Root background
        try:
            self.configure(background=bg)
        except Exception:
            pass

        # Basic widget styles
        self.style.configure("TFrame",background=(bg if light else panel))
        self.style.configure("TLabel",background=(bg if light else panel),foreground=text,font=("Segoe UI",12))
        self.style.configure("Success.TLabel",background=(bg if light else panel),foreground=primary,font=("Segoe UI",11,"bold"))

        # Buttons
        self.style.configure("Primary.TButton",font=("Segoe UI",11,"bold"),padding=8,foreground="#ffffff",background=primary)
        self.style.configure("Secondary.TButton",font=("Segoe UI",11),padding=8,foreground=("#000000" if light else "#ffffff"),background=secondary)
        self.style.configure("Danger.TButton",font=("Segoe UI",11,"bold"),padding=8,foreground="#ffffff",background=danger)
        self.style.configure("TButton",font=("Segoe UI",11,"bold"),padding=8,foreground="#ffffff",background=primary)
        try:
            # Hover/active maps for buttons
            self.style.map("Primary.TButton",background=[("pressed",primary),("active",primary),("!disabled",primary)])
            self.style.map("Secondary.TButton",background=[("pressed",secondary),("active",secondary),("!disabled",secondary)])
            self.style.map("Danger.TButton",background=[("pressed",danger),("active",danger),("!disabled",danger)])
            self.style.map("TButton",background=[("pressed",primary),("active",primary),("!disabled",primary)])
        except Exception:
            pass

        # Entry/Combobox
        self.style.configure("TEntry",fieldbackground=("#ffffff" if light else panel),foreground=text)
        self.style.configure("TCombobox",fieldbackground=("#ffffff" if light else panel),foreground=text,background=("#ffffff" if light else panel))

        # Treeview
        self.style.configure("Treeview",background=tree_bg,fieldbackground=tree_bg,foreground=tree_text,font=("Segoe UI",11))
        self.style.configure("Treeview.Heading",background=(secondary if light else secondary),foreground=("#000000" if light else "#ffffff"),font=("Segoe UI",11,"bold"))
        try:
            # Selected row highlight
            sel_bg = primary if not light else "#0078D7"
            self.style.map("Treeview",background=[('selected', sel_bg)],foreground=[('selected', '#ffffff')])
        except Exception:
            pass

        # Nav styles
        self.style.configure("Nav.TFrame",background=nav_bg)
        self.style.configure("Nav.TLabel",background=nav_bg,foreground=nav_text,font=("Segoe UI",12,"bold"))
        self.style.configure("Nav.TButton",padding=8,foreground=nav_text,font=("Segoe UI",11,"bold"),background=nav_bg)
        self.style.configure("AuthNav.TButton",padding=8,foreground="#ffffff",font=("Segoe UI",11,"bold"),background=primary)

        # Apply small theme button style
        self.style.configure("Theme.TButton",padding=6,foreground=nav_text,font=("Segoe UI",10))

        # After configuring ttk styles, apply colors to existing widgets (tk widgets not handled by ttk styles)
        self.update_theme_widgets()

    def toggle_theme(self):
        self.is_light = not self.is_light
        self.configure_theme(light=self.is_light)
        # Update toggle button text/icon
        try:
            self.theme_btn.config(text=("🌙 Dark" if self.is_light else "☀️ Light"))
        except Exception:
            pass
        # Ensure all widgets update their colors
        self.update_theme_widgets()

    def update_theme_widgets(self):
        """Recursively walk widgets and apply bg/fg for non-ttk widgets and any additional tweaks.
        This helps ensure plain tk widgets and widgets created before the style change get updated.
        """
        def apply(w):
            # ttk widgets generally follow styles; for tk widgets, configure directly
            cls = w.winfo_class()
            try:
                if cls == 'Label' and not isinstance(w, ttk.Label):
                    w.config(bg=self.cget('background'), fg=("#000000" if self.is_light else "#ffffff"))
                elif cls == 'Frame' and not isinstance(w, ttk.Frame):
                    w.config(bg=("#f5f5f5" if self.is_light else "#2d2d2d"))
                elif cls == 'Button' and not isinstance(w, ttk.Button):
                    # plain tk buttons get a neutral style
                    w.config(bg=("#0078D7" if self.is_light else "#0A84FF"), fg="#ffffff", activebackground=("#005a9e" if self.is_light else "#0666d9"))
                elif cls == 'Entry' and not isinstance(w, ttk.Entry):
                    w.config(bg=("#ffffff" if self.is_light else "#2d2d2d"), fg=("#000000" if self.is_light else "#ffffff"))
            except Exception:
                pass
            # Special handling for Treeview widgets to ensure tag/selection colors
            if isinstance(w, ttk.Treeview):
                try:
                    w.configure(background=("#FFFFFF" if self.is_light else "#252526"),foreground=("#000000" if self.is_light else "#ffffff"),fieldbackground=("#FFFFFF" if self.is_light else "#252526"))
                    style_map_bg = "#0078D7" if self.is_light else "#0A84FF"
                    # On some platforms this influences selection appearance
                    w.tag_configure('selected', background=style_map_bg, foreground='#ffffff')
                except Exception:
                    pass
            # Recurse
            for c in w.winfo_children():
                apply(c)
        apply(self)

def main():
    init_db(); app=App(); app.mainloop()

if __name__=="__main__": main()
