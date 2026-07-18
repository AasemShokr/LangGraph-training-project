"""Exit the admin workspace."""


class ExitCommand:
    def execute(self, args: list[str] | None = None) -> bool:
        """Return True to signal the main loop should stop."""
        print("Exiting admin workspace.")
        return True
