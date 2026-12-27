import sqlite3
from datetime import datetime
from tkinter import messagebox, ttk

import customtkinter as ctk

from database import (
    get_stats, get_customers, add_customer, update_customer,
    delete_customer,
    get_pending_customer_update_requests, review_customer_update_request,
    get_unlinked_customer_accounts, link_customer_account, register_manager
)

BLACK = "#161B1C"
PANEL = "#222A29"
GREEN = "#C9EF63"
GREY = "#A7B2A9"
WHITE = "#F7F8F2"
BORDER = "#D5DAD3"


def create_dashboard_app(manager):
    if not manager or manager.get("role") != "Manager":
        raise PermissionError("An authenticated manager account is required.")

    root = ctk.CTk()
    root.title("Customer Management System")
    root.geometry("1250x760")
    root.minsize(1050, 680)
    root.configure(fg_color=WHITE)
    state = {"root": root, "manager": manager}
    create_layout(state)
    load_customers(state)
    return root


def create_layout(state):
    root = state["root"]
    root.grid_columnconfigure(1, weight=1)
    root.grid_rowconfigure(0, weight=1)
    create_sidebar(state)
    main = ctk.CTkFrame(root, fg_color=WHITE, corner_radius=0)
    main.grid(row=0, column=1, sticky="nsew")
    main.grid_columnconfigure(0, weight=1)
    main.grid_rowconfigure(1, weight=1)
    state["main"] = main
    create_header(state)
    body = ctk.CTkFrame(main, fg_color=WHITE, corner_radius=0)
    body.grid(row=1, column=0, sticky="nsew", padx=18, pady=5)
    body.grid_columnconfigure(0, weight=1)
    body.grid_rowconfigure(3, weight=1)
    state["body"] = body
    create_content(state)
    create_footer(state)


def create_sidebar(state):
    sidebar = ctk.CTkFrame(
        state["root"], width=190, fg_color=BLACK, corner_radius=0
    )
    sidebar.grid(row=0, column=0, sticky="ns")
    sidebar.grid_propagate(False)
    ctk.CTkLabel(
        sidebar, text="●", font=("Arial", 42, "bold"), text_color=GREEN
    ).pack(pady=(18, 0))
    ctk.CTkLabel(
        sidebar, text="CMS", font=("Arial", 24, "bold"), text_color=WHITE
    ).pack()
    ctk.CTkLabel(sidebar, text="GoalZone", font=("Arial", 11), text_color=GREY).pack()
    ctk.CTkLabel(
        sidebar, text="CUSTOMER MANAGEMENT", font=("Arial", 9, "bold"),
        text_color=GREEN
    ).pack(pady=(5, 25))

    navigation = [
        ("⌂   Dashboard", lambda: show_dashboard(state)),
        ("▦   Reports", lambda: open_reports(state)),
        ("ⓘ   About", lambda: show_about(state)),
        ("◷   Pending Requests", lambda: open_pending_requests(state)),
        ("↔   Link Accounts", lambda: open_account_linker(state)),
    ]
    for text, command in navigation:
        ctk.CTkButton(
            sidebar, text=text, height=40, anchor="w", corner_radius=7,
            font=("Arial", 12, "bold"), fg_color="transparent",
            hover_color="#303B37", text_color=WHITE, command=command
        ).pack(fill="x", padx=10, pady=3)

    ctk.CTkLabel(
        sidebar, text="Better Customer\nService, Bigger\nSuccess!",
        font=("Arial", 12, "bold"), text_color=GREY, justify="center"
    ).pack(side="bottom", pady=(0, 12))
    ctk.CTkButton(
        sidebar, text="Customer Login", height=38, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK, font=("Arial", 12, "bold"),
        command=lambda: open_customer_login(state)
    ).pack(side="bottom", fill="x", padx=12, pady=12)
    ctk.CTkButton(
        sidebar, text="Add Manager Account", height=36, fg_color="transparent",
        hover_color="#303B37", text_color=WHITE, font=("Arial", 11, "bold"),
        command=lambda: open_manager_account_form(state)
    ).pack(side="bottom", fill="x", padx=12, pady=(0, 6))
    ctk.CTkButton(
        sidebar, text="LOG OUT", height=36, fg_color="transparent",
        hover_color="#303B37", text_color=WHITE, font=("Arial", 11, "bold"),
        command=lambda: logout_manager(state)
    ).pack(side="bottom", fill="x", padx=12, pady=(0, 8))


