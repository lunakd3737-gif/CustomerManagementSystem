import customtkinter as ctk
from tkinter import messagebox

from database import register_user, authenticate_user

BLACK = "#161B1C"
GREEN = "#C9EF63"
GREY = "#A7B2A9"
WHITE = "#F7F8F2"


def create_welcome_app(return_to_manager=False):
    app = ctk.CTk()
    app.title("Customer Management System")
    app.geometry("950x600")
    app.minsize(850, 550)
    app.configure(fg_color=WHITE)

    state = {"app": app, "return_to_manager": return_to_manager}

    left_panel = ctk.CTkFrame(app, fg_color=BLACK, corner_radius=0, width=380)
    left_panel.pack(side="left", fill="both")
    left_panel.pack_propagate(False)

    ctk.CTkLabel(
        left_panel, text="CMS", font=("Arial", 65, "bold"), text_color=GREEN
    ).pack(pady=(110, 20))
    ctk.CTkLabel(
        left_panel, text="Customer Management\nSystem",
        font=("Arial", 24, "bold"), text_color=WHITE
    ).pack(pady=10)
    ctk.CTkLabel(
        left_panel, text="SMART  •  SIMPLE  •  POWERFUL",
        font=("Arial", 12, "bold"), text_color=GREEN
    ).pack(pady=25)
    ctk.CTkLabel(
        left_panel, text="Manage Customers.\nGrow Your Business.",
        font=("Arial", 15), text_color=GREY
    ).pack(pady=35)

    state["right_panel"] = ctk.CTkFrame(app, fg_color=WHITE, corner_radius=0)
    state["right_panel"].pack(side="right", fill="both", expand=True)
    show_login(state)
    return app


def clear_right_panel(state):
    for widget in state["right_panel"].winfo_children():
        widget.destroy()


def show_login(state):
    clear_right_panel(state)
    panel = state["right_panel"]

    ctk.CTkLabel(
        panel, text="Welcome Back!", font=("Arial", 30, "bold"), text_color=BLACK
    ).pack(pady=(85, 5))
    ctk.CTkLabel(
        panel, text="Login to your account", text_color=GREY
    ).pack(pady=(0, 30))

    state["username_entry"] = ctk.CTkEntry(
        panel, placeholder_text="Username", width=310, height=45
    )
    state["username_entry"].pack(pady=10)
    state["password_entry"] = ctk.CTkEntry(
        panel, placeholder_text="Password", show="*", width=310, height=45
    )
    state["password_entry"].pack(pady=10)
    state["show_password_var"] = ctk.BooleanVar(value=False)

    ctk.CTkCheckBox(
        panel, text="Show password", variable=state["show_password_var"],
        command=lambda: toggle_login_password(state), text_color=BLACK,
        fg_color=GREEN, hover_color=GREEN
    ).pack(pady=10)
    ctk.CTkButton(
        panel, text="LOGIN", width=310, height=45, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK, font=("Arial", 14, "bold"),
        command=lambda: login(state)
    ).pack(pady=20)
    ctk.CTkLabel(
        panel, text="Don't have an account?", text_color=GREY
    ).pack(pady=(5, 10))
    ctk.CTkButton(
        panel, text="CREATE NEW ACCOUNT", width=310, height=42,
        fg_color=BLACK, hover_color="#303B37", text_color=WHITE,
        command=lambda: show_register(state)
    ).pack()
    if state["return_to_manager"]:
        ctk.CTkButton(
            panel, text="BACK TO MANAGER LOGIN", width=310, height=38,
            fg_color="transparent", hover_color="#E7EAE3", text_color=BLACK,
            command=lambda: return_to_manager(state)
        ).pack(pady=(10, 0))
def toggle_login_password(state):
    state["password_entry"].configure(
        show="" if state["show_password_var"].get() else "*"
    )


def return_to_manager(state):
    state["app"].destroy()
    from pages.manager_auth import create_manager_auth_app

    app = create_manager_auth_app()
    app.mainloop()


