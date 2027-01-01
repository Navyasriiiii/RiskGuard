
import streamlit as st
import duckdb
import plotly.express as px

from config import RISK_DATABASE, APP_TITLE, APP_SUBTITLE
from src.investigation_manager import (
    create_case, add_note, update_case,
    fetch_cases, fetch_notes, fetch_audit_log
)
from src.investigation_manager import (
    create_case, add_note, update_case,
    fetch_cases, fetch_notes, fetch_audit_log
)

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="???",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #101216;
    color: #F2F2F2;
}
[data-testid="stSidebar"] {
    background: #191C22;
}
[data-testid="stMetric"] {
    background: #1C2028;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #30343D;
}
h1, h2, h3 {
    color: #F5F5F5;
}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_db():
    return duckdb.connect(str(RISK_DATABASE), read_only=True)


con = get_db()

def query(sql, params=None):
    return con.execute(sql, params or []).df()


st.title("??? RiskGuard")
st.caption(APP_SUBTITLE)

page = st.sidebar.radio(
    "NAVIGATION",
    ["Overview", "Transactions", "Investigation Queue", "Case Management", "Analytics"]
)

st.sidebar.markdown("---")
st.sidebar.caption("Transaction Risk Investigation Platform")


if page == "Overview":

    st.header("Risk Overview")

    metrics = query("""
        SELECT
            COUNT(*) AS total,
            COUNT(*) FILTER (WHERE risk_score >= 30) AS flagged,
            COUNT(*) FILTER (WHERE risk_category = 'HIGH') AS high_risk,
            COUNT(*) FILTER (WHERE risk_category IN ('HIGH', 'MEDIUM')) AS pending
        FROM risk_results
    """).iloc[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Transactions", f"{metrics['total']:,}")
    c2.metric("Flagged Transactions", f"{metrics['flagged']:,}")
    c3.metric("High Risk", f"{metrics['high_risk']:,}")
    c4.metric("Review Queue", f"{metrics['pending']:,}")

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        st.subheader("Risk Distribution")
        risk_data = query("""
            SELECT risk_category, COUNT(*) AS total
            FROM risk_results
            GROUP BY risk_category
        """)
        fig = px.pie(
            risk_data,
            names="risk_category",
            values="total",
            hole=0.55,
            title="Transaction Risk Categories"
        )
        st.plotly_chart(fig, width="stretch")

    with right:
        st.subheader("Transaction Types")
        type_data = query("""
            SELECT type, COUNT(*) AS total
            FROM transactions
            GROUP BY type ORDER BY total DESC
        """)
        fig = px.bar(
            type_data,
            x="type",
            y="total",
            title="Transactions by Type"
        )
        st.plotly_chart(fig, width="stretch")

    st.subheader("Recent High-Risk Transactions")
    recent = query("""
        SELECT t.transaction_id, t.type, t.amount,
               r.risk_score, r.risk_category, r.risk_reasons
        FROM transactions t
        JOIN risk_results r USING (transaction_id)
        WHERE r.risk_category = 'HIGH'
        ORDER BY r.risk_score DESC
        LIMIT 10
    """)
    st.dataframe(recent, width="stretch", hide_index=True)


elif page == "Transactions":

    st.header("Transaction Explorer")

    category = st.selectbox(
        "Risk Category",
        ["ALL", "LOW", "MEDIUM", "HIGH"]
    )

    transaction_id = st.text_input("Search Transaction ID")

    sql = """
        SELECT t.transaction_id, t.step, t.type, t.amount,
               t.nameOrig, t.nameDest,
               r.risk_score, r.risk_category, r.risk_reasons
        FROM transactions t
        JOIN risk_results r USING (transaction_id)
        WHERE 1=1
    """
    params = []

    if category != "ALL":
        sql += " AND r.risk_category = ?"
        params.append(category)

    if transaction_id.strip():
        if not transaction_id.strip().isdigit():
            st.warning("Enter a valid numeric transaction ID.")
            st.stop()
        sql += " AND t.transaction_id = ?"
        params.append(int(transaction_id))

    sql += " ORDER BY r.risk_score DESC LIMIT 200"

    results = query(sql, params)
    st.caption("Showing up to 200 matching transactions.")
    st.dataframe(results, width="stretch", hide_index=True)

    if not results.empty:
        st.subheader("Transaction Details")
        selected = st.selectbox(
            "Select Transaction ID",
            results["transaction_id"].tolist()
        )
        details = results[
            results["transaction_id"] == selected
        ].iloc[0]

        st.write("Risk score:", int(details["risk_score"]))
        st.write("Risk category:", details["risk_category"])
        st.write("Investigation reasons:", details["risk_reasons"])


elif page == "Investigation Queue":

    st.header("Investigation Queue")

    risk_filter = st.selectbox(
        "Priority",
        ["HIGH", "MEDIUM", "ALL"]
    )

    sql = """
        SELECT t.transaction_id, t.step, t.type, t.amount,
               r.risk_score, r.risk_category, r.risk_reasons
        FROM transactions t
        JOIN risk_results r USING (transaction_id)
        WHERE r.risk_score >= 30
    """
    params = []

    if risk_filter != "ALL":
        sql += " AND r.risk_category = ?"
        params.append(risk_filter)

    sql += " ORDER BY r.risk_score DESC LIMIT 200"

    queue = query(sql, params)

    st.metric("Cases displayed", f"{len(queue):,}")
    st.dataframe(queue, width="stretch", hide_index=True)



elif page == "Case Management":

    st.header("Investigation Case Management")

    tab1, tab2 = st.tabs(["Manage Cases", "Create Case"])

    with tab1:
        cases = fetch_cases()

        if cases.empty:
            st.info("No investigation cases created yet.")
        else:
            st.subheader("Existing Investigation Cases")
            st.table(cases)

            selected_case = st.selectbox(
                "Select Case ID",
                cases["case_id"].tolist()
            )

            case_notes = fetch_notes(selected_case)
            audit = fetch_audit_log(selected_case)

            st.subheader("Update Investigation")

            status = st.selectbox(
                "Case Status",
                ["PENDING", "IN_PROGRESS", "CLOSED"],
                key="case_status"
            )

            outcome = st.selectbox(
                "Investigation Outcome",
                [
                    "INCONCLUSIVE",
                    "SUSPECTED_FRAUD",
                    "LEGITIMATE_ACTIVITY"
                ],
                key="case_outcome"
            )

            if st.button("Save Case Updates"):
                update_case(
                    selected_case,
                    status=status,
                    outcome=outcome
                )
                st.success("Case updated successfully!")
                st.rerun()

            st.subheader("Add Investigation Note")

            note = st.text_area(
                "Enter investigation findings",
                key="investigation_note"
            )

            if st.button("Save Note"):
                if note.strip():
                    add_note(selected_case, note)
                    st.success("Note added successfully!")
                    st.rerun()
                else:
                    st.warning("Please enter a note.")

            st.subheader("Investigation Notes")
            if case_notes.empty:
                st.info("No notes recorded.")
            else:
                st.dataframe(
                    case_notes,
                    width="stretch",
                    hide_index=True
                )

            st.subheader("Audit History")
            if audit.empty:
                st.info("No audit history available.")
            else:
                st.dataframe(
                    audit,
                    width="stretch",
                    hide_index=True
                )

    with tab2:
        st.subheader("Create New Investigation Case")

        transaction_id = st.number_input(
            "Transaction ID",
            min_value=1,
            step=1,
            value=1
        )

        if st.button("Create Investigation Case"):
            exists = query(
                "SELECT COUNT(*) AS total FROM transactions WHERE transaction_id = ?",
                [int(transaction_id)]
            ).iloc[0]["total"]

            if exists == 0:
                st.error("Transaction ID not found.")
            else:
                case_id = create_case(int(transaction_id))
                st.success(f"Investigation Case #{case_id} created or already exists.")
                st.rerun()

elif page == "Analytics":

    st.header("Retrospective Fraud Analytics")
    st.info(
        "Actual fraud labels are used only here for retrospective "
        "evaluation. They are not used in risk scoring."
    )

    evaluation = query("""
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN r.risk_score >= 30 THEN 1 ELSE 0 END)
                AS predicted_flagged,
            SUM(CASE WHEN e.isFraud = 1 THEN 1 ELSE 0 END)
                AS actual_fraud,
            SUM(CASE WHEN r.risk_score >= 30 AND e.isFraud = 1
                THEN 1 ELSE 0 END) AS true_positive,
            SUM(CASE WHEN r.risk_score >= 30 AND e.isFraud = 0
                THEN 1 ELSE 0 END) AS false_positive,
            SUM(CASE WHEN r.risk_score < 30 AND e.isFraud = 1
                THEN 1 ELSE 0 END) AS false_negative,
            SUM(CASE WHEN r.risk_score < 30 AND e.isFraud = 0
                THEN 1 ELSE 0 END) AS true_negative
        FROM risk_results r
        JOIN evaluation_labels e USING (transaction_id)
    """).iloc[0]

    tp = int(evaluation["true_positive"])
    fp = int(evaluation["false_positive"])
    fn = int(evaluation["false_negative"])
    tn = int(evaluation["true_negative"])

    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    accuracy = (tp + tn) / (tp + tn + fp + fn)

    a, b, c = st.columns(3)
    a.metric("Precision", f"{precision:.2%}")
    b.metric("Recall", f"{recall:.2%}")
    c.metric("Accuracy", f"{accuracy:.2%}")

    st.subheader("Evaluation Summary")
    st.write({
        "Total transactions": int(evaluation["total"]),
        "Predicted flagged": int(evaluation["predicted_flagged"]),
        "Actual fraud": int(evaluation["actual_fraud"]),
        "True positives": tp,
        "False positives": fp,
        "False negatives": fn,
        "True negatives": tn
    })

    st.warning(
        "These are preliminary retrospective results, not proof of "
        "real-world fraud detection performance. The rules and "
        "thresholds still require validation."
    )


st.sidebar.markdown("---")
st.sidebar.caption("RiskGuard | Prototype")
