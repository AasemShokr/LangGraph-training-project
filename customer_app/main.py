"""Customer CLI: interactive chat with the LangGraph support agent."""

from __future__ import annotations

import random
import string
import sys

from customer_app.commands.chat import ChatCommand
from customer_app.utils.formatter import Formatter


def make_session_id() -> str:
    suffix = "".join(random.choices(string.digits, k=4))
    return f"CUST-{suffix}"


def main() -> None:
    session_id = make_session_id()
    chat = ChatCommand()
    Formatter.banner(session_id)

    try:
        while True:
            user_input = input("you> ")

            if not user_input:
                continue

            if user_input.lower() in ("exit", "quit"):
                # Still invoke once so the graph records intent=complete.
                chat.execute(session_id, user_input)
                break

            chat.execute(session_id, user_input)
    except KeyboardInterrupt:
        print("\nGoodbye.")
        sys.exit(0)


if __name__ == "__main__":
    main()
