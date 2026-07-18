"""Reply to a ticket command."""

from admin_app.services.ticket_service import TicketService
from admin_app.utils.formatter import Formatter


class ReplyCommand:
    def execute(self, args: list[str] | None = None) -> None:
        ticket_id = input("Ticket ID (8 characters): ").strip()
        if len(ticket_id) != 8:
            Formatter.display(
                {
                    "title": "Error",
                    "items": {"Message": "Ticket ID must be exactly 8 characters."},
                }
            )
            return

        reply_text = input("Your reply: ").strip()
        if not reply_text:
            Formatter.display(
                {
                    "title": "Error",
                    "items": {"Message": "Reply text cannot be empty."},
                }
            )
            return

        updated = TicketService().reply(ticket_id, reply_text)
        if updated is None:
            Formatter.display(
                {
                    "title": "Not Found",
                    "items": {"Message": f"No ticket with ID {ticket_id}."},
                }
            )
            return

        Formatter.display(
            {
                "title": "Ticket Resolved",
                "items": {
                    "Ticket ID": updated["ticket_id"],
                    "Status": updated["status"],
                    "Admin Reply": updated["admin_reply"],
                },
            }
        )
