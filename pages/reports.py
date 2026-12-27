import customtkinter as ctk
from tkinter import ttk, messagebox

from database import get_customers, get_stats

BLACK = "#161B1C"
PANEL = "#222A29"
GREEN = "#C9EF63"
GREY = "#A7B2A9"
WHITE = "#F7F8F2"


def open_reports_window(parent):
    window = ctk.CTkToplevel(parent)
    window.title("Customer Reports")
    window.geometry("950x650")
    window.configure(fg_color=WHITE)
    state = {"window": window}

    header = ctk.CTkFrame(window, fg_color=BLACK, height=65, corner_radius=0)
    header.pack(fill="x")
    ctk.CTkLabel(
        header, text="CUSTOMER MANAGEMENT - REPORTS",
        font=("Arial", 20, "bold"), text_color=GREEN
    ).pack(side="left", padx=20, pady=15)
    ctk.CTkLabel(
        window, text="Customer Statistics Overview",
        font=("Arial", 20, "bold"), text_color=BLACK
    ).pack(anchor="w", padx=20, pady=(20, 10))

    stats_frame = ctk.CTkFrame(window, fg_color=WHITE)
    stats_frame.pack(fill="x", padx=15)
    stats_frame.grid_columnconfigure((0, 1, 2), weight=1)
    state["total_label"] = create_card(stats_frame, 0, "Total Customers")
    state["active_label"] = create_card(stats_frame, 1, "Active Customers")
    state["inactive_label"] = create_card(stats_frame, 2, "Inactive Customers")

    details = ctk.CTkFrame(
        window, fg_color=WHITE, border_width=1, border_color=GREY,
        corner_radius=8
    )
    details.pack(fill="x", padx=20, pady=15)
    state["details_label"] = ctk.CTkLabel(
        details, text="Customer Breakdown", font=("Arial", 15, "bold"),
        text_color=BLACK, justify="left"
    )
    state["details_label"].pack(anchor="w", padx=15, pady=12)
    ctk.CTkLabel(
        window, text="All Customer Records", font=("Arial", 17, "bold"),
        text_color=BLACK
    ).pack(anchor="w", padx=20, pady=5)

    table_frame = ctk.CTkFrame(window, fg_color=WHITE)
    table_frame.pack(fill="both", expand=True, padx=20, pady=5)
    columns = ("ID", "Name", "Gender", "Phone", "Email", "Type", "Status")
    state["table"] = ttk.Treeview(table_frame, columns=columns, show="headings")
    for column in columns:
        state["table"].heading(column, text=column)
        state["table"].column(column, width=115, anchor="center")
    scrollbar = ttk.Scrollbar(
        table_frame, orient="vertical", command=state["table"].yview
    )
    state["table"].configure(yscrollcommand=scrollbar.set)
    state["table"].pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    ctk.CTkButton(
        window, text="Refresh Reports", fg_color=GREEN,
        hover_color="#B5DB4E", text_color=BLACK,
        command=lambda: load_reports(state)
    ).pack(pady=12)
    window.transient(parent)
    load_reports(state)
    return window


def create_card(parent, column, title):
    card = ctk.CTkFrame(parent, fg_color=PANEL, height=85, corner_radius=8)
    card.grid(row=0, column=column, sticky="ew", padx=5)
    card.grid_propagate(False)
    ctk.CTkLabel(
        card, text=title, text_color=WHITE, font=("Arial", 12, "bold")
    ).pack(pady=(12, 3))
    value = ctk.CTkLabel(
        card, text="0", text_color=GREEN, font=("Arial", 25, "bold")
    )
    value.pack()
    return value


def load_reports(state):
    try:
        stats = get_stats()
        customers = get_customers()
        state["total_label"].configure(
            text=str(stats.get("total_customers", 0))
        )
        state["active_label"].configure(
            text=str(stats.get("active_customers", 0))
        )
        state["inactive_label"].configure(
            text=str(stats.get("inactive_customers", 0))
        )

        counts = {"regular": 0, "premium": 0, "vip": 0, "male": 0, "female": 0}
        for customer in customers:
            customer_type = str(customer.get("customer_type", "")).lower()
            gender = str(customer.get("gender", "")).lower()
            if customer_type in counts:
                counts[customer_type] += 1
            if gender in counts:
                counts[gender] += 1
        state["details_label"].configure(
            text=(
                "Customer Types\n"
                f"Regular: {counts['regular']}     "
                f"Premium: {counts['premium']}     VIP: {counts['vip']}\n\n"
                "Gender Breakdown\n"
                f"Male: {counts['male']}     Female: {counts['female']}"
            )
        )

        table = state["table"]
        for item in table.get_children():
            table.delete(item)
        for customer in customers:
            name = (
                str(customer.get("first_name", "")) + " "
                + str(customer.get("last_name", ""))
            ).strip()
            table.insert("", "end", values=(
                customer.get("customer_id", ""), name,
                customer.get("gender", ""), customer.get("phone", ""),
                customer.get("email", ""), customer.get("customer_type", ""),
                customer.get("status", "")
            ))
    except Exception as error:
        messagebox.showerror(
            "Report Error", str(error), parent=state["window"]
        )
