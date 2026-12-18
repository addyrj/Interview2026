-- Run in a disposable PostgreSQL database for this practice project.
CREATE TABLE IF NOT EXISTS inspections (
    owner_id text NOT NULL,
    id uuid NOT NULL,
    title text NOT NULL,
    version integer NOT NULL CHECK (version > 0),
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (owner_id, id)
);

CREATE TABLE IF NOT EXISTS inspection_operations (
    owner_id text NOT NULL,
    operation_id uuid NOT NULL,
    fingerprint text NOT NULL,
    response jsonb,
    PRIMARY KEY (owner_id, operation_id)
);
