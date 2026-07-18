"""Service that invokes the compiled LangGraph support agent."""

from support_system import support_agent


class SupportService:
    def ask(self, customer_id: str, user_input: str) -> dict:
        result = support_agent.invoke(
            {
                "customer_id": customer_id,
                "user_input": user_input,
                "intent": "",
                "retrieved_context": "",
                "agent_response": "",
                "ticket_details": {},
            }
        )
        return {
            "title": "Support Agent",
            "items": {
                "Intent": result.get("intent", ""),
                "Reply": result.get("agent_response", "(no response)"),
            },
        }
