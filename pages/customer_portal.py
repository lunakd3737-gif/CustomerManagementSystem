import sqlite3
from tkinter import messagebox

import customtkinter as ctk

from database import (
    create_customer_update_request,
    get_customer_record_for_user,
    get_latest_customer_update_request,
    get_pending_customer_update,
    get_user_profile,
    update_user_profile,
)

BLACK = "#161B1C"
GREEN = "#C9EF63"
GREY = "#A7B2A9"
WHITE = "#F7F8F2"


def create_customer_portal_app(user, return_to_manager=False):
    user_id = user.get("id") if user else None
    customer = get_user_profile(user_id) if user_id else None
    if (
        not customer
        or customer.get("role") != "Customer"
        or customer.get("status") != "Active"
    ):
        raise PermissionError("An active customer account is required.")

    root = ctk.CTk()
    root.title("Customer Portal")
    root.geometry("1000x700")
    root.minsize(850, 620)
    root.configure(fg_color=WHITE)
    state = {
        "root": root,
        "user": customer,
        "record": None,
        "return_to_manager": return_to_manager,
    }

    build_customer_portal(state)
    return root


def build_customer_portal(state):
    root = state["root"]
    customer = state["user"]
    header = ctk.CTkFrame(root, height=70, fg_color=BLACK, corner_radius=0)
    header.pack(fill="x")
    ctk.CTkLabel(
        header, text="CUSTOMER PORTAL",
        font=("Arial", 22, "bold"), text_color=GREEN
    ).pack(side="left", padx=25, pady=18)
    ctk.CTkButton(
        header, text="REFRESH", width=90, fg_color=BLACK,
        hover_color="#303B37", text_color=WHITE,
        command=lambda: refresh_customer_portal(state)
    ).pack(side="right", padx=(0, 10))
    ctk.CTkButton(
        header, text="LOG OUT", width=100, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        command=lambda: logout(state)
    ).pack(side="right", padx=(0, 20))

    ctk.CTkLabel(
        root,
        text=f"Welcome, {customer.get('full_name') or customer.get('username', '')}",
        font=("Arial", 23, "bold"), text_color=BLACK
    ).pack(anchor="w", padx=25, pady=(20, 3))
    ctk.CTkLabel(
        root,
        text="Manage your account profile and view your customer record.",
        font=("Arial", 13), text_color=GREY
    ).pack(anchor="w", padx=25, pady=(0, 15))

    content = ctk.CTkFrame(root, fg_color=WHITE)
    content.pack(fill="both", expand=True, padx=20, pady=(0, 20))
    content.grid_columnconfigure((0, 1), weight=1)
    content.grid_rowconfigure(0, weight=1)
    create_profile_section(state, content)
    create_record_section(state, content)
    refresh_customer_record(state)


def create_profile_section(state, parent):
    frame = ctk.CTkFrame(
        parent, fg_color=WHITE, border_width=1, border_color=GREY,
        corner_radius=10
    )
    frame.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=5)
    ctk.CTkLabel(
        frame, text="ACCOUNT PROFILE", font=("Arial", 17, "bold"),
        text_color=BLACK
    ).pack(anchor="w", padx=18, pady=(18, 3))
    ctk.CTkLabel(
        frame, text="Changes here save immediately to your login profile.",
        font=("Arial", 11), text_color=GREY, wraplength=360, justify="left"
    ).pack(anchor="w", padx=18, pady=(0, 12))

    user_data = state["user"]
    entries = {}
    for label, key in (
        ("Full Name", "full_name"), ("Username", "username"),
        ("Email Address", "email"), ("Phone Number", "phone")
    ):
        ctk.CTkLabel(
            frame, text=label, font=("Arial", 11, "bold"), text_color=BLACK
        ).pack(anchor="w", padx=18, pady=(8, 2))
        entry = ctk.CTkEntry(frame, height=36)
        entry.pack(fill="x", padx=18)
        entry.insert(0, str(user_data.get(key) or ""))
        if key == "username":
            entry.configure(state="disabled")
        entries[key] = entry
    state["profile_entries"] = entries
    ctk.CTkButton(
        frame, text="SAVE PROFILE", height=40, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        command=lambda: save_profile(state)
    ).pack(fill="x", padx=18, pady=20)


def refresh_customer_portal(state):
    try:
        customer = get_user_profile(state["user"]["id"])
    except sqlite3.Error as error:
        messagebox.showerror(
            "Refresh Error", str(error), parent=state["root"]
        )
        return
    if (
        not customer
        or customer.get("role") != "Customer"
        or customer.get("status") != "Active"
    ):
        messagebox.showerror(
            "Refresh Error",
            "This customer account is no longer active. Please log out.",
            parent=state["root"]
        )
        return

    state["user"] = customer
    for widget in state["root"].winfo_children():
        widget.destroy()
    build_customer_portal(state)


def save_profile(state):
    entries = state["profile_entries"]
    full_name = entries["full_name"].get().strip()
    email = entries["email"].get().strip()
    phone = entries["phone"].get().strip()
    if not full_name:
        messagebox.showwarning(
            "Profile Validation", "Full name is required.",
            parent=state["root"]
        )
        return
    try:
        success, message = update_user_profile(
            state["user"]["id"], full_name, email, phone
        )
        if success:
            state["user"].update(
                {"full_name": full_name, "email": email, "phone": phone}
            )
            messagebox.showinfo("Profile", message, parent=state["root"])
        else:
            messagebox.showerror("Profile", message, parent=state["root"])
    except Exception as error:
        messagebox.showerror(
            "Profile Error", str(error), parent=state["root"]
        )


