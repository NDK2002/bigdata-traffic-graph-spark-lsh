"""Compare exact top-k neighbor identities for saved paired raw/clean windows."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np


def exact_neighbors(base: np.ndarray, query: np.ndarray, k: int) -> np.ndarray:
    base_f64 = base if base.dtype == np.float64 else base.astype(np.float64)
    distances = np.sum((base_f64 - query.astype(np.float64)) ** 2, axis=1)
    return np.lexsort((np.arange(len(base_f64)), distances))[:k]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paired-dir", required=True)
    parser.add_argument("--k", type=int, default=10)
    args = parser.parse_args()
    directory = Path(args.paired_dir)
    detail_path = directory / "neighbor_agreement.csv"
    summary_path = directory / "neighbor_agreement_summary.json"
    if detail_path.exists() or summary_path.exists():
        parser.error("Neighbor agreement output already exists")
    with (directory / "metadata.json").open(encoding="utf-8") as stream:
        metadata = json.load(stream)
    with (directory / "selected_windows.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    count = metadata["n_base"] + metadata["n_queries"]
    split_mode = metadata.get("split_mode", "random")
    n_rows = len(rows)
    if split_mode == "temporal":
        if n_rows < count or not 1 <= args.k <= metadata["n_base"]:
            raise ValueError("Selected window count or k is invalid")
    elif n_rows != count or not 1 <= args.k <= metadata["n_base"]:
        raise ValueError("Selected window count or k is invalid")
    keys = [(r["sensor_id"], r["start_ts"], r["end_ts"]) for r in rows]
    if len(set(keys)) != n_rows:
        raise ValueError("Duplicate window keys")
    raw = np.asarray([json.loads(r["raw_values"]) for r in rows], dtype=np.float32)
    clean = np.asarray([json.loads(r["clean_values"]) for r in rows], dtype=np.float32)
    if raw.shape != (n_rows, metadata["window"]) or clean.shape != raw.shape:
        raise ValueError("Invalid vector dimensions")
    if not np.isfinite(raw).all() or not np.isfinite(clean).all():
        raise ValueError("Vectors must be finite")
    if split_mode == "temporal":
        roles = {r["role"] for r in rows}
        if not roles <= {"base", "query", "buffer"}:
            raise ValueError(f"Unexpected window roles: {sorted(roles)}")
        query_ids = np.asarray([i for i, r in enumerate(rows) if r["role"] == "query"], dtype=np.int64)
        base_ids = np.asarray([i for i, r in enumerate(rows) if r["role"] == "base"], dtype=np.int64)
        if len(query_ids) != metadata["n_queries"] or len(base_ids) != metadata["n_base"]:
            raise ValueError("Saved query/base counts do not match metadata")
    else:
        order = np.random.default_rng(metadata["seed"]).permutation(count)
        query_ids, base_ids = order[:metadata["n_queries"]], order[metadata["n_queries"]:]
        if any(rows[i]["role"] != "query" for i in query_ids) or any(rows[i]["role"] != "base" for i in base_ids):
            raise ValueError("Saved query/base roles do not match the recorded seed")
    raw_base, clean_base = raw[base_ids].astype(np.float64), clean[base_ids].astype(np.float64)
    details = []
    for i in query_ids:
        raw_neighbors = exact_neighbors(raw_base, raw[i], args.k)
        clean_neighbors = exact_neighbors(clean_base, clean[i], args.k)
        shared = len(set(raw_neighbors) & set(clean_neighbors))
        details.append({
            "sensor_id": rows[i]["sensor_id"], "start_ts": rows[i]["start_ts"], "end_ts": rows[i]["end_ts"],
            "query_changed": bool(np.any(raw[i] != clean[i])), "shared_neighbors": shared,
            "neighbor_overlap": shared / args.k,
        })
    summary = {
        "k": args.k, "n_base": len(base_ids), "n_queries": len(query_ids),
        "changed_base_windows": int(np.any(raw_base != clean_base, axis=1).sum()),
        "changed_query_windows": sum(row["query_changed"] for row in details),
        "queries_with_changed_neighbor_set": sum(row["shared_neighbors"] < args.k for row in details),
        "mean_neighbor_overlap": sum(row["neighbor_overlap"] for row in details) / len(details),
        "tie_break": "base position in the seeded permutation",
        "warning": "Raw zero sentinels are not valid speeds; this is an exploratory sensitivity analysis."
                   if metadata.get("raw_keep_zero") else
                   "Selection excludes raw windows containing zeros and is not representative of all windows.",
    }
    with detail_path.open("x", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(details[0]))
        writer.writeheader()
        writer.writerows(details)
    with summary_path.open("x", encoding="utf-8") as stream:
        json.dump(summary, stream, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
