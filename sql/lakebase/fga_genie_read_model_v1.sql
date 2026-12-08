-- FGA Genie read model v1
--
-- Lakebase is the source of truth. This schema is deliberately separate from
-- rounds, economy, truth, authoring and submission data. Loaders should write
-- only the published safe projection into these tables and switch the active
-- publication in one transaction.
--
-- The genie_* views are the internal fast-path contract used by the game API.
-- Register only the fraud_* views in Unity Catalog / Genie; they omit loader
-- metadata and evaluator truth fields.

CREATE SCHEMA IF NOT EXISTS fga_genie;

CREATE TABLE IF NOT EXISTS fga_genie.publications (
    case_id TEXT NOT NULL,
    case_version TEXT NOT NULL,
    publication_id TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT FALSE,
    snapshot_version TEXT NOT NULL,
    activated_at TIMESTAMPTZ,
    PRIMARY KEY (case_id, case_version, publication_id)
);

CREATE TABLE IF NOT EXISTS fga_genie.records (
    case_id TEXT NOT NULL,
    case_version TEXT NOT NULL,
    publication_id TEXT NOT NULL,
    profile_code TEXT NOT NULL,
    record_id TEXT NOT NULL,
    record_type TEXT NOT NULL,
    record_subtype TEXT NOT NULL DEFAULT '',
    display_label TEXT NOT NULL,
    source_system_id TEXT NOT NULL DEFAULT '',
    occurred_at TIMESTAMPTZ,
    status TEXT NOT NULL DEFAULT '',
    safe_summary TEXT NOT NULL DEFAULT '',
    safe_attributes_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    provenance_ref TEXT NOT NULL DEFAULT '',
    snapshot_version TEXT NOT NULL,
    PRIMARY KEY (case_id, case_version, publication_id, record_id),
    FOREIGN KEY (case_id, case_version, publication_id)
        REFERENCES fga_genie.publications (case_id, case_version, publication_id)
);

CREATE TABLE IF NOT EXISTS fga_genie.relationships (
    case_id TEXT NOT NULL,
    case_version TEXT NOT NULL,
    publication_id TEXT NOT NULL,
    profile_code TEXT NOT NULL,
    relationship_id TEXT NOT NULL,
    relationship_family TEXT NOT NULL,
    relationship_type TEXT NOT NULL,
    source_record_id TEXT NOT NULL,
    target_record_id TEXT NOT NULL,
    directed BOOLEAN NOT NULL DEFAULT TRUE,
    event_time TIMESTAMPTZ,
    weight NUMERIC(18, 8),
    supporting_record_ids_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    safe_summary TEXT NOT NULL DEFAULT '',
    provenance TEXT NOT NULL DEFAULT '',
    safe_attributes_json JSONB NOT NULL DEFAULT '{}'::jsonb,
    snapshot_version TEXT NOT NULL,
    PRIMARY KEY (case_id, case_version, publication_id, relationship_id),
    FOREIGN KEY (case_id, case_version, publication_id)
        REFERENCES fga_genie.publications (case_id, case_version, publication_id)
);

CREATE TABLE IF NOT EXISTS fga_genie.record_attributes (
    case_id TEXT NOT NULL,
    case_version TEXT NOT NULL,
    publication_id TEXT NOT NULL,
    record_id TEXT NOT NULL,
    attribute_name TEXT NOT NULL,
    attribute_type TEXT NOT NULL,
    string_value TEXT,
    integer_value BIGINT,
    decimal_value NUMERIC(38, 10),
    boolean_value BOOLEAN,
    date_value DATE,
    timestamp_value TIMESTAMPTZ,
    json_value JSONB,
    ordinal INTEGER NOT NULL DEFAULT 0,
    snapshot_version TEXT NOT NULL,
    PRIMARY KEY (case_id, case_version, publication_id, record_id, attribute_name, ordinal),
    FOREIGN KEY (case_id, case_version, publication_id)
        REFERENCES fga_genie.publications (case_id, case_version, publication_id)
);

