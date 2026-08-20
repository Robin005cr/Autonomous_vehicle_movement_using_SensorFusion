"""Convert RINEX 3 navigation data to CSV."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional, TextIO


NAVIGATION_RECORD_LINES = {
    "G": 8,  # GPS
    "E": 8,  # Galileo
    "C": 8,  # BeiDou
    "J": 8,  # QZSS
    "I": 8,  # NavIC/IRNSS
    "R": 4,  # GLONASS
    "S": 4,  # SBAS
}
FIELDS_PER_LINE = 4
MAX_PARAMETERS = 31


def parse_field(field: str) -> Optional[float]:
    """Parse one 19-character RINEX field, including Fortran exponents."""
    value = field.strip()
    if not value:
        return None
    return float(value.replace("D", "E").replace("d", "e"))


def parse_values(line: str, start: int = 4) -> list[Optional[float]]:
    """Read the four fixed-width values on a RINEX navigation line."""
    return [parse_field(line[start + index * 19 : start + (index + 1) * 19]) for index in range(FIELDS_PER_LINE)]


def read_header(stream: TextIO) -> tuple[list[str], str]:
    """Read the RINEX header and return its lines and declared file type."""
    header_lines = []
    file_type = ""
    for line in stream:
        header_lines.append(line.rstrip("\r\n"))
        if len(line) >= 21 and line[20] in {"N", "O"}:
            file_type = line[20]
        if "END OF HEADER" in line:
            return header_lines, file_type
    raise ValueError("RINEX header does not contain END OF HEADER")


def parse_epoch(line: str) -> tuple[str, str]:
    """Extract satellite identifier and ISO-formatted epoch from a record."""
    parts = line[:23].split()
    if len(parts) < 7:
        raise ValueError(f"Invalid navigation epoch line: {line.rstrip()}")
    satellite = parts[0]
    year, month, day, hour, minute = (int(part) for part in parts[1:6])
    second = float(parts[6])
    epoch = datetime(year, month, day, hour, minute, int(second)).isoformat()
    if second != int(second):
        epoch = f"{epoch}.{int(round((second - int(second)) * 1_000_000)):06d}"
    return satellite, epoch


def iter_navigation_records(stream: TextIO) -> Iterable[tuple[str, str, list[Optional[float]]]]:
    """Yield satellite, epoch, and flattened values for each navigation record."""
    while True:
        line = stream.readline()
        if not line:
            return
        if not line.strip():
            continue

        satellite, epoch = parse_epoch(line)
        record_line_count = NAVIGATION_RECORD_LINES.get(satellite[0])
        if record_line_count is None:
            raise ValueError(f"Unsupported navigation constellation: {satellite}")

        values = parse_values(line, start=23)
        for _ in range(record_line_count - 1):
            continuation = stream.readline()
            if not continuation:
                raise ValueError(f"Truncated navigation record for {satellite} at {epoch}")
            values.extend(parse_values(continuation))
        yield satellite, epoch, values[:MAX_PARAMETERS]


def parse_rinex(input_path: Path, output_path: Path) -> int:
    """Convert a RINEX navigation file and return the number of records written."""
    with input_path.open("r", encoding="ascii", errors="replace") as stream:
        _, file_type = read_header(stream)
        if file_type not in {"", "N"}:
            raise ValueError(f"{input_path.name} is not a RINEX navigation file")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        field_names = [f"parameter_{index:02d}" for index in range(1, MAX_PARAMETERS + 1)]
        with output_path.open("w", newline="", encoding="utf-8") as output_stream:
            writer = csv.writer(output_stream)
            writer.writerow(["satellite", "epoch", *field_names])
            record_count = 0
            for satellite, epoch, values in iter_navigation_records(stream):
                writer.writerow([satellite, epoch, *values])
                record_count += 1
    return record_count


def resolve_output_path(input_path: Path, output_name: Optional[str]) -> Path:
    """Place relative output names beside the input and default to CSV."""
    if output_name is None:
        return input_path.with_suffix(".csv")
    output_path = Path(output_name)
    return output_path if output_path.is_absolute() else input_path.parent / output_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Convert a RINEX navigation file to CSV.")
    parser.add_argument("--input", required=True, type=Path, help="Input RINEX navigation file")
    parser.add_argument("--output", type=str, help="Output filename or path; relative names stay beside the input")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    input_path = args.input
    if not input_path.is_file():
        raise SystemExit(f"Input file not found: {input_path}")

    output_path = resolve_output_path(input_path, args.output)
    try:
        record_count = parse_rinex(input_path, output_path)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Unable to parse {input_path}: {error}") from error

    print(f"Wrote {record_count} navigation records to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())