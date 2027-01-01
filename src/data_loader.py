
import pandas as pd

from config import DATASET_PATH


def load_transactions():
    """
    Load the PaySim transaction dataset.
    The original CSV file is never modified.
    """

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}\n"
            "Please place paysim.csv inside data/raw/"
        )

    df = pd.read_csv(DATASET_PATH)

    return df


if __name__ == "__main__":
    transactions = load_transactions()

    print("Dataset loaded successfully!")
    print("Shape:", transactions.shape)
    print("\nFirst five records:")
    print(transactions.head())
