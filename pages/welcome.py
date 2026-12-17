
import customtkinter as ctk
from tkinter import messagebox

from database import register_user, authenticate_user

# ================= COLORS =================

BLACK = "#161B1C"
GREEN = "#C9EF63"
GREY = "#A7B2A9"
WHITE = "#F7F8F2"


class WelcomeApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Customer Management System")
        self.geometry("950x600")
        self.minsize(850, 550)
        self.configure(fg_color=WHITE)

        self.create_interface()

    # ================= MAIN INTERFACE =================

    def create_interface(self):

        self.left_panel = ctk.CTkFrame(
            self,
            fg_color=BLACK,
            corner_radius=0,
            width=380
        )
        self.left_panel.pack(side="left", fill="both")
        self.left_panel.pack_propagate(False)

        ctk.CTkLabel(
            self.left_panel,
            text="CMS",
            font=("Arial", 65, "bold"),
            text_color=GREEN
        ).pack(pady=(110, 20))

        ctk.CTkLabel(
            self.left_panel,
            text="Customer Management\nSystem",
            font=("Arial", 24, "bold"),
            text_color=WHITE
        ).pack(pady=10)

        ctk.CTkLabel(
            self.left_panel,
            text="SMART  •  SIMPLE  •  POWERFUL",
            font=("Arial", 12, "bold"),
            text_color=GREEN
        ).pack(pady=25)

        ctk.CTkLabel(
            self.left_panel,
            text="Manage Customers.\nGrow Your Business.",
            font=("Arial", 15),
            text_color=GREY
        ).pack(pady=35)

        self.right_panel = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=0
        )
        self.right_panel.pack(
            side="right",
            fill="both",
            expand=True
        )

        self.show_login()

    # ================= CLEAR FORM =================

    def clear_right_panel(self):

        for widget in self.right_panel.winfo_children():
            widget.destroy()

    # ================= LOGIN SCREEN =================

    def show_login(self):

        self.clear_right_panel()

        ctk.CTkLabel(
            self.right_panel,
            text="Welcome Back!",
            font=("Arial", 30, "bold"),
            text_color=BLACK
        ).pack(pady=(85, 5))

        ctk.CTkLabel(
            self.right_panel,
            text="Login to your account",
            text_color=GREY
        ).pack(pady=(0, 30))

        self.username_entry = ctk.CTkEntry(
            self.right_panel,
            placeholder_text="Username",
            width=310,
            height=45
        )
        self.username_entry.pack(pady=10)

        self.password_entry = ctk.CTkEntry(
            self.right_panel,
            placeholder_text="Password",
            show="*",
            width=310,
            height=45
        )
        self.password_entry.pack(pady=10)

        self.show_password_var = ctk.BooleanVar(value=False)

        ctk.CTkCheckBox(
            self.right_panel,
            text="Show password",
            variable=self.show_password_var,
            command=self.toggle_login_password,
            text_color=BLACK,
            fg_color=GREEN,
            hover_color=GREEN
        ).pack(pady=10)

        ctk.CTkButton(
            self.right_panel,
            text="LOGIN",
            width=310,
            height=45,
            fg_color=GREEN,
            hover_color="#B5DB4E",
            text_color=BLACK,
            font=("Arial", 14, "bold"),
            command=self.login
        ).pack(pady=20)

        ctk.CTkLabel(
            self.right_panel,
            text="Don't have an account?",
            text_color=GREY
        ).pack(pady=(5, 10))

        ctk.CTkButton(
            self.right_panel,
            text="CREATE NEW ACCOUNT",
            width=310,
            height=42,
            fg_color=BLACK,
            hover_color="#303B37",
            text_color=WHITE,
            command=self.show_register
        ).pack()

    # ================= SHOW PASSWORD =================

    def toggle_login_password(self):

        if self.show_password_var.get():
            self.password_entry.configure(show="")
        else:
            self.password_entry.configure(show="*")

    # ================= LOGIN FUNCTION =================

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showwarning(
                "Missing Information",
                "Please enter your username and password."
            )
            return

        try:
            user = authenticate_user(username, password)

            if not user:
                messagebox.showerror(
                    "Login Failed",
                    "Incorrect username or password."
                )
                return

            messagebox.showinfo(
                "Success",
                f"Welcome {user['full_name']}!"
            )

            # Open Dashboard after successful login
            self.destroy()

            from pages.dashboard import DashboardApp

            dashboard = DashboardApp(user=user)
            dashboard.mainloop()

        except Exception as error:
            messagebox.showerror(
                "Login Error",
                str(error)
            )

    # ================= REGISTER SCREEN =================

    def show_register(self):

        self.clear_right_panel()

        ctk.CTkLabel(
            self.right_panel,
            text="Create Account",
            font=("Arial", 28, "bold"),
            text_color=BLACK
        ).pack(pady=(45, 5))

        ctk.CTkLabel(
            self.right_panel,
            text="Register to use the system",
            text_color=GREY
        ).pack(pady=(0, 15))

        self.full_name_entry = ctk.CTkEntry(
            self.right_panel,
            placeholder_text="Full Name",
            width=310,
            height=40
        )
        self.full_name_entry.pack(pady=7)

        self.new_username_entry = ctk.CTkEntry(
            self.right_panel,
            placeholder_text="Username",
            width=310,
            height=40
        )
        self.new_username_entry.pack(pady=7)

        self.new_password_entry = ctk.CTkEntry(
            self.right_panel,
            placeholder_text="Password",
            show="*",
            width=310,
            height=40
        )
        self.new_password_entry.pack(pady=7)

        self.confirm_password_entry = ctk.CTkEntry(
            self.right_panel,
            placeholder_text="Confirm Password",
            show="*",
            width=310,
            height=40
        )
        self.confirm_password_entry.pack(pady=7)

        self.register_show_var = ctk.BooleanVar(value=False)

        ctk.CTkCheckBox(
            self.right_panel,
            text="Show passwords",
            variable=self.register_show_var,
            command=self.toggle_register_password,
            text_color=BLACK,
            fg_color=GREEN,
            hover_color=GREEN
        ).pack(pady=7)

        ctk.CTkButton(
            self.right_panel,
            text="CREATE ACCOUNT",
            width=310,
            height=43,
            fg_color=GREEN,
            hover_color="#B5DB4E",
            text_color=BLACK,
            font=("Arial", 13, "bold"),
            command=self.register
        ).pack(pady=12)

        ctk.CTkButton(
            self.right_panel,
            text="BACK TO LOGIN",
            width=310,
            height=38,
            fg_color=BLACK,
            hover_color="#303B37",
            text_color=WHITE,
            command=self.show_login
        ).pack(pady=5)

    # ================= REGISTER PASSWORD =================

    def toggle_register_password(self):

        if self.register_show_var.get():
            self.new_password_entry.configure(show="")
            self.confirm_password_entry.configure(show="")
        else:
            self.new_password_entry.configure(show="*")
            self.confirm_password_entry.configure(show="*")

    # ================= REGISTER FUNCTION =================

    def register(self):

        full_name = self.full_name_entry.get().strip()
        username = self.new_username_entry.get().strip()
        password = self.new_password_entry.get()
        confirm_password = self.confirm_password_entry.get()

        if not full_name or not username or not password or not confirm_password:
            messagebox.showwarning(
                "Missing Information",
                "Please complete all fields."
            )
            return

        if password != confirm_password:
            messagebox.showerror(
                "Password Error",
                "Passwords do not match."
            )
            return

        if len(password) < 6:
            messagebox.showwarning(
                "Weak Password",
                "Password must contain at least 6 characters."
            )
            return

        try:
            success, message = register_user(
                full_name=full_name,
                username=username,
                password=password
            )

            if success:
                messagebox.showinfo(
                    "Success",
                    message
                )
                self.show_login()
            else:
                messagebox.showerror(
                    "Registration Failed",
                    message
                )

        except Exception as error:
            messagebox.showerror(
                "Registration Error",
                str(error)
            )


if __name__ == "__main__":
    app = WelcomeApp()
    app.mainloop()