def create_header(state):
    header = ctk.CTkFrame(
        state["main"], height=62, fg_color=BLACK, corner_radius=0
    )
    header.grid(row=0, column=0, sticky="ew")
    header.grid_columnconfigure(0, weight=1)
    ctk.CTkLabel(
        header, text="CUSTOMER MANAGEMENT SYSTEM",
        font=("Arial", 19, "bold"), text_color=GREEN
    ).grid(row=0, column=0, sticky="w", padx=18)
    state["date_label"] = ctk.CTkLabel(
        header, text="", font=("Arial", 11, "bold"), text_color=WHITE
    )
    state["date_label"].grid(row=0, column=1, padx=15)
    ctk.CTkButton(
        header, text="REFRESH", width=90, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        command=lambda: refresh_dashboard(state)
    ).grid(row=0, column=2, padx=(0, 15))
    update_clock(state)


def update_clock(state):
    state["date_label"].configure(
        text=datetime.now().strftime("%b %d, %Y | %I:%M:%S %p")
    )
    state["clock_job"] = state["root"].after(
        1000, lambda: update_clock(state)
    )


def refresh_dashboard(state):
    root = state["root"]
    clock_job = state.get("clock_job")
    if clock_job:
        root.after_cancel(clock_job)
    for widget in root.winfo_children():
        widget.destroy()

    state.clear()
    state["root"] = root
    try:
        create_layout(state)
        load_customers(state)
    except sqlite3.Error as error:
        messagebox.showerror("Refresh Error", str(error), parent=root)


def create_content(state):
    body = state["body"]
    ctk.CTkLabel(
        body, text="Dashboard Overview", font=("Arial", 18, "bold"),
        text_color=BLACK
    ).grid(row=0, column=0, sticky="w", pady=(3, 7))
    stats = ctk.CTkFrame(body, fg_color=WHITE)
    stats.grid(row=1, column=0, sticky="ew")
    for col in range(3):
        stats.grid_columnconfigure(col, weight=1)
    state["total_label"] = create_stat_card(stats, 0, "Total Customers")
    state["active_label"] = create_stat_card(stats, 1, "Active Customers")
    state["inactive_label"] = create_stat_card(stats, 2, "Inactive Customers")
    ctk.CTkLabel(
        body, text="⌕ Customer Records", font=("Arial", 17, "bold"),
        text_color=BLACK
    ).grid(row=2, column=0, sticky="w", pady=(12, 4))
    create_table(state)


def create_stat_card(parent, column, title):
    card = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=9, height=70)
    card.grid(row=0, column=column, sticky="ew", padx=4)
    card.grid_propagate(False)
    ctk.CTkLabel(
        card, text="●", text_color=GREEN, font=("Arial", 22, "bold")
    ).pack(side="left", padx=15)
    info = ctk.CTkFrame(card, fg_color="transparent")
    info.pack(side="left", fill="y", pady=7)
    ctk.CTkLabel(
        info, text=title, font=("Arial", 11, "bold"), text_color=WHITE
    ).pack(anchor="w")
    value = ctk.CTkLabel(
        info, text="0", font=("Arial", 21, "bold"), text_color=GREEN
    )
    value.pack(anchor="w")
    return value


