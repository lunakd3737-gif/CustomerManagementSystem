
from database import init_db
from pages.welcome import WelcomeApp


def main():
    init_db()

    app = WelcomeApp()
    app.mainloop()


if __name__ == "__main__":
    main()
