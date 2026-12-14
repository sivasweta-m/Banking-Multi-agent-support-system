from src.banking_support.agents import classifier_agent, extract_ticket_number


def test_positive_feedback():
    assert classifier_agent("Thanks for sorting out my login issue.") == "Positive Feedback"


def test_negative_feedback():
    assert classifier_agent("My debit card replacement still hasn't arrived.") == "Negative Feedback"


def test_generic_query():
    assert classifier_agent("How can I update my address?") == "Query"


def test_positive_wins_for_resolved_issue():
    assert classifier_agent("Thank you for resolving my card issue.") == "Positive Feedback"


def test_extract_ticket_number():
    assert extract_ticket_number("Please check ticket 650932") == 650932
    assert extract_ticket_number("Please check my ticket") is None
