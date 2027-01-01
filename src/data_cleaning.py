

import pandas as pd


def clean_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean transaction data without using fraud labels.
    """

    cleaned = df.copy()

    # Remove exact duplicate records
    cleaned = cleaned.drop_duplicates()

    # Remove rows with missing essential values
    essential_columns = [
        "step",
        "type",
        "amount",
        "nameOrig",
        "oldbalanceOrg",
        "newbalanceOrig",
        "nameDest",
        "oldbalanceDest",
        "newbalanceDest"
    ]

    cleaned = cleaned.dropna(subset=essential_columns)

    # Validate transaction amounts
    cleaned = cleaned[cleaned["amount"] >= 0]

    # Validate transaction types
    valid_types = [
        "CASH_OUT",
        "PAYMENT",
        "CASH_IN",
        "TRANSFER",
        "DEBIT"
    ]

    cleaned = cleaned[cleaned["type"].isin(valid_types)]

    return cleaned.reset_index(drop=True)


def generate_quality_report(
    original_df: pd.DataFrame,
    cleaned_df: pd.DataFrame
) -> dict:

    return {
        "original_rows": len(original_df),
        "cleaned_rows": len(cleaned_df),
        "removed_rows": len(original_df) - len(cleaned_df),
        "missing_values": int(cleaned_df.isna().sum().sum()),
        "negative_amounts": int((cleaned_df["amount"] < 0).sum())
    }
