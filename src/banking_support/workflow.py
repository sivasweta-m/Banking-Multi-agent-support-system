"""LangGraph orchestration for the banking support agents."""
from __future__ import annotations

from typing import TypedDict

from langgraph.graph import END, StateGraph

from .agents import (
    classifier_agent,
    negative_feedback_handler,
    positive_feedback_handler,
    query_handler_agent,
)


class BankingState(TypedDict, total=False):
    user_message: str
    customer_name: str
    classification: str
    ticket_number: int | None
    status: str
    response: str


def classifier_node(state: BankingState) -> dict:
    return {"classification": classifier_agent(state["user_message"])}


def positive_node(state: BankingState) -> dict:
    return {
        "response": positive_feedback_handler(
            state["user_message"], state["customer_name"]
        )
    }


def negative_node(state: BankingState) -> dict:
    result = negative_feedback_handler(
        state["user_message"], state["customer_name"]
    )
    return {
        "ticket_number": result["ticket_number"],
        "status": result["status"],
        "response": result["response"],
    }


def query_node(state: BankingState) -> dict:
    result = query_handler_agent(state["user_message"])
    return {
        "ticket_number": result["ticket_number"],
        "status": result["status"],
        "response": result["response"],
    }


def route_after_classification(state: BankingState) -> str:
    classification = state["classification"]
    if classification == "Positive Feedback":
        return "positive"
    if classification == "Negative Feedback":
        return "negative"
    return "query"


def build_workflow():
    graph = StateGraph(BankingState)
    graph.add_node("classifier", classifier_node)
    graph.add_node("positive", positive_node)
    graph.add_node("negative", negative_node)
    graph.add_node("query", query_node)
    graph.set_entry_point("classifier")
    graph.add_conditional_edges(
        "classifier",
        route_after_classification,
        {
            "positive": "positive",
            "negative": "negative",
            "query": "query",
        },
    )
    graph.add_edge("positive", END)
    graph.add_edge("negative", END)
    graph.add_edge("query", END)
    return graph.compile()


banking_agent = build_workflow()
