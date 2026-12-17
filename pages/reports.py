
import customtkinter as ctk
from tkinter import ttk, messagebox

from database import get_customers, get_stats

BLACK = "#161B1C"
PANEL = "#222A29"
GREEN = "#C9EF63"
GREY = "#A7B2A9"
WHITE = "#F7F8F2"


class ReportsWindow(ctk.CTkToplevel):

    def __init__(self, parent):
        super().__init__(parent)

        self.title("Customer Reports")
        self.geometry("950x650")
        self.configure(fg_color=WHITE)

        self.create_interface()
        self.load_reports()

        self.transient(parent)

    def create_interface(self):

        header = ctk.CTkFrame(
            self,
            fg_color=BLACK,
            height=65,
            corner_radius=0
        )
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text="CUSTOMER MANAGEMENT - REPORTS",
            font=("Arial", 20, "bold"),
            text_color=GREEN
        ).pack(side="left", padx=20, pady=15)

        ctk.CTkLabel(
            self,
            text="Customer Statistics Overview",
            font=("Arial", 20, "bold"),
            text_color=BLACK
        ).pack(anchor="w", padx=20, pady=(20, 10))

        self.stats_frame = ctk.CTkFrame(
            self,
            fg_color=WHITE
        )
        self.stats_frame.pack(fill="x", padx=15)

        self.stats_frame.grid_columnconfigure(
            (0, 1, 2), weight=1
        )

        self.total_label = self.create_card(
            0, "Total Customers"
        )
        self.active_label = self.create_card(
            1, "Active Customers"
        )
        self.inactive_label = self.create_card(
            2, "Inactive Customers"
        )

        self.details = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            border_width=1,
            border_color=GREY,
            corner_radius=8
        )
        self.details.pack(
            fill="x",
            padx=20,
            pady=15
        )

        self.details_label = ctk.CTkLabel(
            self.details,
            text="Customer Breakdown",
            font=("Arial", 15, "bold"),
            text_color=BLACK,
            justify="left"
        )
        self.details_label.pack(
            anchor="w",
            padx=15,
            pady=12
        )

        ctk.CTkLabel(
            self,
            text="All Customer Records",
            font=("Arial", 17, "bold"),
            text_color=BLACK
        ).pack(anchor="w", padx=20, pady=5)

        table_frame = ctk.CTkFrame(
            self,
            fg_color=WHITE
        )
        table_frame.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=5
        )

        columns = (
            "ID", "Name", "Gender",
            "Phone", "Email", "Type", "Status"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for column in columns:
            self.table.heading(
                column,
                text=column
            )
            self.table.column(
                column,
                width=115,
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        self.table.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        ctk.CTkButton(
            self,
            text="Refresh Reports",
            fg_color=GREEN,
            hover_color="#B5DB4E",
            text_color=BLACK,
            command=self.load_reports
        ).pack(pady=12)

    def create_card(self, column, title):

        card = ctk.CTkFrame(
            self.stats_frame,
            fg_color=PANEL,
            height=85,
            corner_radius=8
        )

        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=5
        )

        card.grid_propagate(False)

        ctk.CTkLabel(
            card,
            text=title,
            text_color=WHITE,
            font=("Arial", 12, "bold")
        ).pack(pady=(12, 3))

        value = ctk.CTkLabel(
            card,
            text="0",
            text_color=GREEN,
            font=("Arial", 25, "bold")
        )

        value.pack()

        return value

    def load_reports(self):

        try:
            stats = get_stats()
            customers = get_customers()

            total = stats.get("total_customers", 0)
            active = stats.get("active_customers", 0)
            inactive = stats.get("inactive_customers", 0)

            self.total_label.configure(text=str(total))
            self.active_label.configure(text=str(active))
            self.inactive_label.configure(text=str(inactive))

            regular = 0
            premium = 0
            vip = 0
            male = 0
            female = 0

            for customer in customers:

                customer_type = str(
                    customer.get("customer_type", "")
                ).lower()

                gender = str(
                    customer.get("gender", "")
                ).lower()

                if customer_type == "regular":
                    regular += 1
                elif customer_type == "premium":
                    premium += 1
                elif customer_type == "vip":
                    vip += 1

                if gender == "male":
                    male += 1
                elif gender == "female":
                    female += 1

            self.details_label.configure(
                text=(
                    f"Customer Types\n"
                    f"Regular: {regular}     "
                    f"Premium: {premium}     VIP: {vip}\n\n"
                    f"Gender Breakdown\n"
                    f"Male: {male}     Female: {female}"
                )
            )

            for item in self.table.get_children():
                self.table.delete(item)

            for customer in customers:

                name = (
                    str(customer.get("first_name", "")) +
                    " " +
                    str(customer.get("last_name", ""))
                ).strip()

                self.table.insert(
                    "",
                    "end",
                    values=(
                        customer.get("customer_id", ""),
                        name,
                        customer.get("gender", ""),
                        customer.get("phone", ""),
                        customer.get("email", ""),
                        customer.get("customer_type", ""),
                        customer.get("status", "")
                    )
                )

        except Exception as error:
            messagebox.showerror(
                "Report Error",
                str(error),
                parent=self
            )
