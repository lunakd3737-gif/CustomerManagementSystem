import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


def _with_temporary_database(test):
    original_db_file = database.DB_FILE
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            database.DB_FILE = Path(temp_dir) / "test.sqlite3"
            database.init_db()
            test()
    finally:
        database.DB_FILE = original_db_file


def test_first_manager_setup():
    def check():
        success, message = database.register_manager(
            "First Manager", "first_manager", "secret123"
        )
        assert success, message

        manager = database.authenticate_user(
            "first_manager", "secret123", expected_role="Manager"
        )
        assert manager is not None
        assert database.get_customers() == []

        success, _ = database.register_manager(
            "Unapproved Manager", "unapproved_manager", "secret123"
        )
        assert not success

    _with_temporary_database(check)


def test_only_active_manager_can_create_additional_managers():
    def check():
        success, message = database.register_manager(
            "First Manager", "first_manager", "secret123"
        )
        assert success, message
        manager = database.authenticate_user(
            "first_manager", "secret123", expected_role="Manager"
        )

        success, message = database.register_user(
            full_name="Customer User",
            username="customer_user",
            password="secret123",
            gender="Female",
        )
        assert success, message
        customer = database.authenticate_user(
            "customer_user", "secret123", expected_role="Customer"
        )

        success, _ = database.register_manager(
            "Unauthorized", "unauthorized", "secret123",
            authorized_manager_id=customer["id"]
        )
        assert not success

        success, message = database.register_manager(
            "Second Manager", "second_manager", "secret123",
            authorized_manager_id=manager["id"]
        )
        assert success, message

        database.set_user_status(manager["id"], "Inactive")
        success, _ = database.register_manager(
            "Third Manager", "third_manager", "secret123",
            authorized_manager_id=manager["id"]
        )
        assert not success

    _with_temporary_database(check)


if __name__ == "__main__":
    for test in (
        test_first_manager_setup,
        test_only_active_manager_can_create_additional_managers,
    ):
        test()
        print(f"{test.__name__}: passed")
