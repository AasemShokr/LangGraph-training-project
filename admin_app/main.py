"""Admin CLI: manage support tickets from a numbered menu."""

from __future__ import annotations

import sys

from admin_app.commands.exit import ExitCommand
from admin_app.commands.reply import ReplyCommand
from admin_app.commands.view import ViewCommand
from admin_app.utils.formatter import Formatter

COMMANDS = {
    "1": ViewCommand(),
    "2": ReplyCommand(),
    "3": ExitCommand(),
}


def main() -> None:
    try:
        while True:
            Formatter.menu()
            try:
                choice = input("Select option> ").strip()
            except EOFError:
                print()
                break

            handler = COMMANDS.get(choice)
            if handler is None:
                Formatter.display(
                    {
                        "title": "Unknown Option",
                        "items": {"Message": "Please choose 1, 2, or 3."},
                    }
                )
                continue

            result = handler.execute()
            if choice == "3" or result is True:
                break
    except KeyboardInterrupt:
        print("\nGoodbye.")
        sys.exit(0)


if __name__ == "__main__":
    main()
