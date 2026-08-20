"""Create an interactive Plotly time-series plot from IMU CSV data."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Iterable

import plotly.graph_objects as go
from plotly.subplots import make_subplots


TIME_COLUMN = "Time"
GYRO_COLUMNS = ("Gyro_X", "Gyro_Y", "Gyro_Z")
ACCEL_COLUMNS = ("Accel_X", "Accel_Y", "Accel_Z")
COLORS = {"X": "#1677ff", "Y": "#e45756", "Z": "#2ca02c"}


def read_csv_data(input_path: Path) -> tuple[list[float], dict[str, list[float]]]:
    """Read time and sensor columns from a CSV file."""
    with input_path.open("r", newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise ValueError("CSV file has no header")

        required_columns = (TIME_COLUMN, *GYRO_COLUMNS, *ACCEL_COLUMNS)
        missing_columns = [column for column in required_columns if column not in reader.fieldnames]
        if missing_columns:
            raise ValueError(f"CSV is missing required columns: {', '.join(missing_columns)}")

        times: list[float] = []
        values = {column: [] for column in (*GYRO_COLUMNS, *ACCEL_COLUMNS)}
        for row_number, row in enumerate(reader, start=2):
            try:
                times.append(float(row[TIME_COLUMN]))
                for column in values:
                    values[column].append(float(row[column]))
            except (TypeError, ValueError) as error:
                raise ValueError(f"invalid numeric value on CSV line {row_number}") from error

    if not times:
        raise ValueError("CSV file contains no data rows")
    return times, values


def add_sensor_traces(
    figure: go.Figure,
    times: Iterable[float],
    values: dict[str, list[float]],
    columns: tuple[str, ...],
    row: int,
) -> None:
    for column in columns:
        axis = column[-1]
        figure.add_trace(
            go.Scattergl(
                x=times,
                y=values[column],
                mode="lines",
                name=column,
                line={"color": COLORS[axis], "width": 1},
            ),
            row=row,
            col=1,
        )


def create_figure(input_path: Path) -> go.Figure:
    times, values = read_csv_data(input_path)
    figure = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.1,
        subplot_titles=("Gyroscope", "Accelerometer"),
    )
    add_sensor_traces(figure, times, values, GYRO_COLUMNS, row=1)
    add_sensor_traces(figure, times, values, ACCEL_COLUMNS, row=2)
    figure.update_yaxes(title_text="Angular rate", row=1, col=1)
    figure.update_yaxes(title_text="Acceleration", row=2, col=1)
    figure.update_xaxes(title_text="Time (s)", row=2, col=1)
    figure.update_layout(
        title=f"IMU Sensor Data: {input_path.name}",
        template="plotly_white",
        hovermode="x unified",
        legend_title_text="Sensor axis",
        height=800,
        margin={"l": 70, "r": 30, "t": 90, "b": 60},
    )
    return figure


def resolve_output_path(input_path: Path, output_name: str | None) -> Path:
    if output_name is None:
        return input_path.with_suffix(".html")
    output_path = Path(output_name)
    return output_path if output_path.is_absolute() else input_path.parent / output_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Plot IMU CSV data against time using Plotly.")
    parser.add_argument("--input", required=True, type=Path, help="Input IMU CSV file")
    parser.add_argument("--output", help="Output HTML filename or path")
    parser.add_argument("--show", action="store_true", help="Open the interactive plot in a browser")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if not args.input.is_file():
        raise SystemExit(f"Input file not found: {args.input}")

    output_path = resolve_output_path(args.input, args.output)
    try:
        figure = create_figure(args.input)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        figure.write_html(output_path, include_plotlyjs=True, auto_open=args.show)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Unable to plot {args.input}: {error}") from error

    print(f"Wrote interactive plot to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())