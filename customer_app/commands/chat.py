"""Chat command for the customer CLI."""

from customer_app.services.support_service import SupportService
from customer_app.utils.formatter import Formatter


class ChatCommand:
    def execute(self, customer_id: str, user_input: str) -> None:
        service = SupportService()
        response = service.ask(customer_id, user_input)
        Formatter.display(response)
