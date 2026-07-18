"""View open tickets command."""

from admin_app.services.ticket_service import TicketService
from admin_app.utils.formatter import Formatter


class ViewCommand:
    def execute(self, args: list[str] | None = None) -> None:
        tickets = TicketService().view_open()
        Formatter.display_tickets(tickets, title="Open Tickets")
