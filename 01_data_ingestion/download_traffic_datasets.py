"""Download checksummed METR-LA / PEMS-BAY inputs and DCRNN graph metadata."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import requests


ZENODO_API = "https://zenodo.org/api/records/5146275"
DCRNN_COMMIT = "602afd9d767d3aa1c9b3eac51710d6aeee12c227"
DCRNN_RAW = f"https://raw.githubusercontent.com/liyaguang/DCRNN/{DCRNN_COMMIT}/data/sensor_graph"
ZENODO_FILES = {"METR-LA.csv", "PEMS-BAY.csv", "PEMS-BAY-META.csv", "adj_mx_bay.pkl"}


def md5_file(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, destination: Path, expected_size: int | None = None,
             expected_md5: str | None = None, force: bool = False) -> None:
    has_check = expected_size is not None or bool(expected_md5)
    if destination.exists() and not force:
        if expected_size is not None and destination.stat().st_size != expected_size:
            raise ValueError(f"Existing file has wrong size: {destination}")
        if expected_md5 and md5_file(destination) != expected_md5:
            raise ValueError(f"Existing file checksum mismatch: {destination}")
        msg = f"Verified existing {destination}" if has_check else f"Existing {destination} (no checksum provided)"
        print(msg)
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".part")
    temporary.unlink(missing_ok=True)
    try:
        with requests.get(url, stream=True, timeout=(30, 180)) as response:
            response.raise_for_status()
            with temporary.open("wb") as output:
                for chunk in response.iter_content(1024 * 1024):
                    if chunk:
                        output.write(chunk)
        if expected_size is not None and temporary.stat().st_size != expected_size:
            raise ValueError(f"Downloaded size mismatch for {destination.name}")
        if expected_md5 and md5_file(temporary) != expected_md5:
            raise ValueError(f"Downloaded checksum mismatch for {destination.name}")
        temporary.replace(destination)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    msg = (
        f"Downloaded and verified {destination}"
        if has_check
        else f"Downloaded {destination} (no checksum provided)"
    )
    print(msg)


def default_data_dir() -> Path:
    project = Path(__file__).resolve().parents[1]
    for candidate in (project / "data", project.parent / "data"):
        if candidate.exists():
            return candidate
    return project.parent / "data" if project.name == "code" else project / "data"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=default_data_dir() / "raw")
    parser.add_argument("--ingestion-dir", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--force", action="store_true", help="Download again and replace existing files")
    args = parser.parse_args()

    record = requests.get(ZENODO_API, timeout=30)
    record.raise_for_status()
    files = {item["key"]: item for item in record.json()["files"]}
    missing = ZENODO_FILES - files.keys()
    if missing:
        raise RuntimeError(f"Zenodo record no longer contains expected files: {sorted(missing)}")
    for name in sorted(ZENODO_FILES):
        item = files[name]
        checksum = str(item.get("checksum") or "")
        algo, _, digest = checksum.partition(":")
        expected_md5 = digest if algo.lower() == "md5" and digest else None
        download(item["links"]["self"], args.raw_dir / name,
                 expected_size=item["size"], expected_md5=expected_md5,
                 force=args.force)

    # Official DCRNN sensor coordinates and METR-LA graph adjacency.
    download(f"{DCRNN_RAW}/graph_sensor_locations.csv",
             args.ingestion_dir / "graph_sensor_locations.csv", force=args.force)
    download(f"{DCRNN_RAW}/adj_mx.pkl", args.raw_dir / "adj_mx.pkl", force=args.force)


if __name__ == "__main__":
    main()
