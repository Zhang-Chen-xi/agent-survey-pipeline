#!/usr/bin/env python3
"""Migrate legacy literature JSON to the canonical v2 envelope.

Usage:
    python migrate_references.py --input references-legacy.json --output references-v2.json

Existing output files are preserved unless --force is explicitly supplied.
"""

import argparse

from literature_schema import LiteratureSchemaError, load_literature_data, write_literature_data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", "-i", required=True, help="Legacy or v2 literature JSON")
    parser.add_argument("--output", "-o", required=True, help="Destination v2 JSON")
    parser.add_argument("--force", action="store_true", help="Explicitly replace an existing output")
    args = parser.parse_args()

    data = load_literature_data(args.input)
    write_literature_data(args.output, data, overwrite=args.force)
    print(f"Migrated {len(data['papers'])} papers to schema v2.0: {args.output}")


if __name__ == "__main__":
    try:
        main()
    except (LiteratureSchemaError, FileExistsError) as exc:
        raise SystemExit(f"Migration failed: {exc}") from exc
