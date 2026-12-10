CREATE TABLE IF NOT EXISTS ledger_entries (
    id BIGSERIAL PRIMARY KEY,
    description TEXT NOT NULL,
    amount NUMERIC(12, 2) NOT NULL CHECK (amount > 0),
    benefit NUMERIC(12, 2) NOT NULL CHECK (benefit >= 0),
    occurred_on DATE NOT NULL,
    reversed BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE INDEX IF NOT EXISTS idx_ledger_entries_occurred_on
    ON ledger_entries (occurred_on);
