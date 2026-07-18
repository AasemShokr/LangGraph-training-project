"""Ticket operations backed by the shared SQLite database."""

from support_system import list_open_tickets, reply_to_ticket
from support_system.db import list_tickets


class TicketService:
    def view_open(self) -> list[dict]:
        return list_open_tickets()

    def view_all(self) -> list[dict]:
        return list_tickets()

    def reply(self, ticket_id: str, reply_text: str) -> dict | None:
        return reply_to_ticket(ticket_id, reply_text)
