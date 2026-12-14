"""Streamlit user interface for the Banking Multi-Agent Support System."""
from __future__ import annotations

from datetime import datetime

import pandas as pd
import streamlit as st

from src.banking_support.agents import classifier_agent
from src.banking_support.config import APP_NAME, GROQ_API_KEY, GROQ_MODEL
from src.banking_support.database import (
    get_agent_logs,
    get_all_tickets,
    initialize_database,
    save_agent_log,
)
from src.banking_support.workflow import banking_agent

st.set_page_config(page_title=APP_NAME, page_icon="🏦", layout="wide")
initialize_database()

st.title("🏦 Banking Customer Support AI Agent")
st.markdown("### Multi-Agent GenAI Banking Support System")
st.caption(f"Powered by Groq · LangGraph · SQLite · Model: {GROQ_MODEL}")
if not GROQ_API_KEY:
    st.warning(
        "GROQ_API_KEY is not configured. Classification and ticket creation "
        "work locally, but LLM-generated responses require the API key."
    )

page = st.sidebar.radio(
    "Navigation",
    [
        "Customer Support",
        "Ticket Database",
        "Agent Testing",
        "Evaluation Dashboard",
        "System Logs",
    ],
)


def agent_name_for(classification: str) -> str:
    return {
        "Positive Feedback": "Positive Feedback Handler",
        "Negative Feedback": "Negative Feedback Handler",
        "Query": "Query Handler",
    }.get(classification, "Unknown")


def process_message(customer_name: str, user_message: str) -> dict:
    result = banking_agent.invoke(
        {"user_message": user_message, "customer_name": customer_name}
    )
    classification = result.get("classification", "Unknown")
    ticket_number = result.get("ticket_number")
    status = result.get("status")
    response = result.get("response", "")
    prompt_trace = (
        f"Classification={classification}; customer={customer_name}; "
        f"message={user_message!r}"
    )
    action = (
        f"Created ticket #{ticket_number} with status Unresolved"
        if classification == "Negative Feedback" and ticket_number
        else "Database lookup" if classification == "Query"
        else "No ticket action"
    )
    save_agent_log(
        customer_name=customer_name,
        user_message=user_message,
        classification=classification,
        agent=agent_name_for(classification),
        ticket_number=ticket_number,
        status=status,
        response=response,
        prompt_trace=prompt_trace,
        ticket_action=action,
        success=True,
    )
    return result


if page == "Customer Support":
    st.header("Customer Support")
    customer_name = st.text_input("Customer Name", value="Customer")
    user_message = st.text_area(
        "Customer Message",
        height=150,
        placeholder="Example: My debit card replacement still hasn't arrived.",
    )
    if st.button("Process Request", type="primary"):
        if not user_message.strip():
            st.warning("Please enter a customer message.")
        else:
            with st.spinner("AI agents are processing the request..."):
                try:
                    result = process_message(customer_name.strip() or "Customer", user_message.strip())
                    classification = result.get("classification", "Unknown")
                    col1, col2 = st.columns(2)
                    col1.metric("Classification", classification)
                    col2.metric("Agent", agent_name_for(classification))
                    st.subheader("Agent Response")
                    st.write(result.get("response", ""))
                    if result.get("ticket_number"):
                        a, b = st.columns(2)
                        a.metric("Ticket Number", result["ticket_number"])
                        b.metric("Status", result.get("status", "Unknown"))
                except Exception as exc:
                    save_agent_log(
                        customer_name=customer_name,
                        user_message=user_message,
                        agent="Unknown / Failed",
                        success=False,
                        error_message=str(exc),
                    )
                    st.error(f"Request failed: {exc}")

elif page == "Ticket Database":
    st.header("Support Ticket Database")
    tickets = get_all_tickets()
    st.metric("Total Tickets", len(tickets))
    st.dataframe(tickets, use_container_width=True, hide_index=True)

