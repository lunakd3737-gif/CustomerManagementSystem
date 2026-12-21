import sqlite3
import hashlib
import secrets
from pathlib import Path
import phonenumbers
from phonenumbers import NumberParseException
from email_validator import validate_email, EmailNotValidError

# ==================================================
# DATABASE LOCATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
DB_FILE = BASE_DIR / "customers.db"


def get_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ==================================================
# PASSWORD SECURITY
# ==================================================

def hash_password(password):
    salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    return f"pbkdf2${salt}${hashed}"


def verify_password(password, stored):
    if stored.startswith("pbkdf2$"):
        try:
            _, salt, saved_hash = stored.split("$")

            hashed = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode(),
                salt.encode(),
                100000
            ).hex()

            return secrets.compare_digest(hashed, saved_hash)

        except ValueError:
            return False

    return secrets.compare_digest(password, stored)


# ==================================================
# EMAIL VALIDATION
# ==================================================

def verify_email(email_str):
    if not email_str or not str(email_str).strip():
        return ""

    try:
        return validate_email(
            str(email_str).strip(),
            check_deliverability=False
        ).normalized

    except EmailNotValidError:
        return False


# ==================================================
# PHONE NUMBER VALIDATION
# ==================================================

def validate_phone(number_str):
    if not number_str or not str(number_str).strip():
        return False

    try:
        parsed_number = phonenumbers.parse(
            str(number_str).strip(),
            "ET"
        )

        if not phonenumbers.is_valid_number(parsed_number):
            return False

        return phonenumbers.format_number(
            parsed_number,
            phonenumbers.PhoneNumberFormat.E164
        )

    except NumberParseException:
        return False


# ==================================================
# USERS TABLE
# ==================================================

def create_users_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL DEFAULT '',
            username TEXT NOT NULL COLLATE NOCASE UNIQUE,
            email TEXT UNIQUE,
            phone TEXT UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Customer',
            status TEXT NOT NULL DEFAULT 'Active',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# ==================================================
# CUSTOMERS TABLE
# ==================================================

