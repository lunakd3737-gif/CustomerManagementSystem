
from database import init_db


def main():
    init_db()

    from pages.manager_auth import create_manager_auth_app

    app = create_manager_auth_app()
    app.mainloop()


if __name__ == "__main__":
    main()
