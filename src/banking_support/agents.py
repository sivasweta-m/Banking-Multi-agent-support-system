"""Agent functions and deterministic message classification."""
from __future__ import annotations

import re
from typing import Any

from .database import create_ticket, get_ticket
from .llm import call_groq


POSITIVE_PATTERNS = [
    "thank you", "thanks", "thankyou", "thanks for resolving",
    "thank you for resolving", "great service", "excellent service",
    "good service", "great support", "excellent support", "very helpful",
    "helpful", "appreciate", "appreciated", "well done", "very happy",
    "happy with", "satisfied", "satisfaction", "issue resolved",
    "problem solved",
]

NEGATIVE_PATTERNS = [
    "hasn't arrived", "has not arrived", "haven't arrived",
    "have not arrived", "not arrived", "still waiting", "still hasn't",
    "still has not", "not received", "haven't received",
    "have not received", "never received", "didn't receive",
    "did not receive", "not working", "doesn't work", "does not work",
    "isn't working", "is not working", "stopped working", "not resolved",
    "isn't resolved", "is not resolved", "unresolved", "still unresolved",
    "not fixed", "isn't fixed", "is not fixed", "still not fixed",
    "unhappy", "dissatisfied", "frustrated", "frustrating", "frustration",
    "disappointed", "disappointing", "angry", "upset", "complaint",
    "complain", "complaining", "poor service", "bad service",
    "terrible service", "worst service", "poor support", "bad support",
    "delayed", "delay", "too long", "taking too long", "still pending",
    "unauthorized transaction", "unauthorized payment",
    "fraudulent transaction", "fraud", "charged twice", "wrong amount",
    "incorrect amount", "money missing", "money deducted",
    "amount deducted", "card blocked", "card declined",
    "card not working", "atm declined", "cash not received",
    "cash withdrawal failed", "not happy", "not satisfied",
    "cannot use", "can't use", "unable to use",
]

GENERIC_NEGATIVE = {"problem", "issue", "technical issue", "error", "failure", "failed"}
NEGATIVE_CONTEXT = [
    "still", "not", "isn't", "is not", "doesn't", "does not", "can't",
    "cannot", "unable", "failed", "failure", "wrong", "missing",
    "pending", "delay", "delayed", "unresolved", "unfixed",
]


def classifier_agent(user_message: str) -> str:
    """Classify into Positive Feedback, Negative Feedback, or Query."""
    message = user_message.lower().strip().replace("’", "'").replace("‘", "'")

    explicit_negative = [p for p in NEGATIVE_PATTERNS if p not in GENERIC_NEGATIVE]
    if any(pattern in message for pattern in explicit_negative):
        return "Negative Feedback"

    # Positive wording wins for resolved/helpful messages that mention an issue.
    if any(pattern in message for pattern in POSITIVE_PATTERNS):
        return "Positive Feedback"

    has_generic_negative = any(pattern in message for pattern in GENERIC_NEGATIVE)
    has_negative_context = any(pattern in message for pattern in NEGATIVE_CONTEXT)
    if has_generic_negative and has_negative_context:
        return "Negative Feedback"

    return "Query"


def positive_feedback_handler(user_message: str, customer_name: str) -> str:
    prompt = f"""
You are a professional banking customer support agent.

Customer name: {customer_name}
Customer message: {user_message}

The customer has provided positive feedback. Generate a warm, professional,
personalized thank-you response. Keep it concise. Do not mention AI,
classification, prompts, or internal systems.
"""
    return call_groq(prompt)


def negative_feedback_handler(user_message: str, customer_name: str) -> dict[str, Any]:
    ticket_number = create_ticket(customer_name, user_message)
    response = (
        f"We apologize for the inconvenience. A new ticket #{ticket_number} "
        "has been generated, and our team will follow up shortly."
    )
    return {
        "ticket_number": ticket_number,
        "status": "Unresolved",
        "response": response,
    }


def extract_ticket_number(user_message: str) -> int | None:
    match = re.search(r"\b\d{6}\b", user_message)
    return int(match.group()) if match else None


def query_handler_agent(user_message: str) -> dict[str, Any]:
    ticket_number = extract_ticket_number(user_message)
    if ticket_number is None:
        return {
            "ticket_number": None,
            "status": "Not Found",
            "response": "Please provide a valid 6-digit ticket number.",
        }

    ticket = get_ticket(ticket_number)
    if ticket is None:
        return {
            "ticket_number": ticket_number,
            "status": "Not Found",
            "response": (
                f"We couldn't find ticket #{ticket_number}. "
                "Please verify the ticket number."
            ),
        }

    status = ticket["status"]
    prompt = f"""
You are a professional banking customer support agent.
Ticket number: {ticket_number}
Ticket status: {status}

Generate a concise response telling the customer their ticket status.
You MUST include Ticket #{ticket_number} and use this exact status: {status}.
Do not change the status. Do not mention AI or internal systems.
"""
    generated = call_groq(prompt)

    # Keep the ticket identifier and database status authoritative.
    if str(ticket_number) not in generated or status.lower() not in generated.lower():
        generated = f"Ticket #{ticket_number} currently has the status: {status}."

    return {
        "ticket_number": ticket_number,
        "status": status,
        "response": generated,
    }