def open_customer_form(state, customer=None):
    window = ctk.CTkToplevel(state["root"])
    window.title("Add Customer Record" if customer is None else "Edit Customer Record")
    window.geometry("760x500")
    window.minsize(700, 460)
    window.configure(fg_color=WHITE)
    window.transient(state["root"])
    window.grab_set()
    form_state = {
        "dashboard": state,
        "window": window,
        "customer": customer,
    }

    ctk.CTkLabel(
        window,
        text="ADD CUSTOMER RECORD" if customer is None else "EDIT CUSTOMER RECORD",
        font=("Arial", 20, "bold"), text_color=BLACK
    ).pack(anchor="w", padx=25, pady=(20, 4))
    if customer:
        ctk.CTkLabel(
            window,
            text=f"Customer ID: {customer.get('customer_id', '')}  |  "
                 "Gender cannot be changed after record creation.",
            font=("Arial", 11), text_color=GREY
        ).pack(anchor="w", padx=25, pady=(0, 8))
    else:
        ctk.CTkLabel(
            window,
            text="Gender is set once when the record is created.",
            font=("Arial", 11), text_color=GREY
        ).pack(anchor="w", padx=25, pady=(0, 8))

    create_form(form_state, window)
    buttons = ctk.CTkFrame(window, fg_color="transparent")
    buttons.pack(fill="x", padx=25, pady=(0, 20))
    if customer is None:
        ctk.CTkButton(
            buttons, text="SAVE CUSTOMER", fg_color=GREEN,
            hover_color="#B5DB4E", text_color=BLACK,
            command=lambda: save_customer(form_state)
        ).pack(side="left", padx=(0, 8))
    else:
        ctk.CTkButton(
            buttons, text="UPDATE CUSTOMER", fg_color=GREEN,
            hover_color="#B5DB4E", text_color=BLACK,
            command=lambda: edit_customer(form_state)
        ).pack(side="left", padx=(0, 8))
    ctk.CTkButton(
        buttons, text="CANCEL", fg_color=BLACK, text_color=WHITE,
        command=window.destroy
    ).pack(side="left")


def create_form(state, parent):
    form = ctk.CTkFrame(parent, fg_color=WHITE)
    form.pack(fill="both", expand=True, padx=25, pady=5)
    for column in range(4):
        form.grid_columnconfigure(column, weight=1)

    fields = [
        ("First Name", "first_name", 0, 0),
        ("Last Name", "last_name", 0, 2),
        ("Phone Number", "phone", 1, 0),
        ("Email Address", "email", 1, 2),
        ("Address", "address", 2, 0),
    ]
    state["entries"] = {}
    customer = state["customer"]
    for label, key, row, column in fields:
        ctk.CTkLabel(
            form, text=label + ":", font=("Arial", 11, "bold"),
            text_color=BLACK
        ).grid(row=row, column=column, padx=(5, 8), pady=9, sticky="w")
        entry = ctk.CTkEntry(form, height=34, placeholder_text=label)
        entry.grid(
            row=row, column=column + 1, padx=(0, 14), pady=9, sticky="ew"
        )
        if customer:
            entry.insert(0, str(customer.get(key) or ""))
        state["entries"][key] = entry

    gender_values = ["Male", "Female"]
    if customer and customer.get("gender") not in ("Male", "Female"):
        gender_values.append("Unspecified")
    state["gender"] = make_combo(form, "Gender:", 3, 0, gender_values)
    state["customer_type"] = make_combo(
        form, "Customer Type:", 3, 2, ["Regular", "Premium", "VIP"]
    )
    state["status"] = make_combo(
        form, "Status:", 4, 0, ["Active", "Inactive"]
    )

    if customer:
        state["gender"].set(customer.get("gender") or "Unspecified")
        state["gender"].configure(state="disabled")
        state["customer_type"].set(customer.get("customer_type", "Regular"))
        state["status"].set(customer.get("status", "Active"))
    else:
        state["gender"].set("")


def make_combo(parent, label, row, col, values):
    ctk.CTkLabel(
        parent, text=label, font=("Arial", 10, "bold"), text_color=BLACK
    ).grid(row=row, column=col, padx=(10, 5), pady=4, sticky="w")
    combo = ctk.CTkComboBox(parent, values=values, height=29)
    combo.grid(row=row, column=col + 1, padx=(3, 10), pady=4, sticky="ew")
    combo.set(values[0])
    return combo


