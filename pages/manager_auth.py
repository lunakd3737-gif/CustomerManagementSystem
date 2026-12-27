import sqlite3
from tkinter import messagebox

import customtkinter as ctk

from database import (
    authenticate_user,
    has_manager_account,
    register_manager,
)

BLACK = "#161B1C"
GREEN = "#C9EF63"
GREY = "#A7B2A9"
WHITE = "#F7F8F2"


def create_manager_auth_app():
    app = ctk.CTk()
    app.title("Manager Login - Customer Management System")
    app.geometry("950x600")
    app.minsize(850, 550)
    app.configure(fg_color=WHITE)
    state = {"app": app}

    left_panel = ctk.CTkFrame(app, fg_color=BLACK, corner_radius=0, width=380)
    left_panel.pack(side="left", fill="both")
    left_panel.pack_propagate(False)
    ctk.CTkLabel(
        left_panel, text="CMS", font=("Arial", 65, "bold"), text_color=GREEN
    ).pack(pady=(110, 20))
    ctk.CTkLabel(
        left_panel, text="Manager Access",
        font=("Arial", 24, "bold"), text_color=WHITE
    ).pack(pady=10)
    ctk.CTkLabel(
        left_panel, text="SECURE  •  SIMPLE  •  LOCAL",
        font=("Arial", 12, "bold"), text_color=GREEN
    ).pack(pady=25)
    ctk.CTkLabel(
        left_panel, text="Manage customer records\nand update requests.",
        font=("Arial", 15), text_color=GREY
    ).pack(pady=35)

    state["right_panel"] = ctk.CTkFrame(app, fg_color=WHITE, corner_radius=0)
    state["right_panel"].pack(side="right", fill="both", expand=True)
    show_manager_login(state)
    return app


def clear_right_panel(state):
    for widget in state["right_panel"].winfo_children():
        widget.destroy()


def show_manager_login(state):
    clear_right_panel(state)
    panel = state["right_panel"]
    ctk.CTkLabel(
        panel, text="Manager Sign In", font=("Arial", 30, "bold"),
        text_color=BLACK
    ).pack(pady=(85, 5))
    ctk.CTkLabel(
        panel, text="Log in to manage customer records.", text_color=GREY
    ).pack(pady=(0, 25))

    state["username_entry"] = ctk.CTkEntry(
        panel, placeholder_text="Manager username", width=310, height=45
    )
    state["username_entry"].pack(pady=10)
    state["password_entry"] = ctk.CTkEntry(
        panel, placeholder_text="Password", show="*", width=310, height=45
    )
    state["password_entry"].pack(pady=10)
    ctk.CTkButton(
        panel, text="LOGIN", width=310, height=45, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        font=("Arial", 14, "bold"),
        command=lambda: login_manager(state)
    ).pack(pady=20)

    if not has_manager_account():
        ctk.CTkLabel(
            panel, text="First launch? Create the initial manager account.",
            text_color=GREY
        ).pack(pady=(5, 10))
        ctk.CTkButton(
            panel, text="CREATE FIRST MANAGER ACCOUNT", width=310, height=42,
            fg_color=BLACK, hover_color="#303B37", text_color=WHITE,
            command=lambda: show_manager_registration(state)
        ).pack()


def show_manager_registration(state):
    if has_manager_account():
        messagebox.showerror(
            "Manager Setup",
            "The first manager account already exists. Sign in, then use "
            "Add Manager Account from the dashboard to create another.",
            parent=state["app"]
        )
        show_manager_login(state)
        return

    clear_right_panel(state)
    panel = state["right_panel"]
    ctk.CTkLabel(
        panel, text="Create First Manager Account",
        font=("Arial", 25, "bold"), text_color=BLACK
    ).pack(pady=(35, 5))
    ctk.CTkLabel(
        panel, text="This setup option is available only before a manager exists.",
        text_color=GREY
    ).pack(pady=(0, 12))

    for key, placeholder, hidden in (
        ("full_name_entry", "Full Name", False),
        ("username_entry", "Username", False),
        ("password_entry", "Password", True),
        ("confirm_password_entry", "Confirm Password", True),
    ):
        entry = ctk.CTkEntry(
            panel, placeholder_text=placeholder, width=310, height=40,
            show="*" if hidden else ""
        )
        entry.pack(pady=7)
        state[key] = entry

    ctk.CTkButton(
        panel, text="CREATE MANAGER ACCOUNT", width=310, height=43,
        fg_color=GREEN, hover_color="#B5DB4E", text_color=BLACK,
        font=("Arial", 13, "bold"),
        command=lambda: register_first_manager(state)
    ).pack(pady=12)
    ctk.CTkButton(
        panel, text="BACK TO LOGIN", width=310, height=38,
        fg_color=BLACK, hover_color="#303B37", text_color=WHITE,
        command=lambda: show_manager_login(state)
    ).pack(pady=5)


def register_first_manager(state):
    full_name = state["full_name_entry"].get().strip()
    username = state["username_entry"].get().strip()
    password = state["password_entry"].get()
    confirmation = state["confirm_password_entry"].get()

    if not full_name or not username or not password or not confirmation:
        messagebox.showwarning(
            "Missing Information", "Please complete all fields.",
            parent=state["app"]
        )
        return
    if password != confirmation:
        messagebox.showerror(
            "Password Error", "Passwords do not match.",
            parent=state["app"]
        )
        return

    try:
        success, message = register_manager(full_name, username, password)
    except sqlite3.Error as error:
        messagebox.showerror(
            "Manager Registration Error", str(error), parent=state["app"]
        )
        return
    if success:
        messagebox.showinfo("Manager Setup", message, parent=state["app"])
        show_manager_login(state)
    else:
        messagebox.showerror(
            "Manager Registration Failed", message, parent=state["app"]
        )


def login_manager(state):
    username = state["username_entry"].get().strip()
    password = state["password_entry"].get()
    if not username or not password:
        messagebox.showwarning(
            "Missing Information", "Please enter your username and password.",
            parent=state["app"]
        )
        return

    try:
        user = authenticate_user(
            username, password, expected_role="Manager"
        )
    except sqlite3.Error as error:
        messagebox.showerror(
            "Manager Login Error", str(error), parent=state["app"]
        )
        return
    if not user:
        messagebox.showerror(
            "Login Failed", "Manager account not found or credentials are incorrect.",
            parent=state["app"]
        )
        return

    manager = {
        key: user[key]
        for key in ("id", "full_name", "username", "role")
    }
    state["app"].destroy()
    from pages.dashboard import create_dashboard_app

    dashboard = create_dashboard_app(manager)
    dashboard.mainloop()
