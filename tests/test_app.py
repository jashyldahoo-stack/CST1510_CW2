import sqlite3
from unittest.mock import MagicMock

import pandas as pd
import pytest

from app_model.ai import ask_ai
from app_model.country import Country
from app_model.records import add_record, delete_record, get_all_records, update_record
from app_model.schema import create_user_table
from app_model.users import generate_hash, is_valid_hash, login_user, register_user


@pytest.fixture
def conn():
    """A new, empty database in memory for every test. My real data is never touched."""
    conn = sqlite3.connect(":memory:")
    create_user_table(conn)
    conn.execute("CREATE TABLE records (country TEXT, cases INTEGER)")
    conn.execute("INSERT INTO records VALUES ('Mauritius', 100)")
    yield conn
    conn.close()


# passwords and login

def test_password_is_hashed():
    hashed = generate_hash("mypassword")
    assert hashed != "mypassword"
    assert is_valid_hash("mypassword", hashed)


def test_wrong_password_cannot_log_in(conn):
    register_user(conn, "jashyl", "mypassword")
    ok, message = login_user(conn, "jashyl", "wrongpassword")
    assert not ok


def test_short_password_is_rejected(conn):
    ok, message = register_user(conn, "jashyl", "123")
    assert not ok


def test_long_password_is_rejected(conn):
    ok, message = register_user(conn, "jashyl", "a" * 80)
    assert not ok


def test_username_cannot_be_taken_twice(conn):
    register_user(conn, "jashyl", "mypassword")
    ok, message = register_user(conn, "jashyl", "otherpassword")
    assert not ok


# database

def test_add_record(conn):
    add_record(conn, {"country": "France", "cases": 50})
    assert "France" in list(get_all_records(conn)["country"])


def test_update_record(conn):
    update_record(conn, 1, "cases", 999)
    assert get_all_records(conn)["cases"][0] == 999


def test_delete_record(conn):
    delete_record(conn, 1)
    assert get_all_records(conn).empty


def test_bad_column_name_is_blocked(conn):
    with pytest.raises(ValueError):
        update_record(conn, 1, "cases = 0; --", 5)


# class

def test_death_rate():
    assert Country("Test", 1000, 20).death_rate() == 2.0


def test_death_rate_with_no_cases():
    assert Country("Test", 0, 0).death_rate() == 0


# AI, with a fake client so no real request is sent

def test_ai_with_mock():
    fake = MagicMock()
    fake.chat.completions.create.return_value.choices[0].message.content = "100 cases"
    df = pd.DataFrame({"country": ["Mauritius"], "cases": [100]})
    assert ask_ai("How many cases?", df, client=fake) == "100 cases"