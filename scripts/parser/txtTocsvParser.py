"""Convert whitespace-separated sensor data text files to CSV."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Optional, TextIO


def read_header(stream: TextIO) -> Optional[list[str]]:
    """Read the first non-empty comment line as the CSV header, if present."""
    while True:
        line = stream.readline()
        if not line:
            return None
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#"):
            return stripped[1:].split()
        stream.seek(stream.tell() - len(line))
        return None


def parse_txt(input_path: Path, output_path: Path) -> int:
    """Convert a whitespace-separated text file and return rows written."""
    with input_path.open("r", encoding="utf-8", errors="replace", newline="") as stream:
        header = read_header(stream)
        first_data_line = stream.readline() if header is None else ""

        rows = []
        expected_columns = len(header) if header else None
        pending_lines = [first_data_line] if first_data_line else []
        pending_lines.extend(stream)
        for line_number, line in enumerate(pending_lines, start=2 if header else 1):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            values = stripped.split()
            if expected_columns is None:
                expected_columns = len(values)
                header = [f"column_{index:02d}" for index in range(1, expected_columns + 1)]
            if len(values) != expected_columns:
                raise ValueError(
                    f"line {line_number} has {len(values)} columns; expected {expected_columns}"
                )
            rows.append(values)

    if header is None:
        raise ValueError("input file contains no data rows")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as output_stream:
        writer = csv.writer(output_stream)
        writer.writerow(header)
        writer.writerows(rows)
    return len(rows)


def resolve_output_path(input_path: Path, output_name: Optional[str]) -> Path:
    """Place relative output names beside the input and default to CSV."""
    if output_name is None:
        return input_path.with_suffix(".csv")
    output_path = Path(output_name)
    return output_path if output_path.is_absolute() else input_path.parent / output_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Convert whitespace-separated text data to CSV.")
    parser.add_argument("--input", required=True, type=Path, help="Input text file")
    parser.add_argument("--output", type=str, help="Output filename or path; relative names stay beside the input")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if not args.input.is_file():
        raise SystemExit(f"Input file not found: {args.input}")

    output_path = resolve_output_path(args.input, args.output)
    try:
        row_count = parse_txt(args.input, output_path)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Unable to parse {args.input}: {error}") from error

    print(f"Wrote {row_count} data rows to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())