def create_table(state):
    records = ctk.CTkFrame(state["body"], fg_color=WHITE)
    records.grid(row=3, column=0, sticky="nsew")
    records.grid_columnconfigure(0, weight=1)
    records.grid_rowconfigure(1, weight=1)
    search_frame = ctk.CTkFrame(records, fg_color=WHITE)
    search_frame.grid(row=0, column=0, sticky="ew", pady=3)
    state["search_entry"] = ctk.CTkEntry(
        search_frame, width=260, height=32,
        placeholder_text="Search by name, phone or email..."
    )
    state["search_entry"].pack(side="left", padx=4)
    ctk.CTkButton(
        search_frame, text="Search", width=85, fg_color=GREEN,
        text_color=BLACK, command=lambda: search_records(state)
    ).pack(side="left", padx=3)
    ctk.CTkButton(
        search_frame, text="Show All", width=85, fg_color=BLACK,
        text_color=WHITE, command=lambda: load_customers(state)
    ).pack(side="left", padx=3)
    ctk.CTkButton(
        search_frame, text="Add Customer", width=115, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        command=lambda: open_customer_form(state)
    ).pack(side="left", padx=(12, 3))
    ctk.CTkButton(
        search_frame, text="Edit Selected", width=110, fg_color=BLACK,
        text_color=WHITE, command=lambda: edit_selected_customer(state)
    ).pack(side="left", padx=3)
    ctk.CTkButton(
        search_frame, text="Delete Selected", width=120, fg_color=BLACK,
        text_color=WHITE, command=lambda: delete_selected_customer(state)
    ).pack(side="left", padx=3)

    table_frame = ctk.CTkFrame(records, fg_color=WHITE)
    table_frame.grid(row=1, column=0, sticky="nsew")
    columns = ("ID", "Name", "Phone", "Email", "Status")
    state["table"] = ttk.Treeview(
        table_frame, columns=columns, show="headings", height=5
    )
    widths = {"ID": 75, "Name": 170, "Phone": 140, "Email": 220, "Status": 100}
    for column in columns:
        state["table"].heading(column, text=column)
        state["table"].column(column, width=widths[column], anchor="center")
    scrollbar = ttk.Scrollbar(
        table_frame, orient="vertical", command=state["table"].yview
    )
    state["table"].configure(yscrollcommand=scrollbar.set)
    state["table"].pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")


def create_footer(state):
    footer = ctk.CTkFrame(
        state["main"], height=27, fg_color=BLACK, corner_radius=0
    )
    footer.grid(row=2, column=0, sticky="ew")
    state["footer_status"] = ctk.CTkLabel(
        footer, text="● Ready", text_color=GREEN
    )
    state["footer_status"].pack(side="left", padx=12)
    state["footer_total"] = ctk.CTkLabel(
        footer, text="Total Customers: 0", text_color=WHITE
    )
    state["footer_total"].pack(side="right", padx=12)


def get_form_data(state):
    return {
        "first_name": state["entries"]["first_name"].get().strip(),
        "last_name": state["entries"]["last_name"].get().strip(),
        "gender": state["gender"].get(),
        "phone": state["entries"]["phone"].get().strip(),
        "email": state["entries"]["email"].get().strip(),
        "address": state["entries"]["address"].get().strip(),
        "status": state["status"].get(),
        "customer_type": state["customer_type"].get(),
    }


def load_statistics(state):
    stats = get_stats()
    total = stats.get("total_customers", 0)
    state["total_label"].configure(text=str(total))
    state["active_label"].configure(text=str(stats.get("active_customers", 0)))
    state["inactive_label"].configure(text=str(stats.get("inactive_customers", 0)))
    state["footer_total"].configure(text=f"Total Customers: {total}")


def load_customers(state):
    table = state["table"]
    for item in table.get_children():
        table.delete(item)
    for customer in get_customers():
        name = (
            str(customer.get("first_name", "")) + " "
            + str(customer.get("last_name", ""))
        ).strip()
        table.insert("", "end", values=(
            customer.get("customer_id", ""), name, customer.get("phone", ""),
            customer.get("email", ""), customer.get("status", "")
        ))
    load_statistics(state)


