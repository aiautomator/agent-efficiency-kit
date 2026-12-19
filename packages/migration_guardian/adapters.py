"""Dialect-specific rules for MigrationGuardian's local static scanner."""
from __future__ import annotations

import re
from typing import Protocol

from .models import Finding
from .sql_lexer import SqlStatement


class DialectAdapter(Protocol):
    name: str

    def analyze(self, statements: list[SqlStatement]) -> list[Finding]: ...


def _finding(rule_id: str, severity: str, title: str, message: str,
             recommendation: str, statement: SqlStatement, dialect: str) -> Finding:
    return Finding(rule_id, severity, title, message, recommendation, statement.line, dialect)  # type: ignore[arg-type]


def _starts_transaction(sql: str) -> bool:
    return bool(re.match(r"^\s*(?:BEGIN\b|START\s+TRANSACTION\b)", sql, re.I))


def _ends_transaction(sql: str) -> bool:
    # ROLLBACK TO [SAVEPOINT] leaves the surrounding transaction active.
    return bool(
        re.match(r"^\s*(?:COMMIT\b|END(?:\s+(?:WORK|TRANSACTION))?\b)", sql, re.I)
        or re.match(r"^\s*ROLLBACK(?:\s+WORK)?(?:\s+AND\s+(?:NO\s+)?CHAIN)?\s*$", sql, re.I)
    )


def _mysql_implicit_commit_ddl(sql: str) -> bool:
    # Temporary table creation/removal is intentionally excluded; it does not
    # follow the usual MySQL DDL implicit-commit behavior.
    return bool(re.match(
        r"^\s*(?:ALTER\b|TRUNCATE\b|RENAME\b|CREATE\s+(?!TEMPORARY\b)|DROP\s+(?!TEMPORARY\b))",
        sql, re.I,
    ))


def _transaction_membership(statements: list[SqlStatement], dialect: str) -> list[bool]:
    """Return whether each statement occurs inside a tracked transaction."""
    active = False
    membership: list[bool] = []
    for statement in statements:
        sql = re.sub(r"\s+", " ", statement.text).strip()
        if _starts_transaction(sql):
            active = True
        membership.append(active)
        if _ends_transaction(sql):
            active = False
        elif dialect == "mysql" and active and _mysql_implicit_commit_ddl(sql):
            active = False
    return membership


class BaseAdapter:
    name = "base"

    def analyze(self, statements: list[SqlStatement]) -> list[Finding]:
        findings: list[Finding] = []
        for stmt in statements:
            sql = re.sub(r"\s+", " ", stmt.text).strip()

            if re.match(r"^DROP\s+(?:TEMPORARY\s+)?TABLE\b", sql, re.I):
                is_temporary = bool(re.match(r"^DROP\s+TEMPORARY\s+TABLE\b", sql, re.I))
                findings.append(_finding(
                    "SQL_DROP_TEMPORARY_TABLE" if is_temporary else "SQL_DROP_TABLE",
                    "low" if is_temporary else "critical",
                    "Drops a temporary table" if is_temporary else "Drops a table",
                    "This statement removes a temporary table and its session-scoped data." if is_temporary else
                    "This statement removes a table and its stored data. The impact may extend to dependent views, constraints, and application code.",
                    "Confirm the temporary data is no longer needed." if is_temporary else
                    "Confirm the target and backups. Prefer a staged deprecation and an explicitly reviewed recovery plan.",
                    stmt, self.name,
                ))
            elif re.match(r"^DROP\s+(DATABASE|SCHEMA)\b", sql, re.I):
                findings.append(_finding(
                    "SQL_DROP_DATABASE_SCHEMA", "critical", "Drops a database or schema",
                    "This statement can remove many objects and large amounts of data.",
                    "Do not run from an automated migration without explicit human review, verified backups, and a recovery plan.",
                    stmt, self.name,
                ))

            if re.match(r"^TRUNCATE\b", sql, re.I):
                findings.append(_finding(
                    "SQL_TRUNCATE", "critical", "Truncates table data",
                    "TRUNCATE removes all rows from the target table; rollback and identity behavior vary by engine and context.",
                    "Verify the target, backup/restore path, and whether a bounded DELETE is actually intended.",
                    stmt, self.name,
                ))

            if re.match(r"^DELETE\s+FROM\b", sql, re.I) and not re.search(r"\bWHERE\b", sql, re.I):
                findings.append(_finding(
                    "SQL_DELETE_WITHOUT_WHERE", "high", "DELETE has no WHERE clause",
                    "This DELETE appears to remove every row from its target table.",
                    "Add a reviewed predicate, or document and explicitly approve an intentional full-table deletion.",
                    stmt, self.name,
                ))

            if re.match(r"^UPDATE\b", sql, re.I) and re.search(r"\bSET\b", sql, re.I) and not re.search(r"\bWHERE\b", sql, re.I):
                findings.append(_finding(
                    "SQL_UPDATE_WITHOUT_WHERE", "high", "UPDATE has no WHERE clause",
                    "This UPDATE appears to modify every row from its target table.",
                    "Add a reviewed predicate, or explicitly approve the intended all-row update.",
                    stmt, self.name,
                ))

            if re.match(r"^ALTER\s+TABLE\b", sql, re.I) and re.search(r"\bDROP\s+(COLUMN|CONSTRAINT|FOREIGN\s+KEY|PRIMARY\s+KEY)\b", sql, re.I):
                findings.append(_finding(
                    "SQL_ALTER_DROP_COLUMN_OR_CONSTRAINT", "high", "ALTER TABLE removes a column or constraint",
                    "Removing a column or constraint can cause data loss or break dependent queries and application behavior.",
                    "Check callers and dependencies, deploy in stages where possible, and preserve a tested rollback or restore plan.",
                    stmt, self.name,
                ))

            if re.match(r"^ALTER\s+TABLE\b", sql, re.I) and re.search(r"\b(MODIFY\s+(?:COLUMN\s+)?|ALTER\s+(?:COLUMN\s+)?\S+\s+TYPE\b|TYPE\s+)", sql, re.I):
                findings.append(_finding(
                    "SQL_ALTER_COLUMN_TYPE", "medium", "Changes a column type",
                    "Type changes may fail on existing values, truncate or coerce data, rewrite a table, or hold locks.",
                    "Check existing values and conversion semantics on a copy; estimate lock and rewrite impact before deployment.",
                    stmt, self.name,
                ))
        return findings


