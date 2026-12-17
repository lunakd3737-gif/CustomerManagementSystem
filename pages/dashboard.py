import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime

from database import (
    get_stats,
    get_customers,
    add_customer,
    update_customer,
    delete_customer,
    get_user_profile,
    update_user_profile
)

# COLORS
BLACK = "#161B1C"
PANEL = "#222A29"
GREEN = "#C9EF63"
GREY = "#A7B2A9"
WHITE = "#F7F8F2"
BORDER = "#D5DAD3"


class DashboardApp(ctk.CTk):

    def __init__(self, user=None):
        super().__init__()

        self.user = user or {}
        self.entries = {}

        self.title("Customer Management System")
        self.geometry("1250x760")
        self.minsize(1050, 680)
        self.configure(fg_color=WHITE)

        self.create_layout()
        self.load_customers()

    # MAIN LAYOUT
    def create_layout(self):

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()

        self.main = ctk.CTkFrame(
            self, fg_color=WHITE, corner_radius=0
        )
        self.main.grid(row=0, column=1, sticky="nsew")

        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(1, weight=1)

        self.create_header()

        self.body = ctk.CTkFrame(
            self.main, fg_color=WHITE, corner_radius=0
        )
        self.body.grid(
            row=1, column=0, sticky="nsew",
            padx=18, pady=5
        )

        self.body.grid_columnconfigure(0, weight=1)
        self.body.grid_rowconfigure(5, weight=1)

        self.create_content()
        self.create_footer()

    # SIDEBAR
    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self, width=190, fg_color=BLACK,
            corner_radius=0
        )
        self.sidebar.grid(row=0, column=0, sticky="ns")
        self.sidebar.grid_propagate(False)

        ctk.CTkLabel(
            self.sidebar, text="●",
            font=("Arial", 42, "bold"),
            text_color=GREEN
        ).pack(pady=(18, 0))

        ctk.CTkLabel(
            self.sidebar, text="CMS",
            font=("Arial", 24, "bold"),
            text_color=WHITE
        ).pack()

        ctk.CTkLabel(
            self.sidebar, text="GoalZone",
            font=("Arial", 11),
            text_color=GREY
        ).pack()

        ctk.CTkLabel(
            self.sidebar,
            text="CUSTOMER MANAGEMENT",
            font=("Arial", 9, "bold"),
            text_color=GREEN
        ).pack(pady=(5, 25))

        navigation = [
            ("⌂   Dashboard", self.show_dashboard),
            ("♟   Customers", self.show_dashboard),
            ("▦   Reports", self.open_reports),
            ("⚙   Settings", self.show_settings),
            ("ⓘ   About", self.show_about)
        ]

        for text, command in navigation:
            ctk.CTkButton(
                self.sidebar,
                text=text,
                height=40,
                anchor="w",
                corner_radius=7,
                font=("Arial", 12, "bold"),
                fg_color="transparent",
                hover_color="#303B37",
                text_color=WHITE,
                command=command
            ).pack(fill="x", padx=10, pady=3)

        ctk.CTkLabel(
            self.sidebar,
            text="Better Customer\nService, Bigger\nSuccess!",
            font=("Arial", 12, "bold"),
            text_color=GREY,
            justify="center"
        ).pack(side="bottom", pady=(0, 12))

        ctk.CTkButton(
            self.sidebar,
            text="↪  Logout",
            height=38,
            fg_color=GREEN,
            hover_color="#B5DB4E",
            text_color=BLACK,
            font=("Arial", 12, "bold"),
            command=self.logout
        ).pack(side="bottom", fill="x", padx=12, pady=12)

    # HEADER
    def create_header(self):

        header = ctk.CTkFrame(
            self.main, height=62,
            fg_color=BLACK, corner_radius=0
        )
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            header,
            text="CUSTOMER MANAGEMENT SYSTEM",
            font=("Arial", 19, "bold"),
            text_color=GREEN
        ).grid(row=0, column=0, sticky="w", padx=18)

        self.date_label = ctk.CTkLabel(
            header,
            text="",
            font=("Arial", 11, "bold"),
            text_color=WHITE
        )
        self.date_label.grid(row=0, column=1, padx=15)

        self.update_clock()

    def update_clock(self):
        self.date_label.configure(
            text=datetime.now().strftime("%b %d, %Y | %I:%M:%S %p")
        )
        self.after(1000, self.update_clock)

    # CONTENT
    def create_content(self):

        ctk.CTkLabel(
            self.body, text="Dashboard Overview",
            font=("Arial", 18, "bold"),
            text_color=BLACK
        ).grid(row=0, column=0, sticky="w", pady=(3, 7))

        stats = ctk.CTkFrame(self.body, fg_color=WHITE)
        stats.grid(row=1, column=0, sticky="ew")

        for col in range(3):
            stats.grid_columnconfigure(col, weight=1)

        self.total_label = self.create_stat_card(
            stats, 0, "Total Customers"
        )
        self.active_label = self.create_stat_card(
            stats, 1, "Active Customers"
        )
        self.inactive_label = self.create_stat_card(
            stats, 2, "Inactive Customers"
        )

        ctk.CTkLabel(
            self.body, text="＋ Customer Registration",
            font=("Arial", 17, "bold"),
            text_color=BLACK
        ).grid(row=2, column=0, sticky="w", pady=(10, 5))

        self.create_form()

        ctk.CTkLabel(
            self.body, text="⌕ Customer Records",
            font=("Arial", 17, "bold"),
            text_color=BLACK
        ).grid(row=4, column=0, sticky="w", pady=(9, 4))

        self.create_table()

    # STATISTICS
    def create_stat_card(self, parent, column, title):

        card = ctk.CTkFrame(
            parent, fg_color=PANEL,
            corner_radius=9, height=70
        )
        card.grid(row=0, column=column, sticky="ew", padx=4)
        card.grid_propagate(False)

        ctk.CTkLabel(
            card, text="●",
            text_color=GREEN,
            font=("Arial", 22, "bold")
        ).pack(side="left", padx=15)

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="y", pady=7)

        ctk.CTkLabel(
            info, text=title,
            font=("Arial", 11, "bold"),
            text_color=WHITE
        ).pack(anchor="w")

        value = ctk.CTkLabel(
            info, text="0",
            font=("Arial", 21, "bold"),
            text_color=GREEN
        )
        value.pack(anchor="w")

        return value
        # REGISTRATION FORM
    def create_form(self):

        form = ctk.CTkFrame(
            self.body, fg_color=WHITE,
            border_width=1, border_color=BORDER,
            corner_radius=8
        )
        form.grid(row=3, column=0, sticky="ew")

        for col in range(4):
            form.grid_columnconfigure(col, weight=1)

        fields = [
            ("Customer ID", "customer_id", 0, 0),
            ("First Name", "first_name", 0, 2),
            ("Last Name", "last_name", 1, 0),
            ("Phone Number", "phone", 1, 2),
            ("Email Address", "email", 2, 0),
            ("Address", "address", 2, 2)
        ]

        for label, key, row, col in fields:

            ctk.CTkLabel(
                form, text=label + ":",
                font=("Arial", 10, "bold"),
                text_color=BLACK
            ).grid(
                row=row, column=col,
                padx=(10, 5), pady=4, sticky="w"
            )

            entry = ctk.CTkEntry(
                form, height=29,
                placeholder_text=(
                    "Auto generated" if key == "customer_id"
                    else "Enter " + label.lower()
                )
            )
            entry.grid(
                row=row, column=col + 1,
                padx=(3, 10), pady=4, sticky="ew"
            )

            self.entries[key] = entry

            if key == "customer_id":
                entry.configure(state="disabled")

        self.gender = self.make_combo(
            form, "Gender:", 3, 0,
            ["Male", "Female"]
        )
        self.customer_type = self.make_combo(
            form, "Customer Type:", 3, 2,
            ["Regular", "Premium", "VIP"]
        )
        self.status = self.make_combo(
            form, "Status:", 4, 0,
            ["Active", "Inactive"]
        )

        buttons = ctk.CTkFrame(form, fg_color="transparent")
        buttons.grid(row=5, column=0, columnspan=4, pady=8)

        actions = [
            ("Save Customer", self.save_customer, GREEN, BLACK),
            ("Update Customer", self.edit_customer, BLACK, WHITE),
            ("Delete Customer", self.remove_customer, BLACK, WHITE),
            ("Clear Fields", self.clear_fields, BLACK, WHITE)
        ]

        for text, command, color, text_color in actions:
            ctk.CTkButton(
                buttons, text=text, width=135, height=31,
                fg_color=color, text_color=text_color,
                hover_color="#B5DB4E" if color == GREEN else "#303B37",
                command=command
            ).pack(side="left", padx=4)

    def make_combo(self, parent, label, row, col, values):

        ctk.CTkLabel(
            parent, text=label,
            font=("Arial", 10, "bold"),
            text_color=BLACK
        ).grid(row=row, column=col, padx=(10, 5), pady=4, sticky="w")

        combo = ctk.CTkComboBox(
            parent, values=values, height=29
        )
        combo.grid(
            row=row, column=col + 1,
            padx=(3, 10), pady=4, sticky="ew"
        )
        combo.set(values[0])

        return combo

    # CUSTOMER TABLE
    def create_table(self):

        records = ctk.CTkFrame(self.body, fg_color=WHITE)
        records.grid(row=5, column=0, sticky="nsew")
        records.grid_columnconfigure(0, weight=1)
        records.grid_rowconfigure(1, weight=1)

        search_frame = ctk.CTkFrame(records, fg_color=WHITE)
        search_frame.grid(row=0, column=0, sticky="ew", pady=3)

        self.search_entry = ctk.CTkEntry(
            search_frame, width=330, height=32,
            placeholder_text="Search by name, phone or email..."
        )
        self.search_entry.pack(side="left", padx=4)

        ctk.CTkButton(
            search_frame, text="Search", width=85,
            fg_color=GREEN, text_color=BLACK,
            command=self.search_records
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            search_frame, text="Show All", width=85,
            fg_color=BLACK, text_color=WHITE,
            command=self.load_customers
        ).pack(side="left", padx=3)

        table_frame = ctk.CTkFrame(records, fg_color=WHITE)
        table_frame.grid(row=1, column=0, sticky="nsew")

        columns = ("ID", "Name", "Phone", "Email", "Status")

        self.table = ttk.Treeview(
            table_frame, columns=columns,
            show="headings", height=5
        )

        widths = {
            "ID": 75, "Name": 170, "Phone": 140,
            "Email": 220, "Status": 100
        }

        for column in columns:
            self.table.heading(column, text=column)
            self.table.column(
                column, width=widths[column], anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical",
            command=self.table.yview
        )
        self.table.configure(yscrollcommand=scrollbar.set)

        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.table.bind("<<TreeviewSelect>>", self.select_customer)

    # FOOTER
    def create_footer(self):

        footer = ctk.CTkFrame(
            self.main, height=27,
            fg_color=BLACK, corner_radius=0
        )
        footer.grid(row=2, column=0, sticky="ew")

        self.footer_status = ctk.CTkLabel(
            footer, text="● Ready",
            text_color=GREEN
        )
        self.footer_status.pack(side="left", padx=12)

        self.footer_total = ctk.CTkLabel(
            footer, text="Total Customers: 0",
            text_color=WHITE
        )
        self.footer_total.pack(side="right", padx=12)

    # FORM DATA
    def get_form_data(self):

        return {
            "first_name": self.entries["first_name"].get().strip(),
            "last_name": self.entries["last_name"].get().strip(),
            "gender": self.gender.get(),
            "phone": self.entries["phone"].get().strip(),
            "email": self.entries["email"].get().strip(),
            "address": self.entries["address"].get().strip(),
            "status": self.status.get(),
            "customer_type": self.customer_type.get()
        }

    # LOAD STATISTICS
    def load_statistics(self):

        stats = get_stats()

        total = stats.get("total_customers", 0)
        active = stats.get("active_customers", 0)
        inactive = stats.get("inactive_customers", 0)

        self.total_label.configure(text=str(total))
        self.active_label.configure(text=str(active))
        self.inactive_label.configure(text=str(inactive))

        self.footer_total.configure(
            text=f"Total Customers: {total}"
        )

    # LOAD CUSTOMERS
    def load_customers(self):

        for item in self.table.get_children():
            self.table.delete(item)

        for customer in get_customers():

            name = (
                str(customer.get("first_name", "")) + " " +
                str(customer.get("last_name", ""))
            ).strip()

            self.table.insert(
                "", "end",
                values=(
                    customer.get("customer_id", ""),
                    name,
                    customer.get("phone", ""),
                    customer.get("email", ""),
                    customer.get("status", "")
                )
            )

        self.load_statistics()

    # SELECT CUSTOMER
    def select_customer(self, event=None):

        selected = self.table.selection()
        if not selected:
            return

        customer_id = str(
            self.table.item(selected[0], "values")[0]
        )

        for customer in get_customers():

            if str(customer.get("customer_id")) == customer_id:

                self.entries["customer_id"].configure(state="normal")
                self.entries["customer_id"].delete(0, "end")
                self.entries["customer_id"].insert(0, customer_id)
                self.entries["customer_id"].configure(state="disabled")

                for key in (
                    "first_name", "last_name",
                    "phone", "email", "address"
                ):
                    self.entries[key].delete(0, "end")
                    self.entries[key].insert(
                        0, customer.get(key, "") or ""
                    )

                self.gender.set(customer.get("gender", "Male"))
                self.customer_type.set(
                    customer.get("customer_type", "Regular")
                )
                self.status.set(customer.get("status", "Active"))
                break
                # SAVE CUSTOMER
    def save_customer(self):

        data = self.get_form_data()

        if not data["first_name"] or not data["last_name"] or not data["phone"]:
            messagebox.showwarning(
                "Missing Information",
                "First Name, Last Name and Phone are required."
            )
            return

        try:
            success, message = add_customer(**data)

            if success:
                messagebox.showinfo("Success", message)
                self.clear_fields()
                self.load_customers()
            else:
                messagebox.showerror("Error", message)

        except Exception as error:
            messagebox.showerror("Save Error", str(error))

    # UPDATE CUSTOMER
    def edit_customer(self):

        customer_id = self.entries["customer_id"].get().strip()

        if not customer_id:
            messagebox.showwarning(
                "Select Customer",
                "Select a customer from the table first."
            )
            return

        try:
            success, message = update_customer(
                customer_id, **self.get_form_data()
            )

            if success:
                messagebox.showinfo("Success", message)
                self.clear_fields()
                self.load_customers()
            else:
                messagebox.showerror("Update Error", message)

        except Exception as error:
            messagebox.showerror("Update Error", str(error))

    # DELETE CUSTOMER
    def remove_customer(self):

        customer_id = self.entries["customer_id"].get().strip()

        if not customer_id:
            messagebox.showwarning(
                "Select Customer",
                "Select a customer from the table first."
            )
            return

        if not messagebox.askyesno(
            "Confirm Delete",
            "Delete this customer?"
        ):
            return

        try:
            success, message = delete_customer(customer_id)

            if success:
                messagebox.showinfo("Success", message)
                self.clear_fields()
                self.load_customers()
            else:
                messagebox.showerror("Delete Error", message)

        except Exception as error:
            messagebox.showerror("Delete Error", str(error))

    # CLEAR FIELDS
    def clear_fields(self):

        for key, entry in self.entries.items():

            if key == "customer_id":
                entry.configure(state="normal")

            entry.delete(0, "end")

            if key == "customer_id":
                entry.configure(state="disabled")

        self.gender.set("Male")
        self.customer_type.set("Regular")
        self.status.set("Active")

        for item in self.table.selection():
            self.table.selection_remove(item)

    # SEARCH
    def search_records(self):

        query = self.search_entry.get().strip().lower()

        for item in self.table.get_children():
            self.table.delete(item)

        matches = 0

        for customer in get_customers():

            searchable = " ".join([
                str(customer.get("customer_id", "")),
                str(customer.get("first_name", "")),
                str(customer.get("last_name", "")),
                str(customer.get("phone", "")),
                str(customer.get("email", ""))
            ]).lower()

            if query in searchable:

                name = (
                    str(customer.get("first_name", "")) + " " +
                    str(customer.get("last_name", ""))
                ).strip()

                self.table.insert(
                    "", "end",
                    values=(
                        customer.get("customer_id", ""),
                        name,
                        customer.get("phone", ""),
                        customer.get("email", ""),
                        customer.get("status", "")
                    )
                )
                matches += 1

        if matches == 0:
            messagebox.showinfo(
                "Search", "No matching customer records found."
            )

    # NAVIGATION
    def show_dashboard(self):
        self.load_customers()

    def open_reports(self):
        try:
            from pages.reports import ReportsWindow
            ReportsWindow(self)
        except Exception as error:
            messagebox.showerror("Reports Error", str(error))

    # SETTINGS
    def show_settings(self):
        user_id = self.user.get("id")

        if not user_id:
            messagebox.showerror(
                "Settings Error",
                "User ID not found. Please log in again."
            )
            return

        user_data = get_user_profile(user_id)

        if not user_data:
            messagebox.showerror(
                "Settings Error",
                "Could not load your profile."
            )
            return

        window = ctk.CTkToplevel(self)
        window.title("Account Settings")
        window.geometry("550x570")
        window.configure(fg_color=WHITE)
        window.resizable(False, False)
        window.transient(self)
        window.grab_set()

        ctk.CTkLabel(
            window,
            text="ACCOUNT SETTINGS",
            font=("Arial", 23, "bold"),
            text_color=BLACK
        ).pack(pady=(25, 5))

        ctk.CTkLabel(
            window,
            text="Manage your personal information",
            text_color=GREY
        ).pack(pady=(0, 20))

        form = ctk.CTkFrame(window, fg_color=WHITE)
        form.pack(fill="x", padx=35)

        entries = {}

        fields = [
            ("Full Name", "full_name"),
            ("Username", "username"),
            ("Email Address", "email"),
            ("Phone Number", "phone")
        ]

        for label, key in fields:
            ctk.CTkLabel(
                form,
                text=label,
                text_color=BLACK,
                font=("Arial", 12, "bold")
            ).pack(anchor="w", pady=(10, 3))

            entry = ctk.CTkEntry(
                form,
                height=38,
                text_color=BLACK
            )
            entry.pack(fill="x", pady=3)
            entry.insert(0, str(user_data.get(key) or ""))

            if key == "username":
                entry.configure(state="disabled")

            entries[key] = entry

        def save_profile():
            full_name = entries["full_name"].get().strip()
            email = entries["email"].get().strip()
            phone = entries["phone"].get().strip()

            if not full_name:
                messagebox.showwarning(
                    "Validation",
                    "Full name is required.",
                    parent=window
                )
                return

            try:
                success, message = update_user_profile(
                    user_id, full_name, email, phone
                )

                if success:
                    self.user["full_name"] = full_name
                    self.user["email"] = email
                    self.user["phone"] = phone

                    messagebox.showinfo(
                        "Success", message, parent=window
                    )
                    window.destroy()
                else:
                    messagebox.showerror(
                        "Error", message, parent=window
                    )

            except Exception as error:
                messagebox.showerror(
                    "Settings Error", str(error), parent=window
                )

        ctk.CTkButton(
            window,
            text="SAVE CHANGES",
            height=42,
            fg_color=GREEN,
            text_color=BLACK,
            command=save_profile
        ).pack(fill="x", padx=35, pady=20)

        ctk.CTkButton(
            window,
            text="CLOSE",
            fg_color=BLACK,
            text_color=WHITE,
            command=window.destroy
        ).pack(fill="x", padx=35)

    
    # ABOUT PAGE
    def show_about(self):

        window = ctk.CTkToplevel(self)
        window.title("About CMS")
        window.geometry("600x520")
        window.configure(fg_color=WHITE)
        window.resizable(False, False)
        window.transient(self)
        window.grab_set()

        # Logo
        ctk.CTkLabel(
            window,
            text="●",
            font=("Arial", 65, "bold"),
            text_color=GREEN
        ).pack(pady=(25, 0))

        ctk.CTkLabel(
            window,
            text="CUSTOMER MANAGEMENT SYSTEM",
            font=("Arial", 23, "bold"),
            text_color=BLACK
        ).pack(pady=8)

        ctk.CTkLabel(
            window,
            text="CMS | GoalZone Technologies",
            font=("Arial", 13),
            text_color=GREY
        ).pack()

        # Description
        card = ctk.CTkFrame(
            window,
            fg_color=PANEL,
            corner_radius=12
        )
        card.pack(fill="x", padx=35, pady=25)

        ctk.CTkLabel(
            card,
            text="ABOUT THE APPLICATION",
            font=("Arial", 16, "bold"),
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
            font=("Arial", 13),
            text_color=WHITE,
            wraplength=470,
            justify="center"
        ).pack(padx=20, pady=(0, 20))

        ctk.CTkLabel(
            window,
            text="TECHNOLOGY USED",
            font=("Arial", 14, "bold"),
            text_color=BLACK
        ).pack(pady=(0, 8))

        ctk.CTkLabel(
            window,
            text="Python  |  CustomTkinter  |  SQLite",
            font=("Arial", 13),
            text_color=GREY
        ).pack()

        ctk.CTkLabel(
            window,
            text="Version 1.0",
            font=("Arial", 12, "bold"),
            text_color=BLACK
        ).pack(pady=12)

        ctk.CTkButton(
            window,
            text="CLOSE",
            height=40,
            fg_color=GREEN,
            hover_color="#B5DB4E",
            text_color=BLACK,
            command=window.destroy
        ).pack(fill="x", padx=35, pady=12)


    # LOGOUT
    def logout(self):

        if messagebox.askyesno(
            "Logout", "Are you sure you want to logout?"
        ):
            self.destroy()

            from pages.welcome import WelcomeApp

            app = WelcomeApp()
            app.mainloop()


if __name__ == "__main__":
    app = DashboardApp()
    app.mainloop()