def create_customers_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id TEXT UNIQUE,
            first_name TEXT DEFAULT '',
            last_name TEXT DEFAULT '',
            gender TEXT DEFAULT 'Male',
            phone TEXT DEFAULT '',
            email TEXT DEFAULT '',
            address TEXT DEFAULT '',
            status TEXT DEFAULT 'Active',
            customer_type TEXT DEFAULT 'Regular',
            registration_date TEXT DEFAULT CURRENT_TIMESTAMP,
            created_by TEXT
        )
    """)

    conn.commit()
    conn.close()


# ==================================================
# DATABASE MIGRATION
# ==================================================

def migrate_customers_table():
    conn = get_connection()

    columns = {
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(customers)"
        ).fetchall()
    }

    required_columns = {
        "customer_id": "TEXT",
        "first_name": "TEXT DEFAULT ''",
        "last_name": "TEXT DEFAULT ''",
        "gender": "TEXT DEFAULT 'Male'",
        "phone": "TEXT DEFAULT ''",
        "email": "TEXT DEFAULT ''",
        "address": "TEXT DEFAULT ''",
        "status": "TEXT DEFAULT 'Active'",
        "customer_type": "TEXT DEFAULT 'Regular'",
        "registration_date": "TEXT",
        "created_by": "TEXT"
    }

    for column, definition in required_columns.items():
        if column not in columns:
            conn.execute(
                f"ALTER TABLE customers ADD COLUMN {column} {definition}"
            )

    rows = conn.execute("""
        SELECT rowid
        FROM customers
        WHERE customer_id IS NULL OR customer_id = ''
        ORDER BY rowid
    """).fetchall()

    for row in rows:
        customer_id = f"C{row['rowid']:03d}"

        conn.execute("""
            UPDATE customers
            SET customer_id = ?
            WHERE rowid = ?
        """, (customer_id, row["rowid"]))

    try:
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_customer_phone
            ON customers(phone)
            WHERE TRIM(phone) != ''
        """)
    except sqlite3.IntegrityError:
        print("Warning: Existing duplicate customer phone numbers found.")

    try:
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS
            unique_customer_email
            ON customers(LOWER(TRIM(email)))
            WHERE TRIM(email) != ''
        """)
    except sqlite3.IntegrityError:
        print("Warning: Existing duplicate customer emails found.")

    conn.commit()
    conn.close()


# ==================================================
# INITIALIZE DATABASE
# ==================================================

def init_db():
    create_users_table()
    create_customers_table()
    migrate_customers_table()

    print("Database initialized successfully.")
    print("Database location:", DB_FILE)


# ==================================================
# REGISTER USER
# ==================================================

def register_user(
    full_name="",
    username="",
    email="",
    phone="",
    password=""
):
    if not full_name.strip() or not username.strip() or not password:
        return False, "Please fill in all required fields."

    if email:
        email = verify_email(email)

        if not email:
            return False, "Please enter a valid email address."

    if phone:
        phone = validate_phone(phone)

        if not phone:
            return False, "Please enter a valid phone number."

    conn = get_connection()

    try:
        count = conn.execute(
            "SELECT COUNT(*) FROM users"
        ).fetchone()[0]

        role = "Admin" if count == 0 else "Customer"

        conn.execute("""
            INSERT INTO users (
                full_name, username, email, phone,
                password, role, status
            )
            VALUES (?, ?, ?, ?, ?, ?, 'Active')
        """, (
            full_name.strip(),
            username.strip(),
            email.strip(),
            phone.strip(),
            hash_password(password),
            role
        ))

        conn.commit()
        return True, "Account created successfully."

    except sqlite3.IntegrityError as error:
        message = str(error).lower()

        if "username" in message:
            return False, "Username already exists."

        if "email" in message:
            return False, "Email already exists."

        if "phone" in message:
            return False, "Phone number already exists."

        return False, str(error)

    except Exception as error:
        return False, str(error)

    finally:
        conn.close()


# ==================================================
# LOGIN
# ==================================================

def authenticate_user(username, password):
    conn = get_connection()

    user = conn.execute("""
        SELECT * FROM users
        WHERE username = ?
    """, (username.strip(),)).fetchone()

    conn.close()

    if not user:
        return None

    if user["status"] != "Active":
        return None

    if verify_password(password, user["password"]):
        return dict(user)

    return None


# ==================================================
# CUSTOMER DUPLICATE CHECK
# ==================================================

def check_customer_duplicate(phone, email, customer_id=None):
    phone = phone.strip()
    email = email.strip().lower()

    conn = get_connection()

    try:
        if phone:
            query = """
                SELECT customer_id FROM customers
                WHERE phone = ?
            """

            params = [phone]

            if customer_id:
                query += " AND customer_id != ?"
                params.append(customer_id)

            if conn.execute(query, params).fetchone():
                return "This phone number already exists."

        if email:
            query = """
                SELECT customer_id FROM customers
                WHERE LOWER(TRIM(email)) = ?
            """

            params = [email]

            if customer_id:
                query += " AND customer_id != ?"
                params.append(customer_id)

            if conn.execute(query, params).fetchone():
                return "This email address already exists."

        return None

    finally:
        conn.close()


# ==================================================
# ADD CUSTOMER
# ==================================================

def add_customer(**data):
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()

    if not phone:
        return False, "Phone number is required."

    phone = validate_phone(phone)

    if not phone:
        return False, "Please enter a valid phone number."

    if email:
        email = verify_email(email)

        if not email:
            return False, "Please enter a valid email address."

    duplicate = check_customer_duplicate(phone, email)

    if duplicate:
        return False, duplicate

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        if conn.execute(
            "SELECT 1 FROM customers WHERE phone = ?",
            (phone,)
        ).fetchone():
            conn.rollback()
            return False, "This phone number already exists."

        if email and conn.execute(
            "SELECT 1 FROM customers WHERE LOWER(TRIM(email)) = ?",
            (email.lower(),)
        ).fetchone():
            conn.rollback()
            return False, "This email address already exists."

        cursor = conn.execute("""
            INSERT INTO customers (
                first_name, last_name, gender, phone, email,
                address, status, customer_type
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            data.get("first_name", "").strip(),
            data.get("last_name", "").strip(),
            data.get("gender", "Male"),
            phone,
            email,
            data.get("address", "").strip(),
            data.get("status", "Active"),
            data.get("customer_type", "Regular")
        ))

        customer_id = f"C{cursor.lastrowid:03d}"

        conn.execute(
            "UPDATE customers SET customer_id = ? WHERE id = ?",
            (customer_id, cursor.lastrowid)
        )

        conn.commit()
        return True, f"Customer {customer_id} saved successfully."

    except sqlite3.IntegrityError as error:
        conn.rollback()
        return False, f"Duplicate or invalid information: {error}"

    except Exception as error:
        conn.rollback()
        return False, str(error)

    finally:
        conn.close()


# ==================================================
# GET CUSTOMERS
# ==================================================

