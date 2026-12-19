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
        self.assertEqual(scan_sql(sql, "mysql").findings, ())

    def test_postgres_dollar_quoted_body_is_masked(self) -> None:
        sql = """DO $body$
BEGIN
  RAISE NOTICE 'DROP TABLE accounts';
END
$body$;
"""
        self.assertEqual(scan_sql(sql, "postgresql").findings, ())

    def test_hash_operator_is_not_treated_as_postgres_comment(self) -> None:
        report = scan_sql("SELECT payload #>> '{key}' FROM records; DROP TABLE records;", "postgresql")
        self.assertIn("SQL_DROP_TABLE", [finding.rule_id for finding in report.findings])

    def test_hash_comment_is_masked_for_mysql(self) -> None:
        report = scan_sql("SELECT 1; # DROP TABLE fake;\nDROP TABLE real;", "mysql")
        self.assertEqual([finding.rule_id for finding in report.findings], ["SQL_DROP_TABLE"])


class CommonSafetyRuleTests(unittest.TestCase):
    def test_drop_table_is_critical(self) -> None:
        finding = scan_sql("DROP TABLE accounts;", "mysql").findings[0]
        self.assertEqual((finding.rule_id, finding.severity), ("SQL_DROP_TABLE", "critical"))

    def test_drop_temporary_table_is_lower_severity(self) -> None:
        finding = scan_sql("DROP TEMPORARY TABLE scratch;", "mysql").findings[0]
        self.assertEqual((finding.rule_id, finding.severity), ("SQL_DROP_TEMPORARY_TABLE", "low"))

    def test_drop_database_and_schema_are_critical(self) -> None:
        report = scan_sql("DROP DATABASE app; DROP SCHEMA private;", "postgresql")
        self.assertEqual([f.rule_id for f in report.findings], ["SQL_DROP_DATABASE_SCHEMA"] * 2)

    def test_truncate_is_critical(self) -> None:
        self.assertEqual(scan_sql("TRUNCATE TABLE sessions;", "postgresql").findings[0].rule_id, "SQL_TRUNCATE")

    def test_delete_without_where_is_high(self) -> None:
        self.assertIn("SQL_DELETE_WITHOUT_WHERE", [f.rule_id for f in scan_sql("DELETE FROM users;", "mysql").findings])

    def test_delete_with_where_is_not_flagged(self) -> None:
        self.assertNotIn("SQL_DELETE_WITHOUT_WHERE", [f.rule_id for f in scan_sql("DELETE FROM users WHERE id = 7;", "mysql").findings])

    def test_update_without_where_is_high(self) -> None:
        self.assertIn("SQL_UPDATE_WITHOUT_WHERE", [f.rule_id for f in scan_sql("UPDATE users SET active = 0;", "postgresql").findings])

    def test_alter_drop_column_is_high(self) -> None:
        self.assertIn("SQL_ALTER_DROP_COLUMN_OR_CONSTRAINT", [f.rule_id for f in scan_sql("ALTER TABLE users DROP COLUMN email;", "postgresql").findings])

    def test_type_change_is_medium(self) -> None:
        self.assertIn("SQL_ALTER_COLUMN_TYPE", [f.rule_id for f in scan_sql("ALTER TABLE users MODIFY COLUMN age SMALLINT;", "mysql").findings])

    def test_unknown_dialect_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            scan_sql("SELECT 1;", "oracle")

    def test_report_is_read_only(self) -> None:
        self.assertTrue(scan_sql("DROP TABLE archive;", "mysql").read_only)


class MySQLAdapterTests(unittest.TestCase):
    def test_foreign_key_checks_disabled_is_high(self) -> None:
        self.assertIn("MYSQL_FOREIGN_KEY_CHECKS_DISABLED", [f.rule_id for f in scan_sql("SET FOREIGN_KEY_CHECKS = 0;", "mysql").findings])

    def test_mysql_rule_not_applied_to_postgres(self) -> None:
        self.assertNotIn("MYSQL_FOREIGN_KEY_CHECKS_DISABLED", [f.rule_id for f in scan_sql("SET FOREIGN_KEY_CHECKS = 0;", "postgresql").findings])

    def test_ddl_inside_transaction_warns_about_implicit_commit(self) -> None:
        findings = scan_sql("START TRANSACTION; ALTER TABLE users ADD COLUMN age INT; COMMIT;", "mysql").findings
        self.assertIn("MYSQL_DDL_IMPLICIT_COMMIT", [f.rule_id for f in findings])

    def test_ddl_after_commit_is_not_considered_inside_transaction(self) -> None:
        findings = scan_sql("START TRANSACTION; UPDATE users SET age = 20 WHERE id = 1; COMMIT; ALTER TABLE users ADD COLUMN note TEXT;", "mysql").findings
        self.assertNotIn("MYSQL_DDL_IMPLICIT_COMMIT", [f.rule_id for f in findings])

    def test_rollback_to_savepoint_keeps_transaction_active(self) -> None:
        findings = scan_sql("START TRANSACTION; SAVEPOINT before_change; ROLLBACK TO SAVEPOINT before_change; ALTER TABLE users ADD COLUMN note TEXT;", "mysql").findings
        self.assertIn("MYSQL_DDL_IMPLICIT_COMMIT", [f.rule_id for f in findings])

    def test_non_ddl_inside_transaction_has_no_implicit_commit_warning(self) -> None:
        findings = scan_sql("START TRANSACTION; UPDATE users SET age = 20 WHERE id = 1; COMMIT;", "mysql").findings
        self.assertNotIn("MYSQL_DDL_IMPLICIT_COMMIT", [f.rule_id for f in findings])

    def test_temporary_table_ddl_is_not_reported_as_implicit_commit(self) -> None:
        findings = scan_sql("START TRANSACTION; CREATE TEMPORARY TABLE temp_work(id INT); DROP TEMPORARY TABLE temp_work; COMMIT;", "mysql").findings
        self.assertNotIn("MYSQL_DDL_IMPLICIT_COMMIT", [f.rule_id for f in findings])


