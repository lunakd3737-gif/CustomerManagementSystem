from database import init_db
from pages.welcome import create_welcome_app


def main():
    init_db()
    app = create_welcome_app()
    app.mainloop()


if __name__ == "__main__":
    main()
