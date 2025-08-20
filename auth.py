import tkinter as tk
from tkinter import ttk, messagebox
from database import authenticate_user, create_user


class LoginPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=12)
        self.controller = controller

        frame = ttk.Frame(self)
        frame.pack(expand=True)
        ttk.Label(frame, text="🔐 Login", font=("Segoe UI", 24, "bold")).pack(pady=18)

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        # larger, more readable inputs
        row1 = ttk.Frame(frame)
        row1.pack(pady=10)
        ttk.Label(row1, text="Email / Username:", width=18, font=("Segoe UI", 12)).pack(side="left")
        ttk.Entry(row1, textvariable=self.username_var, width=36, font=("Segoe UI", 12)).pack(side="left")

        row2 = ttk.Frame(frame)
        row2.pack(pady=10)
        ttk.Label(row2, text="Password:", width=18, font=("Segoe UI", 12)).pack(side="left")
        ttk.Entry(row2, textvariable=self.password_var, show="*", width=36, font=("Segoe UI", 12)).pack(side="left")

        ttk.Button(frame, text="Login", style="Primary.TButton", command=self.login).pack(pady=12)
        ttk.Button(frame, text="No account? Sign up", style="Secondary.TButton", command=lambda: self.controller.show_page('SignupPage')).pack()

    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        if not username or not password:
            messagebox.showwarning("Validation", "Username and password required")
            return
        user = authenticate_user(username, password)
        if not user:
            messagebox.showerror("Login failed", "Invalid credentials")
            return
        self.controller.set_current_user(user)
        messagebox.showinfo("Welcome", f"Logged in as {user.get('username', username)}")
        self.controller.show_page('HomePage')


class SignupPage(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=12)
        self.controller = controller

        frame = ttk.Frame(self)
        frame.pack(expand=True)
        ttk.Label(frame, text="📝 Sign Up", font=("Segoe UI", 24, "bold")).pack(pady=18)

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        row1 = ttk.Frame(frame)
        row1.pack(pady=10)
        ttk.Label(row1, text="Email:", width=18, font=("Segoe UI", 12)).pack(side="left")
        ttk.Entry(row1, textvariable=self.username_var, width=36, font=("Segoe UI", 12)).pack(side="left")

        row2 = ttk.Frame(frame)
        row2.pack(pady=10)
        ttk.Label(row2, text="Password:", width=18, font=("Segoe UI", 12)).pack(side="left")
        ttk.Entry(row2, textvariable=self.password_var, show="*", width=36, font=("Segoe UI", 12)).pack(side="left")

        ttk.Button(frame, text="Create Account", style="Primary.TButton", command=self.signup).pack(pady=12)
        ttk.Button(frame, text="Back to Login", style="Secondary.TButton", command=lambda: self.controller.show_page('LoginPage')).pack()

    def signup(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        if not username or not password:
            messagebox.showwarning("Validation", "Email and password required")
            return
        if "@" not in username or "." not in username:
            messagebox.showwarning("Validation", "Please enter a valid email address")
            return
        if len(password) < 6:
            messagebox.showwarning("Validation", "Password must be at least 6 characters")
            return
        try:
            create_user(username, password)
            messagebox.showinfo("Success", "Account created. Please login.")
            self.controller.show_page('LoginPage')
        except Exception as e:
            messagebox.showerror("Error", str(e))


