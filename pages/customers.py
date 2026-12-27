import customtkinter as ctk
from tkinter import ttk

from database import get_customers


def create_customers_page(parent):
    page = ctk.CTkFrame(parent, fg_color="#F7F8F2")
    page.pack(fill="both", expand=True)
    ctk.CTkLabel(
        page, text="Customer Management", font=("Arial", 24, "bold"),
        text_color="#161B1C"
    ).pack(anchor="w", padx=20, pady=20)
    ctk.CTkLabel(
        page, text="View and manage your customer records.",
        font=("Arial", 13), text_color="#A7B2A9"
    ).pack(anchor="w", padx=20)

    frame = ctk.CTkFrame(page, fg_color="white")
    frame.pack(fill="both", expand=True, padx=20, pady=20)
    columns = ("ID", "First Name", "Last Name", "Phone", "Email", "Status", "Type")
    table = ttk.Treeview(frame, columns=columns, show="headings")
    for column in columns:
        table.heading(column, text=column)
        table.column(column, width=120, anchor="center")
    table.pack(fill="both", expand=True, padx=10, pady=10)

    for customer in get_customers():
        table.insert("", "end", values=(
            customer.get("customer_id", ""), customer.get("first_name", ""),
            customer.get("last_name", ""), customer.get("phone", ""),
            customer.get("email", ""), customer.get("status", ""),
            customer.get("customer_type", "")
        ))
    return page
