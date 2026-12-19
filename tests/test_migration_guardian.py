"""Tests for MigrationGuardian's read-only MySQL/PostgreSQL scanner."""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages"))

from migration_guardian.cli import main as cli_main  # noqa: E402
from migration_guardian.scanner import scan_sql  # noqa: E402
from migration_guardian.sql_lexer import split_sql  # noqa: E402


class SqlLexerTests(unittest.TestCase):
    def test_splits_statements_and_keeps_start_lines(self) -> None:
        statements = split_sql("-- header\nCREATE TABLE users (id INT);\n\nDROP TABLE users;")
        self.assertEqual(len(statements), 2)
        self.assertEqual(statements[0].line, 2)
        self.assertEqual(statements[1].line, 4)

    def test_keywords_inside_strings_and_comments_are_masked(self) -> None:
        sql = """-- DROP TABLE accounts;
INSERT INTO notes(body) VALUES ('please do not DROP TABLE accounts');
/* TRUNCATE TABLE accounts; */
SELECT 1;
"""
        report = scan_sql(sql, "mysql")
        self.assertEqual(report.findings, ())

    def test_postgres_dollar_quoted_body_is_masked(self) -> None:
        sql = """DO $body$
BEGIN
  RAISE NOTICE 'DROP TABLE accounts';
END
$body$;
"""
        report = scan_sql(sql, "postgresql")
        self.assertEqual(report.findings, ())


class CommonSafetyRuleTests(unittest.TestCase):
    def test_drop_table_is_critical(self) -> None:
        report = scan_sql("DROP TABLE accounts;", "mysql")
        self.assertEqual(report.findings[0].rule_id, "SQL_DROP_TABLE")
        self.assertEqual(report.findings[0].severity, "critical")

    def test_drop_database_and_schema_are_critical(self) -> None:
        report = scan_sql("DROP DATABASE app; DROP SCHEMA private;", "postgresql")
        self.assertEqual([f.rule_id for f in report.findings], ["SQL_DROP_DATABASE_SCHEMA", "SQL_DROP_DATABASE_SCHEMA"])

    def test_truncate_is_critical(self) -> None:
        report = scan_sql("TRUNCATE TABLE sessions;", "postgresql")
        self.assertEqual(report.findings[0].rule_id, "SQL_TRUNCATE")

    def test_delete_without_where_is_high(self) -> None:
        report = scan_sql("DELETE FROM users;", "mysql")
        self.assertIn("SQL_DELETE_WITHOUT_WHERE", [f.rule_id for f in report.findings])

    def test_delete_with_where_is_not_flagged(self) -> None:
        report = scan_sql("DELETE FROM users WHERE id = 7;", "mysql")
        self.assertNotIn("SQL_DELETE_WITHOUT_WHERE", [f.rule_id for f in report.findings])

    def test_update_without_where_is_high(self) -> None:
        report = scan_sql("UPDATE users SET active = 0;", "postgresql")
        self.assertIn("SQL_UPDATE_WITHOUT_WHERE", [f.rule_id for f in report.findings])

    def test_alter_drop_column_is_high(self) -> None:
        report = scan_sql("ALTER TABLE users DROP COLUMN email;", "postgresql")
        self.assertIn("SQL_ALTER_DROP_COLUMN_OR_CONSTRAINT", [f.rule_id for f in report.findings])

    def test_type_change_is_medium(self) -> None:
        report = scan_sql("ALTER TABLE users MODIFY COLUMN age SMALLINT;", "mysql")
        self.assertIn("SQL_ALTER_COLUMN_TYPE", [f.rule_id for f in report.findings])

    def test_unknown_dialect_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            scan_sql("SELECT 1;", "oracle")

    def test_report_is_explicitly_read_only(self) -> None:
        report = scan_sql("DROP TABLE archive;", "mysql")
        self.assertTrue(report.read_only)


