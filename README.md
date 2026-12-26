# Customer Management System (CMS)

## Project Information

- **Project Name:** Customer Management System
- **Organization:** GoalZone Technologies
- **Version:** 1.0
- **Programming Language:** Python
- **Project Type:** Desktop Application

## Description

The Customer Management System (CMS) is a desktop application designed to help businesses manage customer information easily and efficiently.

The system allows managers and customers to access different features according to their account roles. Managers can manage customer records, while customers can access their personal accounts and submit record update requests.

## Main Features

### Manager Features
- Manager Login
- First-Run Manager Account Setup
- Create Additional Manager Accounts
- Dashboard Overview
- Customer Registration
- View Customer Records
- Search Customers
- Update Customer Information
- Delete Customer Records
- Customer Status Management
- Customer Type Management
- Approve or Reject Customer Update Requests
- Account Settings
- Reports
- About Page
- Logout

### Customer Features
- Separate Customer Login
- Customer Registration
- Personal Customer Portal
- View Personal Profile
- Access Linked Customer Record
- Submit Customer Record Update Requests
- View Account Information

## Technologies Used

- Python
- CustomTkinter
- SQLite
- Visual Studio Code
- Git
- GitHub

## Project Structure

```text
CustomerManagementSystem/
│
├── pages/
│   ├── __init__.py
│   ├── customer_portal.py
│   ├── customers.py
│   ├── dashboard.py
│   ├── manager_auth.py
│   ├── reports.py
│   └── welcome.py
│
├── tests/
│   └── test_manager_accounts.py
│
├── customer_app.py
├── database.py
├── main.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Installation and Setup

### 1. Install Python

Download and install Python from:

https://www.python.org/downloads/

### 2. Clone the Repository

```bash
git clone https://github.com/lunakd3737-gif/CustomerManagementSystem.git
```

### 3. Open the Project Folder

```bash
cd CustomerManagementSystem
```

### 4. Install Required Libraries

```bash
pip install -r requirements.txt
```

### 5. Run the Manager Application

```bash
python main.py
```

On the first launch, create the initial manager account. After successful login, the manager dashboard will open.

### 6. Run the Customer Application

```bash
python customer_app.py
```

Customers can register and log in through the separate customer application.

### 7. Run Manager Account Tests

```bash
python tests/test_manager_accounts.py
```

The tests use temporary databases and do not modify the main customer database.

## Database

The application uses SQLite to store customer and user information.

The database operations are implemented in `database.py`.

The system supports:
- Manager account management
- Customer account management
- Customer record management
- Customer profile information
- Customer update requests

The initial manager account is created during the first application setup. Only authorized managers can create additional manager accounts.

Customer accounts are created separately and linked to their corresponding customer records.

Customer record update requests require manager approval or rejection.

## Project Purpose

The purpose of this project is to provide a simple, secure, and organized solution for managing business customer information.

## Developer

**GoalZone Technologies**

## Version

**1.0**

## Group Members

| No. | NAME | ID |
|---|---|---|
| 1 | ABEL HUMNESA | 0050/18 |
| 2 | AMEN KEDIR | 0179/18 |
| 3 | BETHLEHEM DAWIT | 0329/18 |
| 4 | NEBIYU IBRAHIM | 1293/18 |
| 5 | MESFIN GEBREMEDHIN | 1113/18 |

## GitHub Repository

https://github.com/lunakd3737-gif/CustomerManagementSystem

