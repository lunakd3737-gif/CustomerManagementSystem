import sqlite3
import hashlib
import json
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
            gender TEXT DEFAULT 'Unspecified',
            phone TEXT DEFAULT '',
            email TEXT DEFAULT '',
            address TEXT DEFAULT '',
            status TEXT DEFAULT 'Active',
            customer_type TEXT DEFAULT 'Regular',
            registration_date TEXT DEFAULT CURRENT_TIMESTAMP,
            created_by TEXT,
            customer_user_id INTEGER
                REFERENCES users(id) ON DELETE SET NULL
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
        "gender": "TEXT DEFAULT 'Unspecified'",
        "phone": "TEXT DEFAULT ''",
        "email": "TEXT DEFAULT ''",
        "address": "TEXT DEFAULT ''",
        "status": "TEXT DEFAULT 'Active'",
        "customer_type": "TEXT DEFAULT 'Regular'",
        "registration_date": "TEXT",
        "created_by": "TEXT",
        "customer_user_id": "INTEGER REFERENCES users(id) ON DELETE SET NULL"
    }

    for column, definition in required_columns.items():
        if column not in columns:
            conn.execute(
                f"ALTER TABLE customers ADD COLUMN {column} {definition}"
            )

    conn.execute("""
        UPDATE customers
        SET gender = 'Unspecified'
        WHERE gender IS NULL OR TRIM(gender) = ''
    """)

    conn.execute("""
        UPDATE customers
        SET gender = 'Unspecified'
        WHERE customer_user_id IS NOT NULL
          AND gender = 'Male'
          AND COALESCE(TRIM(phone), '') = ''
          AND COALESCE(TRIM(email), '') = ''
          AND COALESCE(TRIM(address), '') = ''
          AND status = 'Active'
          AND customer_type = 'Regular'
          AND COALESCE(TRIM(created_by), '') = ''
          AND EXISTS (
              SELECT 1 FROM users u
              WHERE u.id = customers.customer_user_id
                AND u.role = 'Customer'
                AND TRIM(COALESCE(u.full_name, '')) =
                    TRIM(COALESCE(customers.first_name, '') || ' ' ||
                         COALESCE(customers.last_name, ''))
          )
    """)

    conn.execute("""
        CREATE TRIGGER IF NOT EXISTS prevent_customer_gender_update
        BEFORE UPDATE OF gender ON customers
        WHEN OLD.gender IS NOT NEW.gender
        BEGIN
            SELECT RAISE(ABORT, 'Gender cannot be changed after record creation');
        END
    """)

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        unique_customer_user_id
        ON customers(customer_user_id)
        WHERE customer_user_id IS NOT NULL
    """)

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


def create_customer_update_requests_table():
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS customer_update_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER NOT NULL
                REFERENCES customers(id) ON DELETE CASCADE,
            requested_by_user_id INTEGER NOT NULL
                REFERENCES users(id) ON DELETE CASCADE,
            requested_changes TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending'
                CHECK (status IN ('Pending', 'Approved', 'Rejected')),
            manager_notes TEXT NOT NULL DEFAULT '',
            reviewed_by_user_id INTEGER
                REFERENCES users(id) ON DELETE SET NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            reviewed_at TEXT
        )
    """)
    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        one_pending_request_per_customer
        ON customer_update_requests(customer_id)
        WHERE status = 'Pending'
    """)
    conn.commit()
    conn.close()


# ==================================================
# INITIALIZE DATABASE
# ==================================================

def init_db():
    create_users_table()
    create_customers_table()
    migrate_customers_table()
    create_customer_update_requests_table()

    print("Database initialized successfully.")
    print("Database location:", DB_FILE)


# ==================================================
# REGISTER USER
# ==================================================

def _register_customer_account(
    full_name, username, email, phone, password, gender
):
    if not full_name.strip() or not username.strip() or not password:
        return False, "Please fill in all required fields."

    if gender not in ("Male", "Female"):
        return False, "Please select a valid gender."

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
        conn.execute("BEGIN IMMEDIATE")
        conn.execute("""
            INSERT INTO users (
                full_name, username, email, phone,
                password, role, status
            )
            VALUES (?, ?, ?, ?, ?, 'Customer', 'Active')
        """, (
            full_name.strip(),
            username.strip(),
            email.strip() or None,
            phone.strip() or None,
            hash_password(password)
        ))

        user_id = conn.execute(
            "SELECT last_insert_rowid()"
        ).fetchone()[0]

        name_parts = full_name.strip().split(maxsplit=1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""
        customer_cursor = conn.execute("""
            INSERT INTO customers (
                first_name, last_name, gender, created_by, customer_user_id
            )
            VALUES (?, ?, ?, 'Customer signup', ?)
        """, (first_name, last_name, gender, user_id))
        customer_id = f"C{customer_cursor.lastrowid:03d}"
        conn.execute(
            "UPDATE customers SET customer_id = ? WHERE id = ?",
            (customer_id, customer_cursor.lastrowid)
        )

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


def register_user(
    full_name="", username="", email="", phone="", password="", gender=""
):
    return _register_customer_account(
        full_name, username, email, phone, password, gender
    )


def has_manager_account():
    conn = get_connection()
    try:
        return conn.execute("""
            SELECT 1 FROM users
            WHERE role = 'Manager'
            LIMIT 1
        """).fetchone() is not None
    finally:
        conn.close()


def register_manager(
    full_name, username, password, authorized_manager_id=None
):
    full_name = full_name.strip()
    username = username.strip()
    if not full_name or not username or not password:
        return False, "Please fill in all required fields."
    if len(password) < 6:
        return False, "Password must contain at least 6 characters."

    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        manager_exists = conn.execute("""
            SELECT 1 FROM users
            WHERE role = 'Manager'
            LIMIT 1
        """).fetchone() is not None

        if manager_exists:
            authorized_manager = conn.execute("""
                SELECT 1 FROM users
                WHERE id = ? AND role = 'Manager' AND status = 'Active'
            """, (authorized_manager_id,)).fetchone()
            if not authorized_manager:
                conn.rollback()
                return False, "An active manager must create this account."
        elif authorized_manager_id is not None:
            conn.rollback()
            return False, "Create the first manager account during setup."

        conn.execute("""
            INSERT INTO users (full_name, username, password, role, status)
            VALUES (?, ?, ?, 'Manager', 'Active')
        """, (full_name, username, hash_password(password)))
        conn.commit()
        return True, "Manager account created successfully."
    except sqlite3.IntegrityError as error:
        conn.rollback()
        if "username" in str(error).lower():
            return False, "Username already exists."
        return False, f"Could not create the manager account: {error}"
    finally:
        conn.close()


# ==================================================
# LOGIN
# ==================================================

def authenticate_user(username, password, expected_role=None):
    conn = get_connection()

    user = conn.execute("""
        SELECT * FROM users
        WHERE username = ?
    """, (username.strip(),)).fetchone()

    conn.close()

    if not user:
        return None

    if expected_role and user["role"] != expected_role:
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
    gender = data.get("gender", "")

    if gender not in ("Male", "Female"):
        return False, "Please select a valid gender."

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
            gender,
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


def get_customer_record_for_user(user_id):
    conn = get_connection()
    try:
        row = conn.execute("""
            SELECT c.*
            FROM customers c
            JOIN users u ON u.id = c.customer_user_id
            WHERE u.id = ? AND u.role = 'Customer' AND u.status = 'Active'
        """, (user_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def get_pending_customer_update(user_id):
    conn = get_connection()
    try:
        row = conn.execute("""
            SELECT r.id, r.requested_changes, r.created_at, c.customer_id
            FROM customer_update_requests r
            JOIN customers c ON c.id = r.customer_id
            WHERE r.requested_by_user_id = ? AND r.status = 'Pending'
        """, (user_id,)).fetchone()
        if not row:
            return None
        request = dict(row)
        request["requested_changes"] = json.loads(
            request["requested_changes"]
        )
        return request
    finally:
        conn.close()


def get_latest_customer_update_request(user_id):
    conn = get_connection()
    try:
        row = conn.execute("""
            SELECT r.id, r.status, r.manager_notes, r.created_at,
                   r.reviewed_at, c.customer_id
            FROM customer_update_requests r
            JOIN customers c ON c.id = r.customer_id
            WHERE r.requested_by_user_id = ?
            ORDER BY r.id DESC
            LIMIT 1
        """, (user_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def create_customer_update_request(user_id, changes):
    allowed_fields = {
        "first_name", "last_name", "phone", "email", "address"
    }
    if not isinstance(changes, dict) or not changes:
        return False, "Enter the customer record changes to request."
    if set(changes) - allowed_fields:
        return False, "The request contains unsupported fields."

    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        user = conn.execute("""
            SELECT id FROM users
            WHERE id = ? AND role = 'Customer' AND status = 'Active'
        """, (user_id,)).fetchone()
        if not user:
            conn.rollback()
            return False, "Customer account not found or inactive."

        customer = conn.execute("""
            SELECT * FROM customers WHERE customer_user_id = ?
        """, (user_id,)).fetchone()
        if not customer:
            conn.rollback()
            return False, "No customer record is linked to this account."

        if conn.execute("""
            SELECT 1 FROM customer_update_requests
            WHERE customer_id = ? AND status = 'Pending'
        """, (customer["id"],)).fetchone():
            conn.rollback()
            return False, "You already have an update request awaiting review."

        merged = {
            field: str(customer[field] or "")
            for field in allowed_fields
        }
        merged.update({
            key: str(value or "").strip()
            for key, value in changes.items()
        })
        normalized, error = _normalize_customer_request(merged)
        if error:
            conn.rollback()
            return False, error

        conn.execute("""
            INSERT INTO customer_update_requests (
                customer_id, requested_by_user_id, requested_changes
            )
            VALUES (?, ?, ?)
        """, (
            customer["id"], user_id,
            json.dumps(normalized, ensure_ascii=False)
        ))
        conn.commit()
        return True, "Your update request was sent to the manager."
    except sqlite3.IntegrityError as error:
        conn.rollback()
        return False, f"Could not submit the update request: {error}"
    finally:
        conn.close()


def _normalize_customer_request(changes):
    first_name = str(changes.get("first_name", "")).strip()
    last_name = str(changes.get("last_name", "")).strip()
    phone = str(changes.get("phone", "")).strip()
    email = str(changes.get("email", "")).strip()
    address = str(changes.get("address", "")).strip()

    if not first_name or not last_name or not phone:
        return None, "First name, last name, and phone are required."

    normalized_phone = validate_phone(phone)
    if not normalized_phone:
        return None, "Please enter a valid phone number."

    normalized_email = verify_email(email) if email else ""
    if normalized_email is False:
        return None, "Please enter a valid email address."

    return {
        "first_name": first_name,
        "last_name": last_name,
        "phone": normalized_phone,
        "email": normalized_email,
        "address": address,
    }, None


def get_pending_customer_update_requests():
    conn = get_connection()
    try:
        rows = conn.execute("""
            SELECT r.id, r.requested_changes, r.created_at,
                   c.id AS customer_row_id, c.customer_id,
                   c.first_name, c.last_name,
                   u.id AS user_id, u.username, u.full_name
            FROM customer_update_requests r
            JOIN customers c ON c.id = r.customer_id
            JOIN users u ON u.id = r.requested_by_user_id
            WHERE r.status = 'Pending'
            ORDER BY r.created_at, r.id
        """).fetchall()
        requests = []
        for row in rows:
            request = dict(row)
            request["requested_changes"] = json.loads(
                request["requested_changes"]
            )
            requests.append(request)
        return requests
    finally:
        conn.close()


def review_customer_update_request(request_id, approve=False, manager_notes=""):
    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        request = conn.execute("""
            SELECT r.*, c.id AS customer_row_id
            FROM customer_update_requests r
            JOIN customers c ON c.id = r.customer_id
            WHERE r.id = ? AND r.status = 'Pending'
        """, (request_id,)).fetchone()
        if not request:
            conn.rollback()
            return False, "Pending update request not found."

        if approve:
            changes, error = _normalize_customer_request(
                json.loads(request["requested_changes"])
            )
            if error:
                conn.rollback()
                return False, error
            if conn.execute("""
                SELECT 1 FROM customers
                WHERE phone = ? AND id != ?
            """, (changes["phone"], request["customer_row_id"])).fetchone():
                conn.rollback()
                return False, "That phone number is already assigned."
            if changes["email"] and conn.execute("""
                SELECT 1 FROM customers
                WHERE LOWER(TRIM(email)) = ? AND id != ?
            """, (changes["email"].lower(), request["customer_row_id"])).fetchone():
                conn.rollback()
                return False, "That email address is already assigned."
            conn.execute("""
                UPDATE customers
                SET first_name = ?, last_name = ?,
                    phone = ?, email = ?, address = ?
                WHERE id = ?
            """, (
                changes["first_name"], changes["last_name"],
                changes["phone"], changes["email"],
                changes["address"], request["customer_row_id"]
            ))
            status = "Approved"
            message = "Update request approved."
        else:
            status = "Rejected"
            message = "Update request rejected."

        conn.execute("""
            UPDATE customer_update_requests
            SET status = ?, manager_notes = ?,
                reviewed_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (
            status, str(manager_notes or "").strip(), request_id
        ))
        conn.commit()
        return True, message
    except (sqlite3.IntegrityError, ValueError, TypeError) as error:
        conn.rollback()
        return False, f"Could not review the update request: {error}"
    finally:
        conn.close()