def save_customer(state):
    data = get_form_data(state)
    if not data["first_name"] or not data["last_name"] or not data["phone"]:
        messagebox.showwarning(
            "Missing Information",
            "First Name, Last Name and Phone are required.",
            parent=state["window"]
        )
        return
    if data["gender"] not in ("Male", "Female"):
        messagebox.showwarning(
            "Missing Information",
            "Select Male or Female for the new record.",
            parent=state["window"]
        )
        return
    try:
        success, message = add_customer(**data)
        if success:
            messagebox.showinfo("Success", message, parent=state["window"])
            state["window"].destroy()
            load_customers(state["dashboard"])
        else:
            messagebox.showerror("Error", message, parent=state["window"])
    except Exception as error:
        messagebox.showerror("Save Error", str(error), parent=state["window"])


def edit_customer(state):
    customer_id = state["customer"].get("customer_id")
    try:
        success, message = update_customer(customer_id, **get_form_data(state))
        if success:
            messagebox.showinfo("Success", message, parent=state["window"])
            state["window"].destroy()
            load_customers(state["dashboard"])
        else:
            messagebox.showerror(
                "Update Error", message, parent=state["window"]
            )
    except Exception as error:
        messagebox.showerror(
            "Update Error", str(error), parent=state["window"]
        )


def edit_selected_customer(state):
    selected = state["table"].selection()
    if not selected:
        messagebox.showwarning(
            "Select Customer", "Select a customer record to edit.",
            parent=state["root"]
        )
        return
    customer_id = str(state["table"].item(selected[0], "values")[0])
    customer = next(
        (row for row in get_customers()
         if str(row.get("customer_id")) == customer_id),
        None
    )
    if not customer:
        messagebox.showerror(
            "Customer Not Found", "The selected customer record no longer exists.",
            parent=state["root"]
        )
        return
    open_customer_form(state, customer)


def delete_selected_customer(state):
    selected = state["table"].selection()
    if not selected:
        messagebox.showwarning(
            "Select Customer", "Select a customer record to delete.",
            parent=state["root"]
        )
        return
    customer_id = str(state["table"].item(selected[0], "values")[0])
    if not messagebox.askyesno(
        "Confirm Delete", "Delete this customer?", parent=state["root"]
    ):
        return
    try:
        success, message = delete_customer(customer_id)
        if success:
            messagebox.showinfo("Success", message, parent=state["root"])
            load_customers(state)
        else:
            messagebox.showerror(
                "Delete Error", message, parent=state["root"]
            )
    except Exception as error:
        messagebox.showerror(
            "Delete Error", str(error), parent=state["root"]
        )


def search_records(state):
    query = state["search_entry"].get().strip().lower()
    table = state["table"]
    for item in table.get_children():
        table.delete(item)
    matches = 0
    for customer in get_customers():
        searchable = " ".join(
            str(customer.get(key, ""))
            for key in ("customer_id", "first_name", "last_name", "phone", "email")
        ).lower()
        if query not in searchable:
            continue
        name = (
            str(customer.get("first_name", "")) + " "
            + str(customer.get("last_name", ""))
        ).strip()
        table.insert("", "end", values=(
            customer.get("customer_id", ""), name, customer.get("phone", ""),
            customer.get("email", ""), customer.get("status", "")
        ))
        matches += 1
    if matches == 0:
        messagebox.showinfo("Search", "No matching customer records found.")


def show_dashboard(state):
    load_customers(state)


def open_reports(state):
    try:
        from pages.reports import open_reports_window
        open_reports_window(state["root"])
    except Exception as error:
        messagebox.showerror("Reports Error", str(error))


