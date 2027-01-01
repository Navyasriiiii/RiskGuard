
import pandas as pd


def create_transaction_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create investigation features without using fraud labels.
    """

    features = df.copy()

    # Transaction type indicators
    features["is_transfer"] = (
        features["type"] == "TRANSFER"
    ).astype(int)

    features["is_cash_out"] = (
        features["type"] == "CASH_OUT"
    ).astype(int)

    # Transaction amount relative to origin balance
    features["amount_to_origin_balance"] = (
        features["amount"] /
        features["oldbalanceOrg"].replace(0, pd.NA)
    )

    # Transaction amount relative to destination balance
    features["amount_to_destination_balance"] = (
        features["amount"] /
        features["oldbalanceDest"].replace(0, pd.NA)
    )

    # Origin balance change
    features["origin_balance_change"] = (
        features["oldbalanceOrg"] -
        features["newbalanceOrig"]
    )

    # Destination balance change
    features["destination_balance_change"] = (
        features["newbalanceDest"] -
        features["oldbalanceDest"]
    )

    # Zero-balance indicators
    features["origin_balance_zero"] = (
        features["newbalanceOrig"] == 0
    ).astype(int)

    features["destination_balance_zero"] = (
        features["newbalanceDest"] == 0
    ).astype(int)

    return features


def calculate_risk_scores(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate explainable investigation risk scores.
    Does not use isFraud or isFlaggedFraud.
    """

    result = df.copy()
    scores = []
    categories = []
    reasons_list = []

    for _, row in result.iterrows():
        score = 0
        reasons = []

        if row["amount"] >= 1000000:
            score += 25
            reasons.append("Very high transaction amount")
        elif row["amount"] >= 500000:
            score += 15
            reasons.append("High transaction amount")

        if row["type"] == "TRANSFER":
            score += 15
            reasons.append("Transfer transaction")
        elif row["type"] == "CASH_OUT":
            score += 10
            reasons.append("Cash withdrawal transaction")

        ratio = row["amount_to_origin_balance"]

        if pd.notna(ratio) and ratio >= 0.9:
            score += 15
            reasons.append("Transaction uses most of origin balance")

        if row["origin_balance_zero"] == 1:
            score += 10
            reasons.append("Origin balance is zero after transaction")

        score = min(score, 100)

        if score >= 60:
            category = "HIGH"
        elif score >= 30:
            category = "MEDIUM"
        else:
            category = "LOW"

        scores.append(score)
        categories.append(category)
        reasons_list.append(
            "; ".join(reasons) if reasons
            else "No risk rules triggered"
        )

    result["risk_score"] = scores
    result["risk_category"] = categories
    result["risk_reasons"] = reasons_list

    return result
