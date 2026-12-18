"""Start the program.

    python main.py
"""

import sys


def main():
    try:
        import pygame  # noqa: F401
    except ImportError:
        print("This project needs pygame.")
        print("Install it with:  pip install -r requirements.txt")
        return 1

    from game import App

    App().run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