CREATE OR REPLACE VIEW fga_genie.genie_publications AS
SELECT
    case_id,
    case_version,
    publication_id AS active_publication_id,
    snapshot_version
FROM fga_genie.publications
WHERE is_active;

CREATE OR REPLACE VIEW fga_genie.genie_records AS
SELECT
    source.case_id,
    source.case_version,
    source.publication_id AS _publication_id,
    source.profile_code,
    source.record_id,
    source.record_type,
    source.record_subtype,
    source.display_label,
    source.source_system_id,
    source.occurred_at,
    source.status,
    source.safe_summary,
    source.safe_attributes_json,
    source.provenance_ref,
    source.snapshot_version
FROM fga_genie.records AS source
JOIN fga_genie.genie_publications AS active
  ON source.case_id = active.case_id
 AND source.case_version = active.case_version
 AND source.publication_id = active.active_publication_id;

CREATE OR REPLACE VIEW fga_genie.genie_relationships AS
SELECT
    source.case_id,
    source.case_version,
    source.publication_id AS _publication_id,
    source.profile_code,
    source.relationship_id,
    source.relationship_family,
    source.relationship_type,
    source.source_record_id,
    source.target_record_id,
    source.directed,
    source.event_time,
    source.weight,
    source.supporting_record_ids_json,
    source.safe_summary,
    source.provenance,
    source.safe_attributes_json,
    source.snapshot_version
FROM fga_genie.relationships AS source
JOIN fga_genie.genie_publications AS active
  ON source.case_id = active.case_id
 AND source.case_version = active.case_version
 AND source.publication_id = active.active_publication_id;

CREATE OR REPLACE VIEW fga_genie.fraud_case_records AS
SELECT case_id, case_version, profile_code, record_id, record_type,
       record_subtype, display_label, occurred_at, status, safe_summary,
       safe_attributes_json, provenance_ref, snapshot_version
FROM fga_genie.genie_records;

CREATE OR REPLACE VIEW fga_genie.fraud_relationships AS
SELECT case_id, case_version, profile_code, relationship_id,
       relationship_family, relationship_type, source_record_id,
       target_record_id, directed, event_time, weight, safe_summary,
       provenance, safe_attributes_json, snapshot_version
FROM fga_genie.genie_relationships;

CREATE OR REPLACE VIEW fga_genie.fraud_record_attributes AS
SELECT source.case_id, source.case_version, source.record_id,
       source.attribute_name, source.attribute_type, source.string_value,
       source.integer_value, source.decimal_value, source.boolean_value,
       source.date_value, source.timestamp_value, source.json_value,
       source.ordinal, source.snapshot_version
FROM fga_genie.record_attributes AS source
JOIN fga_genie.genie_publications AS active
  ON source.case_id = active.case_id
 AND source.case_version = active.case_version
 AND source.publication_id = active.active_publication_id;

COMMENT ON VIEW fga_genie.fraud_case_records IS
    'Player-safe published case records. Read-only Genie source; always scoped by case_id and case_version.';
COMMENT ON VIEW fga_genie.fraud_relationships IS
    'Player-safe published relationships. Read-only Genie source; never contains evaluator truth.';
COMMENT ON VIEW fga_genie.fraud_record_attributes IS
    'Player-safe published record attributes. Read-only Genie source.';

-- Replace the placeholder with the approved service principal / Postgres role
-- during deployment. Do not grant this role access to fga_genie.records,
-- fga_genie.relationships, fga_genie.publications or any operational schema.
-- GRANT USAGE ON SCHEMA fga_genie TO fga_genie_ro;
-- GRANT SELECT ON fga_genie.fraud_case_records,
--                    fga_genie.fraud_relationships,
--                    fga_genie.fraud_record_attributes
-- TO fga_genie_ro;
