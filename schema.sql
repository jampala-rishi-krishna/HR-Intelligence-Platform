-- ══════════════════════════════════════════════════════════════
-- RARE Global Food — HR Intelligence Platform
-- Supabase Schema for hr_candidates table
-- Run this in your Supabase SQL Editor if the table doesn't exist
-- ══════════════════════════════════════════════════════════════

CREATE TABLE IF NOT EXISTS hr_candidates (
    id              UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    created_at      TIMESTAMPTZ DEFAULT now(),
    updated_at      TIMESTAMPTZ DEFAULT now(),
    date_found      DATE DEFAULT CURRENT_DATE,

    full_name       TEXT NOT NULL,
    role            TEXT NOT NULL,
    profile_url     TEXT DEFAULT '',
    resume_url      TEXT DEFAULT '',
    skills          TEXT[] DEFAULT '{}',
    degree          TEXT DEFAULT '',
    degree_completed BOOLEAN DEFAULT false,
    gpa_percentage  TEXT DEFAULT '',

    source_channel  TEXT DEFAULT '',   -- LinkedIn | Jobstreet | Indeed | Manual
    round_number    INTEGER DEFAULT 1,
    location        TEXT DEFAULT 'Metro Manila, Philippines',
    status          TEXT DEFAULT 'New', -- New | Reviewed | Shortlisted | Rejected | Hired

    raw_data        JSONB DEFAULT '{}'::jsonb
);

-- Unique constraint to support deduplication
CREATE UNIQUE INDEX IF NOT EXISTS hr_candidates_profile_url_idx
    ON hr_candidates (profile_url)
    WHERE profile_url IS NOT NULL AND profile_url != '';

-- Index for common queries
CREATE INDEX IF NOT EXISTS hr_candidates_role_idx ON hr_candidates (role);
CREATE INDEX IF NOT EXISTS hr_candidates_source_idx ON hr_candidates (source_channel);
CREATE INDEX IF NOT EXISTS hr_candidates_status_idx ON hr_candidates (status);
CREATE INDEX IF NOT EXISTS hr_candidates_created_idx ON hr_candidates (created_at DESC);

-- Auto-update updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_hr_candidates_updated_at
    BEFORE UPDATE ON hr_candidates
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- ══════════════════════════════════════════════════════════════
-- Row Level Security
-- The app authenticates with the project's anon/publishable key
-- (access is already gated by the Streamlit login in auth.py),
-- so RLS must explicitly allow that role to read/write this table.
-- Without these policies, PostgREST returns HTTP 200 with an empty
-- result set instead of an error, which is why the dashboard showed
-- "No candidates found" even though rows exist in the table.
-- ══════════════════════════════════════════════════════════════
ALTER TABLE hr_candidates ENABLE ROW LEVEL SECURITY;

DROP POLICY IF EXISTS "hr_candidates_select_anon" ON hr_candidates;
CREATE POLICY "hr_candidates_select_anon"
    ON hr_candidates FOR SELECT
    TO anon, authenticated
    USING (true);

DROP POLICY IF EXISTS "hr_candidates_insert_anon" ON hr_candidates;
CREATE POLICY "hr_candidates_insert_anon"
    ON hr_candidates FOR INSERT
    TO anon, authenticated
    WITH CHECK (true);

DROP POLICY IF EXISTS "hr_candidates_update_anon" ON hr_candidates;
CREATE POLICY "hr_candidates_update_anon"
    ON hr_candidates FOR UPDATE
    TO anon, authenticated
    USING (true)
    WITH CHECK (true);

DROP POLICY IF EXISTS "hr_candidates_delete_anon" ON hr_candidates;
CREATE POLICY "hr_candidates_delete_anon"
    ON hr_candidates FOR DELETE
    TO anon, authenticated
    USING (true);
