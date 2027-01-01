
-- RiskGuard transaction database schema

CREATE TABLE IF NOT EXISTS transactions (
    step INTEGER,
    type VARCHAR,
    amount DOUBLE,
    nameOrig VARCHAR,
    oldbalanceOrg DOUBLE,
    newbalanceOrig DOUBLE,
    nameDest VARCHAR,
    oldbalanceDest DOUBLE,
    newbalanceDest DOUBLE,
    risk_score INTEGER,
    risk_category VARCHAR,
    risk_reasons VARCHAR
);

-- Fraud labels are stored separately for evaluation only.
CREATE TABLE IF NOT EXISTS evaluation_labels (
    transaction_id BIGINT,
    isFraud INTEGER,
    isFlaggedFraud INTEGER
);

-- Risk analysis results
CREATE TABLE IF NOT EXISTS risk_results (
    transaction_id BIGINT,
    risk_score INTEGER,
    risk_category VARCHAR,
    risk_reasons VARCHAR
);
