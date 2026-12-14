from src.banking_support.database import (
    create_ticket,
    get_ticket,
    initialize_database,
)


def test_create_and_fetch_ticket(tmp_path, monkeypatch):
    # Isolate the SQLite database for this test.
    import src.banking_support.database as database

    test_db = tmp_path / "test_support.db"
    monkeypatch.setattr(database, "DB_PATH", test_db)
    initialize_database()
    ticket_id = create_ticket("Test Customer", "Card has not arrived")
    ticket = get_ticket(ticket_id)

    assert ticket is not None
    assert ticket["ticket_id"] == ticket_id
    assert ticket["status"] == "Unresolved"