def get_customers():
    conn = get_connection()

    rows = conn.execute("""
        SELECT * FROM customers
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


# ==================================================
# UPDATE CUSTOMER
# ==================================================

def update_customer(customer_id, **data):
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()

    if not phone:
        return False, "Phone number is required."

    phone = validate_phone(phone)

    if not phone:
        return False, "Please enter a valid phone number."

    if email:
        email = verify_email(email)

        if not email:
            return False, "Please enter a valid email address."

    duplicate = check_customer_duplicate(
        phone, email, customer_id
    )

    if duplicate:
        return False, duplicate

    conn = get_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        if conn.execute("""
            SELECT 1 FROM customers
            WHERE phone = ? AND customer_id != ?
        """, (phone, customer_id)).fetchone():
            return False, "This phone number already exists."

        if email and conn.execute("""
            SELECT 1 FROM customers
            WHERE LOWER(TRIM(email)) = ?
            AND customer_id != ?
        """, (email.lower(), customer_id)).fetchone():
            return False, "This email address already exists."

        cursor = conn.execute("""
            UPDATE customers
            SET
                first_name = ?,
                last_name = ?,
                gender = ?,
                phone = ?,
                email = ?,
                address = ?,
                status = ?,
                customer_type = ?
            WHERE customer_id = ?
        """, (
            data.get("first_name", "").strip(),
            data.get("last_name", "").strip(),
            data.get("gender", "Male"),
            phone,
            email,
            data.get("address", "").strip(),
            data.get("status", "Active"),
            data.get("customer_type", "Regular"),
            customer_id
        ))

        if cursor.rowcount == 0:
            conn.rollback()
            return False, "Customer not found."

        conn.commit()
        return True, "Customer updated successfully."

    except sqlite3.IntegrityError as error:
        conn.rollback()
        return False, f"Duplicate or invalid information: {error}"

    except Exception as error:
        conn.rollback()
        return False, str(error)

    finally:
        conn.close()


# ==================================================
# DELETE CUSTOMER
# ==================================================

def delete_customer(customer_id):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            DELETE FROM customers
            WHERE customer_id = ?
        """, (customer_id,))

        conn.commit()

        if cursor.rowcount == 0:
            return False, "Customer not found."

        return True, "Customer deleted successfully."

    except Exception as error:
        return False, str(error)

    finally:
        conn.close()


# ==================================================
# SEARCH CUSTOMERS
# ==================================================

def search_customers(query):
    query = f"%{query.strip()}%"

    conn = get_connection()

    rows = conn.execute("""
        SELECT * FROM customers
        WHERE customer_id LIKE ?
        OR first_name LIKE ?
        OR last_name LIKE ?
        OR phone LIKE ?
        OR email LIKE ?
        ORDER BY id DESC
    """, (query, query, query, query, query)).fetchall()

    conn.close()

    return [dict(row) for row in rows]


# ==================================================
# CUSTOMER STATISTICS
# ==================================================

def get_stats():
    conn = get_connection()

    total = conn.execute(
        "SELECT COUNT(*) FROM customers"
    ).fetchone()[0]

    active = conn.execute("""
        SELECT COUNT(*) FROM customers
        WHERE LOWER(status) = 'active'
    """).fetchone()[0]

    inactive = conn.execute("""
        SELECT COUNT(*) FROM customers
        WHERE LOWER(status) = 'inactive'
    """).fetchone()[0]

    conn.close()

    return {
        "total_customers": total,
        "active_customers": active,
        "inactive_customers": inactive
    }


# ==================================================
# USER MANAGEMENT
# ==================================================

def get_users():
    conn = get_connection()

    rows = conn.execute("""
        SELECT id, full_name, username, email,
               phone, role, status
        FROM users
        ORDER BY id DESC
    """).fetchall()

    conn.close()

    return [dict(row) for row in rows]


def update_user_role(user_id, role):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE users SET role = ?
            WHERE id = ?
        """, (role, user_id))

        conn.commit()
        return cursor.rowcount > 0

    finally:
        conn.close()


def set_user_status(user_id, status):
    conn = get_connection()

    try:
        cursor = conn.execute("""
            UPDATE users SET status = ?
            WHERE id = ?
        """, (status, user_id))

        conn.commit()
        return cursor.rowcount > 0

    finally:
        conn.close()


def get_user_profile(user_id):
    conn = get_connection()

    user = conn.execute("""
        SELECT id, full_name, username,
               email, phone, role, status
        FROM users
        WHERE id = ?
    """, (user_id,)).fetchone()

    conn.close()

    return dict(user) if user else None


# ==================================================
# UPDATE USER PROFILE
# ==================================================

def update_user_profile(user_id, full_name, email, phone):

    email = verify_email(email) if email else ""

    if email is False:
        return False, "Please enter a valid email address."

    phone = validate_phone(phone) if phone else ""

    if phone is False:
        return False, "Please enter a valid phone number."

    conn = get_connection()

    try:
        conn.execute("""
            UPDATE users
            SET full_name = ?, email = ?, phone = ?
            WHERE id = ?
        """, (full_name, email or None, phone or None, user_id))

        conn.commit()
        return True, "Profile updated successfully."

    except sqlite3.IntegrityError as error:
        message = str(error).lower()

        if "email" in message:
            return False, "This email address is already in use."

        if "phone" in message:
            return False, "This phone number is already in use."

        return False, str(error)

    except Exception as error:
        return False, str(error)

    finally:
        conn.close()


# ==================================================
# RUN DATABASE DIRECTLY
# ==================================================

if __name__ == "__main__":
    init_db()