class MySQLAdapter(BaseAdapter):
    name = "mysql"

    def analyze(self, statements: list[SqlStatement]) -> list[Finding]:
        findings = super().analyze(statements)
        in_transaction = _transaction_membership(statements, "mysql")
        for index, stmt in enumerate(statements):
            sql = re.sub(r"\s+", " ", stmt.text).strip()
            if re.match(r"^SET\s+(?:@@)?(?:(?:SESSION|LOCAL)\.)?FOREIGN_KEY_CHECKS\s*=\s*0\b", sql, re.I):
                findings.append(_finding(
                    "MYSQL_FOREIGN_KEY_CHECKS_DISABLED", "high", "Disables foreign-key checks",
                    "Foreign-key validation is disabled for subsequent operations in this session.",
                    "Avoid disabling referential checks in migrations. If absolutely required, validate all affected relationships before re-enabling them.",
                    stmt, self.name,
                ))
            if in_transaction[index] and _mysql_implicit_commit_ddl(sql):
                findings.append(_finding(
                    "MYSQL_DDL_IMPLICIT_COMMIT", "medium", "DDL may implicitly commit the transaction",
                    "This MySQL DDL statement commonly causes an implicit commit, so a surrounding transaction may not provide the expected rollback behavior.",
                    "Check the exact statement and MySQL version's transaction semantics. Do not rely on a surrounding transaction to undo DDL.",
                    stmt, self.name,
                ))
        return findings


class PostgreSQLAdapter(BaseAdapter):
    name = "postgresql"

    def analyze(self, statements: list[SqlStatement]) -> list[Finding]:
        findings = super().analyze(statements)
        in_transaction = _transaction_membership(statements, "postgresql")
        for index, stmt in enumerate(statements):
            sql = re.sub(r"\s+", " ", stmt.text).strip()
            if re.match(r"^SET\s+(?:SESSION\s+)?SESSION_REPLICATION_ROLE\s*=\s*REPLICA\b", sql, re.I) or re.search(r"\bDISABLE\s+TRIGGER\s+ALL\b", sql, re.I):
                findings.append(_finding(
                    "PG_TRIGGERS_OR_REPLICATION_ROLE_DISABLED", "high", "Disables trigger or replication safeguards",
                    "Disabling triggers or changing replication role can bypass trigger-based integrity and audit behavior.",
                    "Avoid bypassing triggers in routine migrations; document why it is needed and validate affected invariants explicitly.",
                    stmt, self.name,
                ))
            if re.match(r"^CREATE\s+(?:UNIQUE\s+)?INDEX\b", sql, re.I):
                if re.search(r"\bCONCURRENTLY\b", sql, re.I):
                    if in_transaction[index]:
                        findings.append(_finding(
                            "PG_CONCURRENT_INDEX_IN_TRANSACTION", "high", "Concurrent index build inside a transaction",
                            "PostgreSQL does not allow CREATE INDEX CONCURRENTLY to run inside a transaction block.",
                            "Run this statement outside an explicit transaction and handle its failure/invalid-index cleanup explicitly.",
                            stmt, self.name,
                        ))
                else:
                    findings.append(_finding(
                        "PG_INDEX_BUILD_LOCK", "medium", "Index build may block writes",
                        "A regular PostgreSQL CREATE INDEX acquires a lock that blocks writes to the table while the index is built.",
                        "For large or write-active tables, evaluate CREATE INDEX CONCURRENTLY and its operational trade-offs.",
                        stmt, self.name,
                    ))
        return findings


def get_adapter(dialect: str) -> DialectAdapter:
    normalized = dialect.lower().replace("-", "").replace("_", "")
    if normalized == "mysql":
        return MySQLAdapter()
    if normalized in ("postgres", "postgresql", "pgsql"):
        return PostgreSQLAdapter()
    raise ValueError(f"Unsupported dialect: {dialect}. Choose mysql or postgresql.")