def get_unlinked_customer_accounts():
    conn = get_connection()
    try:
        customers = conn.execute("""
            SELECT c.id, c.customer_id, c.first_name, c.last_name
            FROM customers c
            WHERE c.customer_user_id IS NULL
            ORDER BY c.id
        """).fetchall()
        users = conn.execute("""
            SELECT u.id, u.username, u.full_name
            FROM users u
            LEFT JOIN customers c ON c.customer_user_id = u.id
            WHERE u.role = 'Customer' AND u.status = 'Active'
              AND c.id IS NULL
            ORDER BY u.id
        """).fetchall()
        return [dict(row) for row in customers], [dict(row) for row in users]
    finally:
        conn.close()


def link_customer_account(customer_row_id, customer_user_id):
    conn = get_connection()
    try:
        conn.execute("BEGIN IMMEDIATE")
        user = conn.execute("""
            SELECT 1 FROM users
            WHERE id = ? AND role = 'Customer' AND status = 'Active'
        """, (customer_user_id,)).fetchone()
        customer = conn.execute("""
            SELECT customer_user_id FROM customers WHERE id = ?
        """, (customer_row_id,)).fetchone()
        if not user or not customer:
            conn.rollback()
            return False, "Customer account or record not found."
        if customer["customer_user_id"] is not None:
            conn.rollback()
            return False, "This customer record is already linked."
        if conn.execute("""
            SELECT 1 FROM customers WHERE customer_user_id = ?
        """, (customer_user_id,)).fetchone():
            conn.rollback()
            return False, "This account is already linked to a customer record."
        conn.execute("""
            UPDATE customers SET customer_user_id = ?
            WHERE id = ?
        """, (customer_user_id, customer_row_id))
        conn.commit()
        return True, "Customer account linked successfully."
    except sqlite3.IntegrityError as error:
        conn.rollback()
        return False, f"Could not link the customer account: {error}"
    finally:
        conn.close()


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

        current = conn.execute("""
            SELECT id, gender FROM customers WHERE customer_id = ?
        """, (customer_id,)).fetchone()
        if not current:
            conn.rollback()
            return False, "Customer not found."
        if "gender" in data and data["gender"] != current["gender"]:
            conn.rollback()
            return False, "Gender cannot be changed after record creation."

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
                phone = ?,
                email = ?,
                address = ?,
                status = ?,
                customer_type = ?
            WHERE customer_id = ?
        """, (
            data.get("first_name", "").strip(),
            data.get("last_name", "").strip(),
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
