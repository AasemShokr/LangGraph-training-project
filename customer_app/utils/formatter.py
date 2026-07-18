"""Rich formatter for customer-facing output."""

from rich.console import Console
from rich.panel import Panel

console = Console()


class Formatter:
    @staticmethod
    def display(data: dict) -> None:
        title = data.get("title", "Response")
        items = data.get("items", {})
        lines = [f"[bold]{key}:[/bold] {value}" for key, value in items.items()]
        body = "\n\n".join(lines) if lines else "(empty)"
        console.print(Panel(body, title=title, border_style="cyan", expand=False))
        console.print()

    @staticmethod
    def banner(session_id: str) -> None:
        console.print(
            Panel(
                "[bold]Customer Support Agent[/bold]\n\n"
                "Ask about [cyan]refund[/cyan], [cyan]shipping[/cyan], "
                "or [cyan]warranty[/cyan] policies.\n"
                "Describe a problem with words like complaint / broken / issue "
                "to open a ticket.\n"
                "Type [yellow]exit[/yellow] or [yellow]quit[/yellow] to leave.\n\n"
                f"Session: [bold]{session_id}[/bold]",
                title="Welcome",
                border_style="green",
            )
        )
        console.print()