class MySQLAdapterTests(unittest.TestCase):
    def test_foreign_key_checks_disabled_is_high(self) -> None:
        report = scan_sql("SET FOREIGN_KEY_CHECKS = 0;", "mysql")
        self.assertIn("MYSQL_FOREIGN_KEY_CHECKS_DISABLED", [f.rule_id for f in report.findings])

    def test_mysql_rule_is_not_applied_to_postgres(self) -> None:
        report = scan_sql("SET FOREIGN_KEY_CHECKS = 0;", "postgresql")
        self.assertNotIn("MYSQL_FOREIGN_KEY_CHECKS_DISABLED", [f.rule_id for f in report.findings])

    def test_ddl_inside_transaction_warns_about_implicit_commit(self) -> None:
        report = scan_sql("START TRANSACTION; ALTER TABLE users ADD COLUMN age INT; COMMIT;", "mysql")
        self.assertIn("MYSQL_DDL_IMPLICIT_COMMIT", [f.rule_id for f in report.findings])

    def test_non_ddl_inside_transaction_is_not_flagged_for_implicit_commit(self) -> None:
        report = scan_sql("START TRANSACTION; UPDATE users SET age = 20 WHERE id = 1; COMMIT;", "mysql")
        self.assertNotIn("MYSQL_DDL_IMPLICIT_COMMIT", [f.rule_id for f in report.findings])

    def test_temporary_table_ddl_is_not_reported_as_implicit_commit(self) -> None:
        report = scan_sql("START TRANSACTION; CREATE TEMPORARY TABLE temp_work(id INT); DROP TEMPORARY TABLE temp_work; COMMIT;", "mysql")
        self.assertNotIn("MYSQL_DDL_IMPLICIT_COMMIT", [f.rule_id for f in report.findings])


class PostgreSQLAdapterTests(unittest.TestCase):
    def test_regular_create_index_warns_about_write_lock(self) -> None:
        report = scan_sql("CREATE INDEX idx_users_email ON users(email);", "postgresql")
        self.assertIn("PG_INDEX_BUILD_LOCK", [f.rule_id for f in report.findings])

    def test_concurrent_index_inside_transaction_is_high(self) -> None:
        report = scan_sql("BEGIN; CREATE INDEX CONCURRENTLY idx_users_email ON users(email); COMMIT;", "postgresql")
        self.assertIn("PG_CONCURRENT_INDEX_IN_TRANSACTION", [f.rule_id for f in report.findings])

    def test_concurrent_index_outside_transaction_is_not_warned(self) -> None:
        report = scan_sql("CREATE INDEX CONCURRENTLY idx_users_email ON users(email);", "postgresql")
        self.assertNotIn("PG_CONCURRENT_INDEX_IN_TRANSACTION", [f.rule_id for f in report.findings])
        self.assertNotIn("PG_INDEX_BUILD_LOCK", [f.rule_id for f in report.findings])

    def test_replication_role_change_is_high(self) -> None:
        report = scan_sql("SET session_replication_role = replica;", "postgresql")
        self.assertIn("PG_TRIGGERS_OR_REPLICATION_ROLE_DISABLED", [f.rule_id for f in report.findings])

    def test_postgres_rule_is_not_applied_to_mysql(self) -> None:
        report = scan_sql("SET session_replication_role = replica;", "mysql")
        self.assertNotIn("PG_TRIGGERS_OR_REPLICATION_ROLE_DISABLED", [f.rule_id for f in report.findings])


class CliTests(unittest.TestCase):
    def test_cli_reports_findings_and_fail_on_high(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            migration = Path(temp) / "001_bad.sql"
            migration.write_text("DELETE FROM users;", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = cli_main(["--dialect", "mysql", "--fail-on", "high", str(migration)])
            self.assertEqual(code, 1)
            self.assertIn("SQL_DELETE_WITHOUT_WHERE", output.getvalue())
            self.assertIn("READ-ONLY", output.getvalue())

    def test_cli_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            migration = Path(temp) / "001.sql"
            migration.write_text("SELECT 1;", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = cli_main(["--dialect", "postgresql", "--format", "json", str(migration)])
            self.assertEqual(code, 0)
            self.assertIn('"read_only": true', output.getvalue())


if __name__ == "__main__":
    unittest.main()
