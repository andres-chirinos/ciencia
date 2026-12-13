"""Deterministic attester for Attested Computations with runtime: duckdb.

Verifies receipts produced by `src/biblio_okf/bolivia_analytics.py` against
the sanctioned SQL declared in an OKF v0.3 / ODKN v0.4 `Attested Computation`:

  1. Structural integrity: the receipt carries a non-empty `executed_sql`
     string, a non-negative integer `row_count`, and a list of `columns`.
  2. Provenance: `receipt["executed_sql"]` equals the concept's sanctioned SQL
     after stripping SQL comments, collapsing whitespace, trimming trailing
     semicolons, and uppercasing SQL keywords. Named parameters (`@name`) are
     compared symbolically; binding is enforced by the DuckDB executor.
  3. Optional fidelity: when `claimed_value` is provided, verifies it against
     `receipt["result"]` or the first cell of `receipt["rows"]`.

Returns a verdict dict:
  {"ok": bool, "reason": str | None, "details": {...}}

Never uses an LLM. Never makes network calls. Safe to run consumer-side.
"""

from __future__ import annotations

import re
from typing import Any

_COMMENT_LINE = re.compile(r"--[^\n]*")
_COMMENT_BLOCK = re.compile(r"/\*.*?\*/", flags=re.DOTALL)
_WHITESPACE = re.compile(r"\s+")
_KEYWORDS = frozenset({
    "SELECT",
    "FROM",
    "WHERE",
    "GROUP",
    "BY",
    "ORDER",
    "HAVING",
    "JOIN",
    "LEFT",
    "RIGHT",
    "INNER",
    "OUTER",
    "ON",
    "AS",
    "AND",
    "OR",
    "NOT",
    "IN",
    "IS",
    "NULL",
    "ASC",
    "DESC",
    "SUM",
    "COUNT",
    "AVG",
    "MIN",
    "MAX",
    "CASE",
    "WHEN",
    "THEN",
    "ELSE",
    "END",
    "WITH",
    "UNION",
    "ALL",
    "DISTINCT",
    "LIMIT",
    "OFFSET",
    "COALESCE",
})


def _canonicalize(sql: str) -> str:
    """Strip SQL comments, collapse whitespace, trim trailing semicolons, uppercase keywords."""
    cleaned = _COMMENT_BLOCK.sub(" ", sql)
    cleaned = _COMMENT_LINE.sub(" ", cleaned)
    cleaned = _WHITESPACE.sub(" ", cleaned).strip().rstrip(";").strip()

    def _upper_kw(match: re.Match[str]) -> str:
        word = match.group(0)
        return word.upper() if word.upper() in _KEYWORDS else word

    return re.sub(r"[A-Za-z_][A-Za-z_0-9]*", _upper_kw, cleaned)


def _extract_first_cell(receipt: dict[str, Any]) -> tuple[bool, Any]:
    """Extract the first cell from `receipt['result']` or `receipt['rows']`."""
    if "result" in receipt and receipt["result"] is not None:
        result = receipt["result"]
        if isinstance(result, list):
            if not result:
                return False, None
            first = result[0]
            if isinstance(first, dict):
                return (True, next(iter(first.values()))) if first else (False, None)
            if isinstance(first, (list, tuple)):
                return (True, first[0]) if first else (False, None)
            return True, first
        return True, result

    rows = receipt.get("rows")
    if isinstance(rows, list) and rows:
        first_row = rows[0]
        if isinstance(first_row, dict) and first_row:
            return True, next(iter(first_row.values()))
        if isinstance(first_row, (list, tuple)) and first_row:
            return True, first_row[0]
    return False, None


def attest(
    *,
    sanctioned_sql: str,
    receipt: dict[str, Any],
    claimed_value: Any = None,
) -> dict[str, Any]:
    """Verify a DuckDB execution receipt against a sanctioned SQL computation.

    Args:
      sanctioned_sql: SQL string from the concept's `# Computation` fence.
      receipt:        Dict returned by the executor, expected to carry
                      `executed_sql`, `row_count`, and `columns`.
      claimed_value:  Optional scalar value displayed to the caller to verify
                      against `receipt["result"]` / `receipt["rows"]`.

    Returns:
      Verdict dict with keys `ok` (bool), `reason` (str | None), and `details`.
    """
    if not isinstance(receipt, dict):
        return {
            "ok": False,
            "reason": "receipt must be a mapping",
            "details": {"type": type(receipt).__name__},
        }

    executed = receipt.get("executed_sql")
    if not isinstance(executed, str) or not executed.strip():
        return {
            "ok": False,
            "reason": "receipt is missing executed_sql",
            "details": {"receipt_keys": sorted(receipt)},
        }

    row_count = receipt.get("row_count")
    if isinstance(row_count, bool) or not isinstance(row_count, int) or row_count < 0:
        return {
            "ok": False,
            "reason": "receipt is missing valid non-negative integer row_count",
            "details": {"row_count": row_count},
        }

    columns = receipt.get("columns")
    if not isinstance(columns, list) or not all(isinstance(c, str) and c for c in columns):
        return {
            "ok": False,
            "reason": "receipt is missing valid columns list",
            "details": {"columns": columns},
        }

    can_sanctioned = _canonicalize(sanctioned_sql)
    can_executed = _canonicalize(executed)
    if can_sanctioned != can_executed:
        return {
            "ok": False,
            "reason": "executed SQL does not match sanctioned computation",
            "details": {
                "sanctioned_canonical": can_sanctioned,
                "executed_canonical": can_executed,
            },
        }

    if claimed_value is not None:
        has_cell, first_cell = _extract_first_cell(receipt)
        if not has_cell:
            return {
                "ok": False,
                "reason": "receipt is missing result/rows to verify claimed_value",
                "details": {},
            }
        if first_cell != claimed_value:
            return {
                "ok": False,
                "reason": "claimed value does not match receipt result",
                "details": {"claimed": claimed_value, "receipt_first_cell": first_cell},
            }

    return {
        "ok": True,
        "reason": None,
        "details": {"row_count": row_count, "columns": columns},
    }
