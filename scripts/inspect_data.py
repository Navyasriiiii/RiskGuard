
import duckdb

from config import DATASET_PATH


def inspect_dataset():

    if not DATASET_PATH.exists():
        print("Dataset not found!")
        return

    print("Connecting to PaySim dataset using DuckDB...")

    connection = duckdb.connect()

    try:
        file_path = str(DATASET_PATH).replace("\\", "/")

        # Read CSV without loading everything into Pandas
        connection.execute(f"""
            CREATE VIEW transactions AS
            SELECT *
            FROM read_csv_auto('{file_path}')
        """)

        print("\n========== DATASET OVERVIEW ==========")

        result = connection.execute("""
            SELECT COUNT(*) AS total_rows
            FROM transactions
        """).fetchone()

        print("Total rows:", result[0])

        print("\n========== COLUMN INFORMATION ==========")

        columns = connection.execute("""
            DESCRIBE transactions
        """).fetchall()

        for column in columns:
            print(column[0], ":", column[1])

        print("\n========== FIRST 5 RECORDS ==========")

        print(
            connection.execute("""
                SELECT *
                FROM transactions
                LIMIT 5
            """).df()
        )

        print("\n========== MISSING VALUES ==========")

        missing = connection.execute("""
            SELECT
                COUNT(*) - COUNT(step) AS missing_step,
                COUNT(*) - COUNT(type) AS missing_type,
                COUNT(*) - COUNT(amount) AS missing_amount
            FROM transactions
        """).fetchone()

        print("Missing step:", missing[0])
        print("Missing type:", missing[1])
        print("Missing amount:", missing[2])

        print("\n========== TRANSACTION TYPES ==========")

        print(
            connection.execute("""
                SELECT type, COUNT(*) AS total
                FROM transactions
                GROUP BY type
                ORDER BY total DESC
            """).df()
        )

        print("\n========== FRAUD DISTRIBUTION ==========")

        print(
            connection.execute("""
                SELECT isFraud, COUNT(*) AS total
                FROM transactions
                GROUP BY isFraud
                ORDER BY isFraud
            """).df()
        )

        print("\n========== DUPLICATE RECORD CHECK ==========")

        duplicate_count = connection.execute("""
            SELECT COUNT(*)
            FROM (
                SELECT *,
                    ROW_NUMBER() OVER (
                        PARTITION BY
                            step, type, amount, nameOrig,
                            oldbalanceOrg, newbalanceOrig,
                            nameDest, oldbalanceDest,
                            newbalanceDest, isFraud, isFlaggedFraud
                    ) AS row_num
                FROM transactions
            )
            WHERE row_num > 1
        """).fetchone()[0]

        print("Duplicate records:", duplicate_count)

        print("\nDataset inspection completed!")

        print("\n========== MISSING VALUES IN ALL COLUMNS ==========")

        print(connection.execute("""
            SELECT
                COUNT(*) - COUNT(step) AS step,
                COUNT(*) - COUNT(type) AS type,
                COUNT(*) - COUNT(amount) AS amount,
                COUNT(*) - COUNT(nameOrig) AS nameOrig,
                COUNT(*) - COUNT(oldbalanceOrg) AS oldbalanceOrg,
                COUNT(*) - COUNT(newbalanceOrig) AS newbalanceOrig,
                COUNT(*) - COUNT(nameDest) AS nameDest,
                COUNT(*) - COUNT(oldbalanceDest) AS oldbalanceDest,
                COUNT(*) - COUNT(newbalanceDest) AS newbalanceDest,
                COUNT(*) - COUNT(isFraud) AS isFraud,
                COUNT(*) - COUNT(isFlaggedFraud) AS isFlaggedFraud
            FROM transactions
        """).df().T)

        print("\n========== AMOUNT STATISTICS ==========")

        print(connection.execute("""
            SELECT
                MIN(amount) AS minimum,
                MAX(amount) AS maximum,
                AVG(amount) AS average,
                MEDIAN(amount) AS median
            FROM transactions
        """).df())

        print("\n========== FRAUD BY TRANSACTION TYPE ==========")

        print(connection.execute("""
            SELECT
                type,
                COUNT(*) AS total_transactions,
                SUM(isFraud) AS fraud_transactions
            FROM transactions
            GROUP BY type
            ORDER BY fraud_transactions DESC
        """).df())


    finally:
        connection.close()


if __name__ == "__main__":
    inspect_dataset()
