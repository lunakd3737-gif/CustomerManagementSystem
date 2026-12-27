
# Customer Management System (CMS)

## Project Information

**Project Name:** Customer Management System  
**Organization:** GoalZone Technologies  
**Version:** 1.0  
**Programming Language:** Python

## Description

The Customer Management System (CMS) is a desktop application designed to help businesses manage customer information easily and efficiently.

The application allows users to register, view, search, update, and delete customer records.

## Main Features

- Manager Login
- First-Run Manager Account Setup
- Manager-Only Creation of Additional Manager Accounts
- Separate Customer Login and Portal
- Customer Portal for personal profile and linked customer record
- Customer Record Update Requests with Manager Approval
- Dashboard Overview
- Customer Registration
- View Customer Records
- Search Customers
- Update Customer Information
- Delete Customer Records
- Customer Status Management
- Customer Type Management
- Account Settings
- Reports
- About Page
- Logout

## Technologies Used

- Python
- CustomTkinter
- SQLite
- Visual Studio Code
- Git and GitHub

## Project Structure

```text
CustomerManagementSystem-main2/
├── pages/
│   ├── __init__.py
│   ├── customer_portal.py
│   ├── customers.py
│   ├── dashboard.py
│   ├── manager_auth.py
│   ├── reports.py
│   └── welcome.py
├── customer_app.py
├── customers.db
├── database.py
├── main.py
├── README.md
├── requirements.txt
└── tests/
    └── test_manager_accounts.py
```

## Installation

### 1. Install Python

Download and install Python on your computer.

### 2. Install Required Libraries

Open the terminal and run:

```bash
pip install -r requirements.txt
```

### 3. Run the Application

Start the manager sign-in screen; the dashboard opens after a manager logs in:

```bash
python main.py
```

Start the customer login and portal separately:

```bash
python customer_app.py
```

### 4. Run Manager Account Checks

The manager-account checks use temporary databases and do not modify
`customers.db`:

```bash
python tests\test_manager_accounts.py
```

## Database

The application uses SQLite to store customer and user information.

When the project folder is saved on the Desktop, the active database is at
`Desktop\CustomerManagementSystem-main2\customers.db`. Database access and
account operations are implemented in `database.py`.

The manager dashboard requires a manager login. On the first launch, create the
initial manager account from the manager sign-in screen. After that, only a
signed-in manager can create additional manager accounts from the dashboard.
Customer accounts are created separately through `customer_app.py`; customer
registration cannot create manager accounts.

New customer accounts are linked to their own customer records. Customer
record changes are submitted as pending requests for a manager to approve or
reject; account profile changes are saved separately and immediately. Gender
is selected during signup or manager-created record creation and cannot be
changed afterward; older identifiable self-created records are marked
Unspecified.

## Project Purpose

The purpose of this project is to provide a simple and organized system for managing business customer information.

## Developer

**GoalZone Technologies**

## Version

1.0

## Group Members

| No. | NAME | ID |
|---|---|---|
| 1 | ABEL HUMNESA | 0050/18 |
| 2 | AMEN KEDIR | 0179/18 |
| 3 | BETHLEHEM DAWIT | 0329/18 |
| 4 | NEBIYU IBRAHIM | 1293/18 |
| 5 | MESFIN GEBREMEDHIN | 1113/18 |