def open_pending_requests(state):
    window = ctk.CTkToplevel(state["root"])
    window.title("Customer Update Requests")
    window.geometry("1050x570")
    window.minsize(850, 450)
    window.configure(fg_color=WHITE)
    window.transient(state["root"])
    request_state = {"window": window, "requests": []}
    ctk.CTkLabel(
        window, text="PENDING CUSTOMER UPDATE REQUESTS",
        font=("Arial", 20, "bold"), text_color=BLACK
    ).pack(anchor="w", padx=20, pady=(18, 8))

    table_frame = ctk.CTkFrame(window, fg_color=WHITE)
    table_frame.pack(fill="both", expand=True, padx=20, pady=5)
    columns = ("Request", "Customer ID", "Customer", "Account", "Changes", "Submitted")
    request_state["table"] = ttk.Treeview(
        table_frame, columns=columns, show="headings", height=12
    )
    widths = {
        "Request": 70, "Customer ID": 90, "Customer": 140,
        "Account": 130, "Changes": 380, "Submitted": 150
    }
    for column in columns:
        request_state["table"].heading(column, text=column)
        request_state["table"].column(
            column, width=widths[column], anchor="w"
        )
    scrollbar = ttk.Scrollbar(
        table_frame, orient="vertical", command=request_state["table"].yview
    )
    request_state["table"].configure(yscrollcommand=scrollbar.set)
    request_state["table"].pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    notes_row = ctk.CTkFrame(window, fg_color=WHITE)
    notes_row.pack(fill="x", padx=20, pady=5)
    ctk.CTkLabel(
        notes_row, text="Manager note:", text_color=BLACK
    ).pack(side="left", padx=(0, 8))
    request_state["notes"] = ctk.CTkEntry(
        notes_row, placeholder_text="Optional note for this decision"
    )
    request_state["notes"].pack(side="left", fill="x", expand=True)
    buttons = ctk.CTkFrame(window, fg_color=WHITE)
    buttons.pack(fill="x", padx=20, pady=(5, 15))
    ctk.CTkButton(
        buttons, text="APPROVE SELECTED", fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        command=lambda: review_selected_request(state, request_state, True)
    ).pack(side="left", padx=(0, 8))
    ctk.CTkButton(
        buttons, text="REJECT SELECTED", fg_color=BLACK,
        hover_color="#303B37", text_color=WHITE,
        command=lambda: review_selected_request(state, request_state, False)
    ).pack(side="left", padx=8)
    ctk.CTkButton(
        buttons, text="REFRESH", fg_color=BLACK, text_color=WHITE,
        command=lambda: refresh_pending_requests(request_state)
    ).pack(side="right")
    refresh_pending_requests(request_state)


def refresh_pending_requests(request_state):
    table = request_state["table"]
    for item in table.get_children():
        table.delete(item)
    try:
        requests = get_pending_customer_update_requests()
        request_state["requests"] = requests
        for request in requests:
            name = (
                str(request.get("first_name", "")) + " "
                + str(request.get("last_name", ""))
            ).strip()
            changes = ", ".join(
                f"{key.replace('_', ' ').title()}: {value}"
                for key, value in request["requested_changes"].items()
            )
            table.insert("", "end", iid=str(request["id"]), values=(
                request["id"], request.get("customer_id", ""), name,
                request.get("username", ""), changes,
                request.get("created_at", "")
            ))
    except Exception as error:
        messagebox.showerror(
            "Requests Error", str(error), parent=request_state["window"]
        )


def review_selected_request(state, request_state, approve):
    selected = request_state["table"].selection()
    if not selected:
        messagebox.showwarning(
            "Select Request", "Select a pending request first.",
            parent=request_state["window"]
        )
        return
    action = "approve" if approve else "reject"
    if not messagebox.askyesno(
        "Confirm Decision",
        f"Are you sure you want to {action} this customer update request?",
        parent=request_state["window"]
    ):
        return
    request_id = int(selected[0])
    try:
        success, message = review_customer_update_request(
            request_id,
            approve=approve,
            manager_notes=request_state["notes"].get()
        )
        if success:
            messagebox.showinfo(
                "Update Request", message, parent=request_state["window"]
            )
            request_state["notes"].delete(0, "end")
            refresh_pending_requests(request_state)
            if approve:
                load_customers(state)
        else:
            messagebox.showerror(
                "Update Request", message, parent=request_state["window"]
            )
    except Exception as error:
        messagebox.showerror(
            "Update Request Error", str(error),
            parent=request_state["window"]
        )


