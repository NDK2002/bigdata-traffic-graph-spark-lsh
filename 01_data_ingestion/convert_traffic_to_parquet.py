"""Convert wide public traffic CSVs to long, Spark-friendly Parquet incrementally."""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq


SCHEMA = pa.schema([
    ("timestamp", pa.timestamp("us")),
    ("sensor_id", pa.string()),
    ("speed", pa.float64()),
])


def convert(source: Path, destination: Path, chunk_rows: int = 1000) -> dict:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp = destination.with_suffix(destination.suffix + ".tmp")
    temp.unlink(missing_ok=True)
    total_rows = total_sensors = 0
    writer = None
    try:
        for wide in pd.read_csv(source, index_col=0, chunksize=chunk_rows, low_memory=False):
            wide.index = pd.to_datetime(wide.index, errors="raise")
            wide.columns = wide.columns.map(str)
            nrows, nsensors = wide.shape
            if nsensors == 0:
                raise ValueError(f"No sensor columns found in {source}")
            if nrows == 0:
                continue
            non_num = [c for c in wide.columns if not pd.api.types.is_numeric_dtype(wide[c])]
            if non_num:
                wide = wide.copy()
                for c in non_num:
                    wide[c] = pd.to_numeric(wide[c], errors="coerce")
            # Build Arrow columns directly in row-major order to avoid a large
            # intermediate pandas melt and preserve the source float64 values.
            matrix = wide.to_numpy(dtype="float64", copy=False)
            ts_us = wide.index.to_numpy(dtype="datetime64[us]")
            table = pa.Table.from_arrays([
                pa.array(np.repeat(ts_us, nsensors), type=pa.timestamp("us")),
                pa.array(np.tile(wide.columns.to_numpy(dtype=str), nrows), type=pa.string()),
                pa.array(matrix.reshape(-1), type=pa.float64(), from_pandas=True),
            ], schema=SCHEMA)
            if writer is None:
                metadata = dict(table.schema.metadata or {})
                metadata.update({
                    b"source_file": source.name.encode(),
                    b"description": b"Long-format traffic speeds; one row per timestamp and sensor",
                    b"speed_unit": b"mph",
                })
                writer = pq.ParquetWriter(
                    temp,
                    table.schema.with_metadata(metadata),
                    compression="snappy",
                    coerce_timestamps="us",
                )
            writer.write_table(table, row_group_size=table.num_rows)
            total_rows += nrows
            total_sensors = nsensors
        if writer is None:
            raise ValueError(f"No records found in {source}")
        writer.close()
        writer = None
        temp.replace(destination)
    except Exception:
        if writer is not None:
            writer.close()
        temp.unlink(missing_ok=True)
        raise
    parquet = pq.ParquetFile(destination)
    return {
        "source": str(source), "output": str(destination),
        "source_time_rows": total_rows, "sensors": total_sensors,
        "expected_records": total_rows * total_sensors,
        "parquet_records": parquet.metadata.num_rows,
        "row_groups": parquet.metadata.num_row_groups,
        "size_bytes": destination.stat().st_size,
        "schema": str(parquet.schema_arrow),
    }


def default_data_dir() -> Path:
    project = Path(__file__).resolve().parents[1]
    for candidate in (project / "data", project.parent / "data"):
        if candidate.exists():
            return candidate
    return project.parent / "data" if project.name == "code" else project / "data"


def main() -> None:
    data_dir = default_data_dir()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input-dir", type=Path, default=data_dir / "raw")
    parser.add_argument("--output-dir", type=Path, default=data_dir / "interim")
    parser.add_argument("--chunk-rows", type=int, default=1000)
    args = parser.parse_args()
    if args.chunk_rows < 1:
        parser.error("--chunk-rows must be positive")
    for name in ("METR-LA", "PEMS-BAY"):
        result = convert(args.input_dir / f"{name}.csv", args.output_dir / f"{name.lower()}.parquet", args.chunk_rows)
        print(f"{result['source']} -> {result['output']}")
        print(f"  {result['parquet_records']:,} rows in {result['row_groups']} row groups; expected {result['expected_records']:,}; {result['size_bytes']:,} bytes")
        print(result["schema"])


if __name__ == "__main__":
    main()