class PostgreSQLAdapterTests(unittest.TestCase):
    def test_regular_create_index_warns_about_write_lock(self) -> None:
        self.assertIn("PG_INDEX_BUILD_LOCK", [f.rule_id for f in scan_sql("CREATE INDEX idx_users_email ON users(email);", "postgresql").findings])

    def test_concurrent_index_inside_transaction_is_high(self) -> None:
        findings = scan_sql("BEGIN; CREATE INDEX CONCURRENTLY idx_users_email ON users(email); COMMIT;", "postgresql").findings
        self.assertIn("PG_CONCURRENT_INDEX_IN_TRANSACTION", [f.rule_id for f in findings])

    def test_concurrent_index_after_commit_is_not_inside_transaction(self) -> None:
        findings = scan_sql("BEGIN; SELECT 1; COMMIT; CREATE INDEX CONCURRENTLY idx_users_email ON users(email);", "postgresql").findings
        self.assertNotIn("PG_CONCURRENT_INDEX_IN_TRANSACTION", [f.rule_id for f in findings])

    def test_rollback_to_savepoint_keeps_transaction_active(self) -> None:
        findings = scan_sql("BEGIN; SAVEPOINT before_change; ROLLBACK TO SAVEPOINT before_change; CREATE INDEX CONCURRENTLY idx_users_email ON users(email);", "postgresql").findings
        self.assertIn("PG_CONCURRENT_INDEX_IN_TRANSACTION", [f.rule_id for f in findings])

    def test_concurrent_index_outside_transaction_is_not_warned(self) -> None:
        findings = scan_sql("CREATE INDEX CONCURRENTLY idx_users_email ON users(email);", "postgresql").findings
        self.assertNotIn("PG_CONCURRENT_INDEX_IN_TRANSACTION", [f.rule_id for f in findings])
        self.assertNotIn("PG_INDEX_BUILD_LOCK", [f.rule_id for f in findings])

    def test_replication_role_change_is_high(self) -> None:
        self.assertIn("PG_TRIGGERS_OR_REPLICATION_ROLE_DISABLED", [f.rule_id for f in scan_sql("SET session_replication_role = replica;", "postgresql").findings])

    def test_postgres_rule_not_applied_to_mysql(self) -> None:
        self.assertNotIn("PG_TRIGGERS_OR_REPLICATION_ROLE_DISABLED", [f.rule_id for f in scan_sql("SET session_replication_role = replica;", "mysql").findings])


class CliTests(unittest.TestCase):
    def test_cli_fail_on_high(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            migration = Path(temp) / "001_bad.sql"
            migration.write_text("DELETE FROM users;", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = cli_main(["--dialect", "mysql", "--fail-on", "high", str(migration)])
            self.assertEqual(code, 1)
            self.assertIn("SQL_DELETE_WITHOUT_WHERE", output.getvalue())

    def test_fail_on_never_does_not_fail(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            migration = Path(temp) / "001_bad.sql"
            migration.write_text("DROP TABLE users;", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                code = cli_main(["--dialect", "mysql", "--fail-on", "never", str(migration)])
            self.assertEqual(code, 0)

    def test_cli_json_output(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            migration = Path(temp) / "001.sql"
            migration.write_text("SELECT 1;", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = cli_main(["--dialect", "postgresql", "--format", "json", str(migration)])
            self.assertEqual(code, 0)
            self.assertIn('"read_only": true', output.getvalue())

    @unittest.skipUnless(hasattr(Path, "symlink_to"), "Symlinks are unavailable on this platform.")
    def test_directory_scan_skips_symlinked_sql_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            migrations = root / "migrations"
            migrations.mkdir()
            outside = root / "outside.sql"
            outside.write_text("DROP TABLE private_data;", encoding="utf-8")
            (migrations / "linked.sql").symlink_to(outside)
            (migrations / "safe.sql").write_text("SELECT 1;", encoding="utf-8")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                code = cli_main(["--dialect", "mysql", str(migrations)])
            self.assertEqual(code, 0)
            self.assertIn("Files: 1", output.getvalue())


if __name__ == "__main__":
    unittest.main()