def open_account_linker(state):
    window = ctk.CTkToplevel(state["root"])
    window.title("Link Customer Account")
    window.geometry("600x350")
    window.configure(fg_color=WHITE)
    window.resizable(False, False)
    window.transient(state["root"])
    ctk.CTkLabel(
        window, text="LINK AN EXISTING CUSTOMER ACCOUNT",
        font=("Arial", 18, "bold"), text_color=BLACK
    ).pack(pady=(25, 8))
    ctk.CTkLabel(
        window,
        text="Use this for customer records or accounts created before the portal.",
        text_color=GREY
    ).pack(pady=(0, 15))
    try:
        customers, users = get_unlinked_customer_accounts()
    except Exception as error:
        messagebox.showerror("Link Accounts Error", str(error), parent=window)
        window.destroy()
        return
    if not customers or not users:
        messagebox.showinfo(
            "Link Accounts",
            "There are no unlinked customer records and accounts to pair.",
            parent=window
        )
        window.destroy()
        return

    customer_options = [
        f"{customer['id']} | {customer.get('customer_id') or 'No ID'} | "
        f"{customer.get('first_name', '')} {customer.get('last_name', '')}".strip()
        for customer in customers
    ]
    user_options = [
        f"{user['id']} | {user.get('username', '')} | "
        f"{user.get('full_name', '')}".strip()
        for user in users
    ]
    ctk.CTkLabel(
        window, text="Customer record", text_color=BLACK
    ).pack(anchor="w", padx=35)
    customer_choice = ctk.CTkComboBox(
        window, values=customer_options, width=520
    )
    customer_choice.pack(padx=35, pady=(3, 12))
    customer_choice.set(customer_options[0])
    ctk.CTkLabel(
        window, text="Customer login account", text_color=BLACK
    ).pack(anchor="w", padx=35)
    user_choice = ctk.CTkComboBox(window, values=user_options, width=520)
    user_choice.pack(padx=35, pady=(3, 15))
    user_choice.set(user_options[0])

    def link_selected_account():
        try:
            customer_row_id = int(customer_choice.get().split(" | ", 1)[0])
            customer_user_id = int(user_choice.get().split(" | ", 1)[0])
            success, message = link_customer_account(
                customer_row_id, customer_user_id
            )
            if success:
                messagebox.showinfo("Link Account", message, parent=window)
                window.destroy()
            else:
                messagebox.showerror("Link Account", message, parent=window)
        except (ValueError, IndexError) as error:
            messagebox.showerror(
                "Link Account Error",
                f"Select a valid customer and account: {error}",
                parent=window
            )
        except Exception as error:
            messagebox.showerror(
                "Link Account Error", str(error), parent=window
            )

    ctk.CTkButton(
        window, text="LINK ACCOUNT", height=40, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        command=link_selected_account
    ).pack(fill="x", padx=35, pady=(0, 20))


