"""LangGraph support agent: classify → RAG answer or ticket creation."""

from __future__ import annotations

import uuid
from typing import TypedDict

import ollama
from langgraph.graph import END, StateGraph

from support_system.config import CHAT_MODEL, CHAT_TEMPERATURE, TOP_K
from support_system import db
from support_system.embedding import cosine_similarity, embed_text


# Shared ticket view for CLIs that import TICKET_DB-style helpers.
# Actual persistence lives in SQLite; this list is refreshed on demand.
TICKET_DB: list[dict] = []


class SupportState(TypedDict):
    customer_id: str
    user_input: str
    intent: str
    retrieved_context: str
    agent_response: str
    ticket_details: dict


DISTRESS_WORDS = (
    "complaint",
    "broken",
    "issue",
    "bad",
    "scam",
    "angry",
    "terrible",
    "problem",
    "defective",
    "frustrated",
)

# Explicit asks to open a ticket must always route to ticket creation.
TICKET_PHRASES = (
    "create a ticket",
    "create ticket",
    "open a ticket",
    "open ticket",
    "file a ticket",
    "file ticket",
    "make a ticket",
    "make ticket",
    "submit a ticket",
    "submit ticket",
    "raise a ticket",
    "raise ticket",
    "start a ticket",
    "new ticket",
    "support ticket",
    "i want a ticket",
    "i need a ticket",
    "please ticket",
)


def _wants_ticket(text: str) -> bool:
    """Return True if the user is asking to file a ticket or expressing a complaint."""
    if "ticket" in text and any(
        verb in text
        for verb in ("create", "open", "file", "make", "submit", "raise", "start", "want", "need")
    ):
        return True
    if any(phrase in text for phrase in TICKET_PHRASES):
        return True
    if any(word in text for word in DISTRESS_WORDS):
        return True
    return False


def refresh_ticket_db() -> list[dict]:
    """Reload TICKET_DB from SQLite and return it."""
    TICKET_DB.clear()
    TICKET_DB.extend(db.list_tickets())
    return TICKET_DB


def list_open_tickets() -> list[dict]:
    """Return all tickets with status Open."""
    return db.list_tickets(status="Open")


def reply_to_ticket(ticket_id: str, reply: str) -> dict | None:
    """Resolve a ticket with an admin reply."""
    updated = db.reply_to_ticket(ticket_id, reply)
    refresh_ticket_db()
    return updated


def intent_classifier_node(state: SupportState) -> dict:
    text = state["user_input"].strip().lower()
    if text in ("exit", "quit"):
        return {
            "intent": "complete",
            "agent_response": "Thanks for contacting support. Goodbye!",
        }
    if _wants_ticket(text):
        return {"intent": "complaint"}
    return {"intent": "query"}


def rag_retriever_node(state: SupportState) -> dict:
    chunks = db.fetch_all_chunks()
    if not chunks:
        return {
            "retrieved_context": (
                "No knowledge base entries found. "
                "Run: python ingest.py --clear"
            )
        }

    try:
        query_vector = embed_text(state["user_input"])
    except Exception as exc:
        return {
            "retrieved_context": (
                f"Could not embed the question ({exc}). "
                "Make sure Ollama is running and embeddinggemma is pulled."
            )
        }

    scored = []
    for chunk in chunks:
        score = cosine_similarity(query_vector, chunk["embedding"])
        scored.append((score, chunk))
    scored.sort(key=lambda item: item[0], reverse=True)

    top = scored[:TOP_K]
    if not top or top[0][0] <= 0:
        return {"retrieved_context": "No relevant policy passages were found."}

    parts = []
    for score, chunk in top:
        parts.append(
            f"[source: {chunk['source_file']} | score: {score:.3f}]\n{chunk['content']}"
        )
    return {"retrieved_context": "\n\n".join(parts)}


def normal_responder_node(state: SupportState) -> dict:
    system_instruction = (
        "You are a warm, direct customer support agent. "
        "Answer using only the provided policy context. "
        "If the context is missing or unhelpful, say so clearly and suggest next steps."
    )
    user_prompt = (
        f"Policy context:\n{state['retrieved_context']}\n\n"
        f"Customer question:\n{state['user_input']}"
    )

    response = ollama.chat(
        model=CHAT_MODEL,
        messages=[
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": user_prompt},
        ],
        options={"temperature": CHAT_TEMPERATURE},
    )
    answer = response["message"]["content"]

    return {"agent_response": answer}


def ticket_creator_node(state: SupportState) -> dict:
    ticket_id = uuid.uuid4().hex[:8]
    payload = db.create_ticket(
        ticket_id=ticket_id,
        customer_id=state["customer_id"],
        complaint_text=state["user_input"],
    )
    refresh_ticket_db()
    notice = (
        f"I've filed a support ticket for you.\n"
        f"Ticket ID: {ticket_id}\n"
        f"Status: Open\n"
        f"A support specialist will review your complaint soon."
    )
    return {
        "ticket_details": payload,
        "agent_response": notice,
    }


def route_by_intent(state: SupportState) -> str:
    intent = state.get("intent", "query")
    if intent == "complaint":
        return "ticket"
    if intent == "complete":
        return "done"
    return "retrieve"


def build_support_agent():
    """Compile the LangGraph support agent."""
    db.init_schema()
    refresh_ticket_db()

    builder = StateGraph(SupportState)
    builder.add_node("classifier", intent_classifier_node)
    builder.add_node("retriever", rag_retriever_node)
    builder.add_node("responder", normal_responder_node)
    builder.add_node("ticket", ticket_creator_node)

    builder.set_entry_point("classifier")
    builder.add_conditional_edges(
        "classifier",
        route_by_intent,
        {
            "retrieve": "retriever",
            "ticket": "ticket",
            "done": END,
        },
    )
    builder.add_edge("retriever", "responder")
    builder.add_edge("responder", END)
    builder.add_edge("ticket", END)

    return builder.compile()


support_agent = build_support_agent()