def create_record_section(state, parent):
    frame = ctk.CTkFrame(
        parent, fg_color=WHITE, border_width=1, border_color=GREY,
        corner_radius=10
    )
    frame.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=5)
    ctk.CTkLabel(
        frame, text="MY CUSTOMER RECORD", font=("Arial", 17, "bold"),
        text_color=BLACK
    ).pack(anchor="w", padx=18, pady=(18, 3))
    ctk.CTkLabel(
        frame, text="Record changes are sent to a manager for review.",
        font=("Arial", 11), text_color=GREY
    ).pack(anchor="w", padx=18, pady=(0, 12))

    state["record_values"] = {}
    for label, key in (
        ("Customer ID", "customer_id"), ("First Name", "first_name"),
        ("Last Name", "last_name"), ("Gender", "gender"),
        ("Phone", "phone"), ("Email", "email"), ("Address", "address"),
        ("Status", "status"), ("Customer Type", "customer_type")
    ):
        row = ctk.CTkFrame(frame, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=4)
        ctk.CTkLabel(
            row, text=label + ":", width=115, anchor="w",
            font=("Arial", 11, "bold"), text_color=BLACK
        ).pack(side="left")
        value = ctk.CTkLabel(
            row, text="—", anchor="w", text_color=BLACK, wraplength=260
        )
        value.pack(side="left", fill="x", expand=True)
        state["record_values"][key] = value

    state["pending_label"] = ctk.CTkLabel(
        frame, text="", text_color=GREY, wraplength=360, justify="left"
    )
    state["pending_label"].pack(anchor="w", padx=18, pady=(12, 4))
    state["request_button"] = ctk.CTkButton(
        frame, text="REQUEST RECORD UPDATE", height=40, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        command=lambda: open_update_request(state)
    )
    state["request_button"].pack(fill="x", padx=18, pady=(8, 18))


def refresh_customer_record(state):
    try:
        record = get_customer_record_for_user(state["user"]["id"])
        state["record"] = record
        if not record:
            for value in state["record_values"].values():
                value.configure(text="Not linked")
            state["pending_label"].configure(
                text="No customer record is linked to this account. "
                     "Please contact the manager."
            )
            state["request_button"].configure(state="disabled")
            return

        for key, label in state["record_values"].items():
            label.configure(text=str(record.get(key) or "—"))

        pending = get_pending_customer_update(state["user"]["id"])
        if pending:
            state["pending_label"].configure(
                text=f"Request #{pending['id']} is awaiting manager review."
            )
            state["request_button"].configure(state="disabled")
        else:
            latest = get_latest_customer_update_request(state["user"]["id"])
            if latest:
                status = latest["status"].lower()
                note = latest.get("manager_notes", "").strip()
                message = f"Last update request: {status}."
                if note:
                    message += f" Manager note: {note}"
                state["pending_label"].configure(text=message)
            else:
                state["pending_label"].configure(
                    text="No previous update request."
                )
            state["request_button"].configure(state="normal")
    except Exception as error:
        messagebox.showerror(
            "Customer Record Error", str(error), parent=state["root"]
        )


def open_update_request(state):
    record = state.get("record")
    if not record:
        messagebox.showerror(
            "Customer Record", "No customer record is linked to this account.",
            parent=state["root"]
        )
        return

    window = ctk.CTkToplevel(state["root"])
    window.title("Request Customer Record Update")
    window.geometry("520x640")
    window.configure(fg_color=WHITE)
    window.resizable(False, False)
    window.transient(state["root"])
    window.grab_set()
    ctk.CTkLabel(
        window, text="REQUEST A RECORD UPDATE",
        font=("Arial", 19, "bold"), text_color=BLACK
    ).pack(pady=(20, 4))
    ctk.CTkLabel(
        window, text="Your request will be reviewed by a manager.",
        text_color=GREY
    ).pack(pady=(0, 12))

    fields = {}
    for label, key in (
        ("First Name", "first_name"), ("Last Name", "last_name"),
        ("Phone", "phone"), ("Email", "email"), ("Address", "address")
    ):
        ctk.CTkLabel(
            window, text=label, font=("Arial", 11, "bold"),
            text_color=BLACK
        ).pack(anchor="w", padx=35, pady=(7, 2))
        entry = ctk.CTkEntry(window, width=450, height=34)
        entry.pack(padx=35)
        entry.insert(0, str(record.get(key) or ""))
        fields[key] = entry

    ctk.CTkButton(
        window, text="SUBMIT REQUEST", height=40, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        command=lambda: submit_update_request(state, window, fields)
    ).pack(fill="x", padx=35, pady=(20, 8))
    ctk.CTkButton(
        window, text="CANCEL", height=36, fg_color=BLACK,
        text_color=WHITE, command=window.destroy
    ).pack(fill="x", padx=35)


def submit_update_request(state, window, fields):
    changes = {
        key: entry.get().strip()
        for key, entry in fields.items()
    }
    try:
        success, message = create_customer_update_request(
            state["user"]["id"], changes
        )
        if success:
            messagebox.showinfo("Update Request", message, parent=window)
            window.destroy()
            refresh_customer_record(state)
        else:
            messagebox.showerror("Update Request", message, parent=window)
    except Exception as error:
        messagebox.showerror(
            "Update Request Error", str(error), parent=window
        )


def logout(state):
    if not messagebox.askyesno(
        "Logout", "Are you sure you want to logout?", parent=state["root"]
    ):
        return
    state["root"].destroy()
    if state["return_to_manager"]:
        from pages.manager_auth import create_manager_auth_app

        app = create_manager_auth_app()
    else:
        from pages.welcome import create_welcome_app

        app = create_welcome_app()
    app.mainloop()


if __name__ == "__main__":
    from pages.welcome import create_welcome_app

    create_welcome_app().mainloop()
