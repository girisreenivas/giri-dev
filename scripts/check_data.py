#!/usr/bin/env python3
"""Schema check for giri.dev.

Every data/<name>.json file must parse and match scripts/schemas/<name>.schema.json
(JSON Schema 2020-12). A data file without a schema fails, so a new data format
arrives together with its contract. A schema can also name a field that must be
unique across an array with "x-uniqueBy", such as a project's slug.

Needs the jsonschema package: pip install -r scripts/requirements-data.txt
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from jsonschema.exceptions import SchemaError

from sitefiles import ROOT, report, summary

DATA_DIR = ROOT / "data"
SCHEMA_DIR = ROOT / "scripts" / "schemas"


def json_path(parts: Any) -> str:
    out = "$"
    for part in parts:
        out += f"[{part}]" if isinstance(part, int) else f".{part}"
    return out


def load(path: Path) -> tuple[Any, tuple[int, str] | None]:
    """The parsed file, or the line and text of the parse error."""
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except json.JSONDecodeError as exc:
        return None, (exc.lineno, f"not valid JSON: {exc.msg} (line {exc.lineno}, column {exc.colno})")


def duplicates(data: Any, field: str | None) -> list[Any]:
    if not field or not isinstance(data, list):
        return []
    seen: set[Any] = set()
    repeated: list[Any] = []
    for item in data:
        value = item.get(field) if isinstance(item, dict) else None
        if not isinstance(value, (str, int, float, bool)):
            continue
        if value in seen and value not in repeated:
            repeated.append(value)
        seen.add(value)
    return repeated


def main() -> int:
    failures = 0
    rows: list[str] = []

    schemas: dict[str, dict] = {}
    for schema_path in sorted(SCHEMA_DIR.glob("*.schema.json")):
        rel = schema_path.relative_to(ROOT).as_posix()
        schema, error = load(schema_path)
        if error:
            report("error", f"{rel} is {error[1]}", file=rel, line=error[0], title="Schema check")
            failures += 1
            continue
        try:
            Draft202012Validator.check_schema(schema)
        except SchemaError as exc:
            report("error", f"{rel} is not a valid JSON Schema: {exc.message}", file=rel, title="Schema check")
            failures += 1
            continue
        schemas[schema_path.name.removesuffix(".schema.json")] = schema

    data_files = sorted(DATA_DIR.glob("*.json")) if DATA_DIR.is_dir() else []
    for data_path in data_files:
        rel = data_path.relative_to(ROOT).as_posix()
        name = data_path.stem
        if name not in schemas:
            report(
                "error",
                f"{rel} has no schema. Add scripts/schemas/{name}.schema.json in the same pull request.",
                file=rel,
                title="Schema check",
            )
            failures += 1
            rows.append(f"| `{rel}` | no schema |")
            continue
        data, error = load(data_path)
        if error:
            report("error", f"{rel} is {error[1]}", file=rel, line=error[0], title="Schema check")
            failures += 1
            rows.append(f"| `{rel}` | not valid JSON |")
            continue
        schema = schemas[name]
        problems = [
            f"{json_path(err.absolute_path)}: {err.message}"
            for err in sorted(Draft202012Validator(schema).iter_errors(data), key=lambda e: list(map(str, e.absolute_path)))
        ]
        field = schema.get("x-uniqueBy")
        problems += [f"{field} '{value}' appears more than once, and it must be unique" for value in duplicates(data, field)]
        for problem in problems:
            report("error", problem, file=rel, title="Schema check")
        failures += len(problems)
        count = f"{len(data)} entries" if isinstance(data, list) else "1 object"
        rows.append(f"| `{rel}` | {count}, " + ("matches its schema" if not problems else f"{len(problems)} problems") + " |")

    lines = ["### Data schema", ""]
    if not data_files:
        lines.append(f"No data files yet. {len(schemas)} schemas are ready in `scripts/schemas/`.")
    else:
        lines += ["| File | Result |", "| --- | --- |", *rows]
    summary("\n".join(lines))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
