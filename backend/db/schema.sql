CREATE TABLE IF NOT EXISTS incidents (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    severity TEXT,
    category TEXT,
    status TEXT DEFAULT 'active',
    affected_services TEXT DEFAULT '[]',
    description TEXT NOT NULL,
    triage_result TEXT,
    diagnosis_result TEXT,
    fix_result TEXT,
    postmortem TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);
