
import pandas as pd


def calculate_dashboard_metrics(df):
    """
    Calculate dashboard metrics from risk-scored transactions.
    """

    total_transactions = len(df)

    flagged_transactions = (
        df["risk_category"].isin(["HIGH", "CRITICAL"]).sum()
    )

    high_risk_transactions = (
        df["risk_category"] == "HIGH"
    ).sum()

    critical_transactions = (
        df["risk_category"] == "CRITICAL"
    ).sum()

    low_risk_transactions = (
        df["risk_category"] == "LOW"
    ).sum()

    medium_risk_transactions = (
        df["risk_category"] == "MEDIUM"
    ).sum()

    metrics = {
        "total_transactions": total_transactions,
        "flagged_transactions": int(flagged_transactions),
        "high_risk_transactions": int(high_risk_transactions),
        "critical_transactions": int(critical_transactions),
        "medium_risk_transactions": int(medium_risk_transactions),
        "low_risk_transactions": int(low_risk_transactions)
    }

    return metrics