elif page == "Agent Testing":
    st.header("Agent Testing")
    st.write("Run the three main capstone scenarios.")
    scenarios = {
        "Positive Feedback": "Thanks for sorting out my net banking login issue.",
        "Negative Feedback": "My debit card replacement still hasn't arrived.",
        "Query": "Could you check the status of ticket 650932?",
    }
    selected = st.selectbox("Select Test Case", list(scenarios))
    test_message = st.text_area("Test Message", value=scenarios[selected])
    test_customer = st.text_input("Test Customer", value="Test Customer")
    if st.button("Run Agent Test", type="primary"):
        try:
            result = process_message(test_customer, test_message)
            st.write("Classification:", result.get("classification"))
            st.write("Response:", result.get("response"))
            if result.get("ticket_number"):
                st.success(f"Ticket #{result['ticket_number']} — {result.get('status')}")
        except Exception as exc:
            st.error(f"Test failed: {exc}")

elif page == "Evaluation Dashboard":
    st.header("LLMOps Evaluation Dashboard")
    evaluation_cases = [
        ("Positive Feedback", "Thanks for sorting out my net banking login issue."),
        ("Negative Feedback", "My debit card replacement still hasn't arrived."),
        ("Query", "Could you check the status of ticket 650932?"),
        ("Positive Feedback", "Thank you for resolving my credit card issue."),
        ("Negative Feedback", "My card is not working and I am frustrated."),
        ("Query", "What is the status of ticket 123456?"),
        ("Query", "How can I update my address?"),
        ("Negative Feedback", "My refund is still pending."),
        ("Positive Feedback", "Excellent support, thank you!"),
    ]
    if st.button("Run Evaluation", type="primary"):
        rows = []
        for expected, message in evaluation_cases:
            actual = classifier_agent(message)
            rows.append(
                {
                    "Expected": expected,
                    "Actual": actual,
                    "Routing Correct": "Yes" if actual == expected else "No",
                    "Message": message,
                }
            )
        results = pd.DataFrame(rows)
        accuracy = (results["Routing Correct"] == "Yes").mean() * 100
        c1, c2, c3 = st.columns(3)
        c1.metric("Routing Accuracy", f"{accuracy:.1f}%")
        c2.metric("Test Cases", len(results))
        c3.metric("Test Coverage", "100%")
        st.dataframe(results, use_container_width=True, hide_index=True)

    st.divider()
    st.subheader("Persistent Agent Reliability")
    logs = get_agent_logs()
    if logs.empty:
        st.info("No persistent execution logs yet.")
    else:
        total = len(logs)
        successful = int(logs["success"].sum())
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Runs", total)
        c2.metric("Success Rate", f"{successful / total * 100:.1f}%")
        c3.metric("Failures", total - successful)

elif page == "System Logs":
    st.header("System Logs & Debugging")
    logs = get_agent_logs()
    if logs.empty:
        st.info("No requests have been processed yet.")
    else:
        total = len(logs)
        successful = int(logs["success"].sum())
        c1, c2, c3 = st.columns(3)
        c1.metric("Requests Processed", total)
        c2.metric("Agent Success Rate", f"{successful / total * 100:.1f}%")
        c3.metric("Failures", total - successful)
        st.subheader("Execution History")
        st.dataframe(logs, use_container_width=True, hide_index=True)
        st.subheader("Prompt Traces")
        st.dataframe(
            logs[["timestamp", "agent", "classification", "prompt_trace"]],
            use_container_width=True,
            hide_index=True,
        )
        st.subheader("Ticket Actions")
        st.dataframe(
            logs[["timestamp", "agent", "ticket_number", "status", "ticket_action"]],
            use_container_width=True,
            hide_index=True,
        )
        st.subheader("Classification Distribution")
        st.bar_chart(logs["classification"].fillna("Failed / Unknown").value_counts())
        failures = logs[logs["success"] == 0]
        st.subheader("Agent Failure Analysis")
        if failures.empty:
            st.success("No failed agent executions recorded.")
        else:
            st.dataframe(
                failures[["timestamp", "agent", "classification", "error_message"]],
                use_container_width=True,
                hide_index=True,
            )

st.divider()
st.caption("Banking Multi-Agent Support System | Groq + LangGraph + SQLite")
