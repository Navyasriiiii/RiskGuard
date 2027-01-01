import duckdb
from config import BASE_DIR

INVESTIGATION_DB = BASE_DIR / "database" / "investigations.duckdb"

VALID_STATUSES = ["PENDING", "IN_PROGRESS", "CLOSED"]
VALID_OUTCOMES = [
    "SUSPECTED_FRAUD",
    "LEGITIMATE_ACTIVITY",
    "INCONCLUSIVE"
]


def get_connection():
    INVESTIGATION_DB.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(INVESTIGATION_DB))


def initialize_database():
    con = get_connection()
    try:
        con.execute("""
            CREATE TABLE IF NOT EXISTS investigations (
                case_id INTEGER PRIMARY KEY,
                transaction_id BIGINT,
                status VARCHAR DEFAULT 'PENDING',
                outcome VARCHAR DEFAULT 'INCONCLUSIVE',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        columns = [
            row[0] for row in con.execute(
                "DESCRIBE investigations"
            ).fetchall()
        ]

        if "updated_at" not in columns:
            con.execute("""
                ALTER TABLE investigations
                ADD COLUMN updated_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP
            """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS investigation_notes (
                note_id INTEGER PRIMARY KEY,
                case_id INTEGER,
                note VARCHAR,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                audit_id INTEGER PRIMARY KEY,
                case_id INTEGER,
                action VARCHAR,
                details VARCHAR,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
    finally:
        con.close()


def create_case(transaction_id):
    initialize_database()
    con = get_connection()
    try:
        existing = con.execute("""
            SELECT case_id FROM investigations
            WHERE transaction_id = ?
        """, [transaction_id]).fetchone()

        if existing:
            return existing[0]

        case_id = con.execute("""
            SELECT COALESCE(MAX(case_id), 0) + 1
            FROM investigations
        """).fetchone()[0]

        con.execute("""
            INSERT INTO investigations
            (case_id, transaction_id)
            VALUES (?, ?)
        """, [case_id, transaction_id])

        add_audit(con, case_id, "CASE_CREATED",
                  f"Case created for transaction {transaction_id}")

        return case_id
    finally:
        con.close()


def add_audit(con, case_id, action, details):
    audit_id = con.execute("""
        SELECT COALESCE(MAX(audit_id), 0) + 1
        FROM audit_log
    """).fetchone()[0]

    con.execute("""
        INSERT INTO audit_log
        (audit_id, case_id, action, details)
        VALUES (?, ?, ?, ?)
    """, [audit_id, case_id, action, details])


def add_note(case_id, note):
    initialize_database()
    if not note or not note.strip():
        raise ValueError("Investigation note cannot be empty.")

    con = get_connection()
    try:
        exists = con.execute("""
            SELECT 1 FROM investigations WHERE case_id = ?
        """, [case_id]).fetchone()

        if not exists:
            raise ValueError("Investigation case not found.")

        note_id = con.execute("""
            SELECT COALESCE(MAX(note_id), 0) + 1
            FROM investigation_notes
        """).fetchone()[0]

        con.execute("""
            INSERT INTO investigation_notes
            (note_id, case_id, note)
            VALUES (?, ?, ?)
        """, [note_id, case_id, note.strip()])

        add_audit(con, case_id, "NOTE_ADDED", note.strip())
    finally:
        con.close()


def update_case(case_id, status=None, outcome=None):
    initialize_database()

    if status is not None and status not in VALID_STATUSES:
        raise ValueError("Invalid case status.")

    if outcome is not None and outcome not in VALID_OUTCOMES:
        raise ValueError("Invalid investigation outcome.")

    con = get_connection()
    try:
        current = con.execute("""
            SELECT status, outcome FROM investigations
            WHERE case_id = ?
        """, [case_id]).fetchone()

        if not current:
            raise ValueError("Investigation case not found.")

        new_status = status or current[0]
        new_outcome = outcome or current[1]

        con.execute("""
            UPDATE investigations
            SET status = ?, outcome = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE case_id = ?
        """, [new_status, new_outcome, case_id])

        if status is not None:
            add_audit(con, case_id, "STATUS_UPDATED", status)

        if outcome is not None:
            add_audit(con, case_id, "OUTCOME_UPDATED", outcome)
    finally:
        con.close()


def fetch_cases(limit=200):
    initialize_database()
    con = get_connection()
    try:
        return con.execute("""
            SELECT * FROM investigations
            ORDER BY created_at DESC
            LIMIT ?
        """, [limit]).df()
    finally:
        con.close()


def fetch_notes(case_id):
    initialize_database()
    con = get_connection()
    try:
        return con.execute("""
            SELECT * FROM investigation_notes
            WHERE case_id = ?
            ORDER BY created_at DESC
        """, [case_id]).df()
    finally:
        con.close()


def fetch_audit_log(case_id):
    initialize_database()
    con = get_connection()
    try:
        return con.execute("""
            SELECT * FROM audit_log
            WHERE case_id = ?
            ORDER BY created_at DESC
        """, [case_id]).df()
    finally:
        con.close()