def show_about(state):
    window = ctk.CTkToplevel(state["root"])
    window.title("About CMS")
    window.geometry("600x520")
    window.configure(fg_color=WHITE)
    window.resizable(False, False)
    window.transient(state["root"])
    window.grab_set()
    ctk.CTkLabel(
        window, text="●", font=("Arial", 65, "bold"), text_color=GREEN
    ).pack(pady=(25, 0))
    ctk.CTkLabel(
        window, text="CUSTOMER MANAGEMENT SYSTEM",
        font=("Arial", 23, "bold"), text_color=BLACK
    ).pack(pady=8)
    ctk.CTkLabel(
        window, text="CMS | GoalZone Technologies", font=("Arial", 13),
        text_color=GREY
    ).pack()
    card = ctk.CTkFrame(window, fg_color=PANEL, corner_radius=12)
    card.pack(fill="x", padx=35, pady=25)
    ctk.CTkLabel(
        card, text="ABOUT THE APPLICATION", font=("Arial", 16, "bold"),
        text_color=GREEN
    ).pack(pady=(18, 10))
    ctk.CTkLabel(
        card,
        text=(
            "This Customer Management System helps businesses "
            "manage customer information efficiently.\n\n"
            "Users can register, view, search, update and "
            "delete customer records."
        ),
        font=("Arial", 13), text_color=WHITE, wraplength=470, justify="center"
    ).pack(padx=20, pady=(0, 20))
    ctk.CTkLabel(
        window, text="TECHNOLOGY USED", font=("Arial", 14, "bold"),
        text_color=BLACK
    ).pack(pady=(0, 8))
    ctk.CTkLabel(
        window, text="Python  |  CustomTkinter  |  SQLite",
        font=("Arial", 13), text_color=GREY
    ).pack()
    ctk.CTkLabel(
        window, text="Version 1.0", font=("Arial", 12, "bold"), text_color=BLACK
    ).pack(pady=12)
    ctk.CTkButton(
        window, text="CLOSE", height=40, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK, command=window.destroy
    ).pack(fill="x", padx=35, pady=12)


def open_customer_login(state):
    state["root"].destroy()
    from pages.welcome import create_welcome_app

    app = create_welcome_app(return_to_manager=True)
    app.mainloop()


def open_manager_account_form(state):
    window = ctk.CTkToplevel(state["root"])
    window.title("Add Manager Account")
    window.geometry("480x430")
    window.configure(fg_color=WHITE)
    window.resizable(False, False)
    window.transient(state["root"])
    window.grab_set()
    ctk.CTkLabel(
        window, text="CREATE MANAGER ACCOUNT",
        font=("Arial", 20, "bold"), text_color=BLACK
    ).pack(pady=(25, 5))
    ctk.CTkLabel(
        window, text="Only a signed-in manager can create another manager.",
        text_color=GREY
    ).pack(pady=(0, 12))

    fields = {}
    for key, placeholder, hidden in (
        ("full_name", "Full Name", False),
        ("username", "Username", False),
        ("password", "Password", True),
        ("confirm_password", "Confirm Password", True),
    ):
        entry = ctk.CTkEntry(
            window, placeholder_text=placeholder, width=380, height=38,
            show="*" if hidden else ""
        )
        entry.pack(pady=7)
        fields[key] = entry

    def save_manager_account():
        full_name = fields["full_name"].get().strip()
        username = fields["username"].get().strip()
        password = fields["password"].get()
        confirmation = fields["confirm_password"].get()
        if not full_name or not username or not password or not confirmation:
            messagebox.showwarning(
                "Missing Information", "Please complete all fields.",
                parent=window
            )
            return
        if password != confirmation:
            messagebox.showerror(
                "Password Error", "Passwords do not match.", parent=window
            )
            return
        try:
            success, message = register_manager(
                full_name, username, password,
                authorized_manager_id=state["manager"]["id"]
            )
        except sqlite3.Error as error:
            messagebox.showerror(
                "Manager Registration Error", str(error), parent=window
            )
            return
        if success:
            messagebox.showinfo("Manager Account", message, parent=window)
            window.destroy()
        else:
            messagebox.showerror(
                "Manager Account", message, parent=window
            )

    ctk.CTkButton(
        window, text="CREATE ACCOUNT", height=40, fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        command=save_manager_account
    ).pack(fill="x", padx=50, pady=(18, 20))


def logout_manager(state):
    if not messagebox.askyesno(
        "Logout", "Are you sure you want to logout?", parent=state["root"]
    ):
        return
    state["root"].destroy()
    from pages.manager_auth import create_manager_auth_app

    app = create_manager_auth_app()
    app.mainloop()


if __name__ == "__main__":
    from database import init_db
    from pages.manager_auth import create_manager_auth_app

    init_db()
    create_manager_auth_app().mainloop()