def login(state):
    username = state["username_entry"].get().strip()
    password = state["password_entry"].get()
    if not username or not password:
        messagebox.showwarning(
            "Missing Information", "Please enter your username and password."
        )
        return

    try:
        user = authenticate_user(
            username, password, expected_role="Customer"
        )
        if not user:
            messagebox.showerror(
                "Login Failed",
                "Customer account not found or the credentials are incorrect."
            )
            return

        messagebox.showinfo("Success", f"Welcome {user['full_name']}!")
        state["app"].destroy()
        from pages.customer_portal import create_customer_portal_app

        portal = create_customer_portal_app(
            user=user,
            return_to_manager=state["return_to_manager"]
        )
        portal.mainloop()
    except Exception as error:
        messagebox.showerror("Login Error", str(error))


def show_register(state):
    clear_right_panel(state)
    panel = state["right_panel"]
    ctk.CTkLabel(
        panel, text="Create Account", font=("Arial", 28, "bold"), text_color=BLACK
    ).pack(pady=(45, 5))
    ctk.CTkLabel(
        panel, text="Register to use the system", text_color=GREY
    ).pack(pady=(0, 15))

    fields = (
        ("full_name_entry", "Full Name", False),
        ("new_username_entry", "Username", False),
        ("new_password_entry", "Password", True),
        ("confirm_password_entry", "Confirm Password", True),
    )
    for key, placeholder, hidden in fields:
        entry = ctk.CTkEntry(
            panel, placeholder_text=placeholder, width=310, height=40,
            show="*" if hidden else ""
        )
        entry.pack(pady=7)
        state[key] = entry

    ctk.CTkLabel(
        panel, text="Gender (cannot be changed later)",
        font=("Arial", 11, "bold"), text_color=BLACK
    ).pack(anchor="w", padx=95, pady=(4, 2))
    state["register_gender"] = ctk.CTkComboBox(
        panel,
        values=["Male", "Female"],
        width=310,
        height=36
    )
    state["register_gender"].pack(pady=(0, 7))
    state["register_gender"].set("")

    state["register_show_var"] = ctk.BooleanVar(value=False)
    ctk.CTkCheckBox(
        panel, text="Show passwords", variable=state["register_show_var"],
        command=lambda: toggle_register_password(state), text_color=BLACK,
        fg_color=GREEN, hover_color=GREEN
    ).pack(pady=7)
    ctk.CTkButton(
        panel, text="CREATE ACCOUNT", width=310, height=43,
        fg_color=GREEN, hover_color="#B5DB4E", text_color=BLACK,
        font=("Arial", 13, "bold"), command=lambda: register(state)
    ).pack(pady=12)
    ctk.CTkButton(
        panel, text="BACK TO LOGIN", width=310, height=38,
        fg_color=BLACK, hover_color="#303B37", text_color=WHITE,
        command=lambda: show_login(state)
    ).pack(pady=5)


def toggle_register_password(state):
    show = "" if state["register_show_var"].get() else "*"
    state["new_password_entry"].configure(show=show)
    state["confirm_password_entry"].configure(show=show)


def register(state):
    full_name = state["full_name_entry"].get().strip()
    username = state["new_username_entry"].get().strip()
    password = state["new_password_entry"].get()
    confirm_password = state["confirm_password_entry"].get()
    gender = state["register_gender"].get()

    if not full_name or not username or not password or not confirm_password:
        messagebox.showwarning("Missing Information", "Please complete all fields.")
        return
    if password != confirm_password:
        messagebox.showerror("Password Error", "Passwords do not match.")
        return
    if len(password) < 6:
        messagebox.showwarning(
            "Weak Password", "Password must contain at least 6 characters."
        )
        return
    if gender not in ("Male", "Female"):
        messagebox.showwarning(
            "Missing Information", "Please select a gender."
        )
        return

    try:
        success, message = register_user(
            full_name=full_name, username=username, password=password,
            gender=gender
        )
        if success:
            messagebox.showinfo("Success", message)
            show_login(state)
        else:
            messagebox.showerror("Registration Failed", message)
    except Exception as error:
        messagebox.showerror("Registration Error", str(error))


if __name__ == "__main__":
    create_welcome_app().mainloop()
