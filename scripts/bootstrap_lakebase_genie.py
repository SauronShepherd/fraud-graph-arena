"""Initialize the governed Lakebase read model used by Genie.

The credential is deliberately supplied through the environment and is never
written to disk. The command is idempotent and only inserts the non-sensitive
smoke publication used to verify the deployed path.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import psycopg


def main() -> None:
    token = os.environ["FGA_LAKEBASE_TOKEN"]
    host = os.environ["FGA_LAKEBASE_HOST"]
    database = os.environ.get("FGA_LAKEBASE_DATABASE", "fga_genie")
    user = os.environ.get("FGA_LAKEBASE_USER", "token")
    ddl = Path(__file__).parents[1] / "sql" / "lakebase" / "fga_genie_read_model_v1.sql"

    with psycopg.connect(
        host=host,
        port=5432,
        dbname=database,
        user=user,
        password=token,
        sslmode="require",
    ) as connection:
        with connection.cursor() as cursor:
            cursor.execute(ddl.read_text(encoding="utf-8"))
            cursor.execute("GRANT USAGE ON SCHEMA fga_genie TO fga_genie_reader")
            cursor.execute(
                "GRANT SELECT ON fga_genie.fraud_case_records, "
                "fga_genie.fraud_relationships, fga_genie.fraud_record_attributes "
                "TO fga_genie_reader"
            )
            cursor.execute(
                """
                INSERT INTO fga_genie.publications
                    (case_id, case_version, publication_id, is_active, snapshot_version)
                VALUES ('CASE_0042', 'V1', 'pub-smoke', TRUE, 'snapshot-smoke')
                ON CONFLICT (case_id, case_version, publication_id)
                DO UPDATE SET is_active = EXCLUDED.is_active,
                              snapshot_version = EXCLUDED.snapshot_version,
                              activated_at = now()
                """
            )
            cursor.execute(
                """
                INSERT INTO fga_genie.records
                    (case_id, case_version, publication_id, profile_code, record_id,
                     record_type, display_label, safe_summary, snapshot_version)
                VALUES ('CASE_0042', 'V1', 'pub-smoke', 'PUBLIC', 'record-smoke',
                        'SMOKE', 'Smoke record', 'Safe Genie read-model smoke record', 'snapshot-smoke')
                ON CONFLICT (case_id, case_version, publication_id, record_id)
                DO UPDATE SET display_label = EXCLUDED.display_label,
                              safe_summary = EXCLUDED.safe_summary
                """
            )
            cursor.executemany(
                """
                INSERT INTO fga_genie.records
                    (case_id, case_version, publication_id, profile_code, record_id,
                     record_type, display_label, safe_summary, snapshot_version)
                VALUES ('CASE_0042', 'V1', 'pub-smoke', 'PUBLIC', %s, %s, %s, %s, 'snapshot-smoke')
                ON CONFLICT (case_id, case_version, publication_id, record_id)
                DO UPDATE SET record_type = EXCLUDED.record_type,
                              display_label = EXCLUDED.display_label,
                              safe_summary = EXCLUDED.safe_summary
                """,
                [
                    ("record-001", "ACCOUNT", "Northwind account", "Published account record for demonstration."),
                    ("record-002", "TRANSACTION", "Invoice transaction", "Published transaction record for demonstration."),
                    ("record-003", "DEVICE", "Review device", "Published device record for demonstration."),
                ],
            )
            cursor.executemany(
                """
                INSERT INTO fga_genie.relationships
                    (case_id, case_version, publication_id, profile_code, relationship_id,
                     relationship_family, relationship_type, source_record_id, target_record_id,
                     safe_summary, snapshot_version)
                VALUES ('CASE_0042', 'V1', 'pub-smoke', 'PUBLIC', %s, 'ASSOCIATION', %s, %s, %s, %s, 'snapshot-smoke')
                ON CONFLICT (case_id, case_version, publication_id, relationship_id)
                DO UPDATE SET relationship_type = EXCLUDED.relationship_type,
                              source_record_id = EXCLUDED.source_record_id,
                              target_record_id = EXCLUDED.target_record_id,
                              safe_summary = EXCLUDED.safe_summary
                """,
                [
                    ("relationship-001", "ACCOUNT_TO_TRANSACTION", "record-001", "record-002", "Published account-to-transaction association."),
                    ("relationship-002", "TRANSACTION_TO_DEVICE", "record-002", "record-003", "Published transaction-to-device association."),
                ],
            )
            cursor.execute(
                """
                INSERT INTO fga_genie.record_attributes
                    (case_id, case_version, publication_id, record_id, attribute_name,
                     attribute_type, string_value, snapshot_version)
                VALUES ('CASE_0042', 'V1', 'pub-smoke', 'record-smoke',
                        'source', 'TEXT', 'lakebase-smoke', 'snapshot-smoke')
                ON CONFLICT (case_id, case_version, publication_id, record_id, attribute_name, ordinal)
                DO UPDATE SET string_value = EXCLUDED.string_value
                """
            )
            cursor.executemany(
                """
                INSERT INTO fga_genie.record_attributes
                    (case_id, case_version, publication_id, record_id, attribute_name,
                     attribute_type, string_value, snapshot_version)
                VALUES ('CASE_0042', 'V1', 'pub-smoke', %s, %s, 'TEXT', %s, 'snapshot-smoke')
                ON CONFLICT (case_id, case_version, publication_id, record_id, attribute_name, ordinal)
                DO UPDATE SET string_value = EXCLUDED.string_value
                """,
                [
                    ("record-001", "region", "EU"),
                    ("record-002", "channel", "invoice"),
                    ("record-003", "status", "review"),
                ],
            )
            cursor.execute(
                "SELECT count(*) FROM fga_genie.fraud_case_records WHERE case_id = %s AND case_version = %s",
                ("CASE_0042", "V1"),
            )
            record_count = cursor.fetchone()[0]
            cursor.execute(
                "SELECT count(*) FROM fga_genie.fraud_record_attributes WHERE case_id = %s AND case_version = %s",
                ("CASE_0042", "V1"),
            )
            attribute_count = cursor.fetchone()[0]

    print(json.dumps({"case_id": "CASE_0042", "records": record_count, "attributes": attribute_count}))


if __name__ == "__main__":
    main()
