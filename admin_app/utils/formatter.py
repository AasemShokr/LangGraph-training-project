"""Rich formatter for the admin dashboard."""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console()


class Formatter:
    @staticmethod
    def display(data: dict) -> None:
        title = data.get("title", "Admin")
        items = data.get("items", {})
        lines = [f"[bold]{key}:[/bold] {value}" for key, value in items.items()]
        body = "\n".join(lines) if lines else "(empty)"
        console.print(Panel(body, title=title, border_style="magenta", expand=False))
        console.print()

    @staticmethod
    def display_tickets(tickets: list[dict], title: str = "Open Tickets") -> None:
        if not tickets:
            console.print(
                Panel(
                    "[yellow]No tickets found.[/yellow]",
                    title=title,
                    border_style="yellow",
                )
            )
            console.print()
            return

        table = Table(title=title, show_lines=True)
        table.add_column("Ticket ID", style="bold cyan")
        table.add_column("Customer", style="green")
        table.add_column("Status", style="bold")
        table.add_column("Complaint")
        table.add_column("Admin Reply")

        for ticket in tickets:
            table.add_row(
                ticket.get("ticket_id", ""),
                ticket.get("customer_id", ""),
                ticket.get("status", ""),
                ticket.get("complaint_text", ""),
                ticket.get("admin_reply", "None"),
            )

        console.print(table)
        console.print()

    @staticmethod
    def menu() -> None:
        console.print(
            Panel(
                "[bold]1.[/bold] View Open Tickets\n"
                "[bold]2.[/bold] Reply to Ticket\n"
                "[bold]3.[/bold] Exit Workspace",
                title="Admin Dashboard",
                border_style="blue",
            )
        )
