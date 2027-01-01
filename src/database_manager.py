
import duckdb

from config import RISK_DATABASE


def get_connection():
    """
    Create a connection to the RiskGuard database.
    """

    RISK_DATABASE.parent.mkdir(parents=True, exist_ok=True)

    connection = duckdb.connect(str(RISK_DATABASE))

    return connection


def save_transactions(df):
    """
    Save analyzed transactions into DuckDB.
    """

    connection = get_connection()

    try:
        connection.register("transaction_data", df)

        connection.execute("""
            CREATE OR REPLACE TABLE transactions AS
            SELECT * FROM transaction_data
        """)

        print("Transactions saved successfully!")

    finally:
        connection.close()


def fetch_transactions(limit=100):
    """
    Retrieve transactions from the database.
    """

    connection = get_connection()

    try:
        result = connection.execute(
            "SELECT * FROM transactions LIMIT ?",
            [limit]
        ).df()

        return result

    finally:
        connection.close()
