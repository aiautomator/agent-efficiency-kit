"""Conservative SQL statement splitter that masks comments and string literals.

This is intentionally not a complete SQL parser. It handles common quoting and
comment forms so rules do not trigger on keywords inside comments or strings.
"""
from __future__ import annotations

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class SqlStatement:
    text: str
    line: int


_DOLLAR_TAG = re.compile(r"\$(?:[A-Za-z_][A-Za-z0-9_]*)?\$")


def split_sql(source: str, dialect: str | None = None) -> list[SqlStatement]:
    """Split SQL at semicolons outside common quoted/comment regions."""
    normalized = (dialect or "").lower().replace("-", "").replace("_", "")
    mysql_hash_comments = normalized in ("mysql", "mariadb")
    statements: list[SqlStatement] = []
    buf: list[str] = []
    line = 1
    start_line = 1
    i = 0
    state = "normal"
    block_depth = 0
    dollar_end = ""

    def append_masked(char: str) -> None:
        buf.append("\n" if char == "\n" else " ")

    def flush() -> None:
        nonlocal buf
        raw = "".join(buf)
        text = raw.strip()
        if text:
            leading = len(raw) - len(raw.lstrip())
            actual_line = start_line + raw[:leading].count("\n")
            statements.append(SqlStatement(text=text, line=actual_line))
        buf = []

    while i < len(source):
        ch = source[i]
        nxt = source[i + 1] if i + 1 < len(source) else ""

        if state == "line_comment":
            append_masked(ch)
            if ch == "\n":
                state = "normal"
                line += 1
            i += 1
            continue

        if state == "block_comment":
            if ch == "/" and nxt == "*":
                block_depth += 1
                append_masked(ch); append_masked(nxt)
                i += 2
                continue
            if ch == "*" and nxt == "/":
                block_depth -= 1
                append_masked(ch); append_masked(nxt)
                i += 2
                if block_depth == 0:
                    state = "normal"
                continue
            append_masked(ch)
            if ch == "\n":
                line += 1
            i += 1
            continue

        if state == "dollar":
            if source.startswith(dollar_end, i):
                for char in dollar_end:
                    append_masked(char)
                i += len(dollar_end)
                state = "normal"
                continue
            append_masked(ch)
            if ch == "\n":
                line += 1
            i += 1
            continue

        if state in ("single", "double", "backtick", "bracket"):
            closing = "]" if state == "bracket" else ("'" if state == "single" else ('"' if state == "double" else "`"))
            append_masked(ch)
            if ch == "\n":
                line += 1
            if ch == "\\" and state in ("single", "double") and i + 1 < len(source):
                append_masked(nxt)
                if nxt == "\n":
                    line += 1
                i += 2
                continue
            if ch == closing:
                if nxt == closing:
                    append_masked(nxt)
                    i += 2
                    continue
                state = "normal"
            i += 1
            continue

        # Normal state.
        if ch == "-" and nxt == "-":
            append_masked(ch); append_masked(nxt)
            state = "line_comment"
            i += 2
            continue
        if ch == "/" and nxt == "*":
            append_masked(ch); append_masked(nxt)
            state = "block_comment"
            block_depth = 1
            i += 2
            continue
        if ch == "#" and mysql_hash_comments:
            append_masked(ch)
            state = "line_comment"
            i += 1
            continue
        if ch == "'":
            append_masked(ch); state = "single"; i += 1; continue
        if ch == '"':
            append_masked(ch); state = "double"; i += 1; continue
        if ch == "`":
            append_masked(ch); state = "backtick"; i += 1; continue
        if ch == "[":
            append_masked(ch); state = "bracket"; i += 1; continue

        if ch == "$":
            match = _DOLLAR_TAG.match(source, i)
            if match:
                dollar_end = match.group(0)
                for char in dollar_end:
                    append_masked(char)
                state = "dollar"
                i = match.end()
                continue

        if ch == ";":
            flush()
            start_line = line
            i += 1
            continue

        buf.append(ch)
        if ch == "\n":
            line += 1
        i += 1

    # Unterminated quoted/comment content is conservatively masked to EOF.
    flush()
    return statements
