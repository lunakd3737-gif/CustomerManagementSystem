import customtkinter as ctk
from tkinter import ttk, messagebox

from database import (
    get_customers,
    add_customer,
    update_customer,
    delete_customer
)


class CustomersPage(ctk.CTkFrame):

    def __init__(self, parent):
        super().__init__(parent, fg_color="#F7F8F2")

        self.pack(fill="both", expand=True)

        ctk.CTkLabel(
            self,
            text="Customer Management",
            font=("Arial", 24, "bold"),
            text_color="#161B1C"
        ).pack(anchor="w", padx=20, pady=20)

        ctk.CTkLabel(
            self,
            text="View and manage your customer records.",
            font=("Arial", 13),
            text_color="#A7B2A9"
        ).pack(anchor="w", padx=20)

        self.create_table()

    def create_table(self):

        frame = ctk.CTkFrame(self, fg_color="white")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        columns = (
            "ID", "First Name", "Last Name",
            "Phone", "Email", "Status", "Type"
        )

        self.table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(column, width=120, anchor="center")

        self.table.pack(fill="both", expand=True, padx=10, pady=10)

        self.load_customers()

    def load_customers(self):

        for item in self.table.get_children():
            self.table.delete(item)

        for customer in get_customers():

            self.table.insert(
                "",
                "end",
                values=(
                    customer.get("customer_id", ""),
                    customer.get("first_name", ""),
                    customer.get("last_name", ""),
                    customer.get("phone", ""),
                    customer.get("email", ""),
                    customer.get("status", ""),
                    customer.get("customer_type", "")
                )
            )