
from pathlib import Path

# Main project directory
BASE_DIR = Path(__file__).resolve().parent

# Data directories
DATA_DIR = BASE_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Database directory
DATABASE_DIR = BASE_DIR / "database"

# Dataset file
DATASET_PATH = RAW_DATA_DIR / "paysim.csv"

# Database files
RISK_DATABASE = DATABASE_DIR / "riskguard.duckdb"
INVESTIGATION_DATABASE = DATABASE_DIR / "investigations.duckdb"

# Application settings
APP_TITLE = "RiskGuard"
APP_SUBTITLE = "Transaction Risk Investigation & Fraud Analytics Platform"

# Risk categories
RISK_CATEGORIES = {
    "LOW": (0, 29),
    "MEDIUM": (30, 59),
    "HIGH": (60, 79),
    "CRITICAL": (80, 100)
}
