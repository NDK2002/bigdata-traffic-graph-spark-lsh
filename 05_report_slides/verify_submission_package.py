"""Kiểm tra cổng cuối cùng trước khi nộp gói bài lên Google Drive (Giai đoạn 4 - Bước 4.3).

Cách chạy (từ thư mục gốc repo `Đồ án/`):
    python -B 05_report_slides/verify_submission_package.py
    python -B 05_report_slides/verify_submission_package.py --skip-tests
    python -B 05_report_slides/verify_submission_package.py --require-videos

Mã thoát:
    0 nếu tất cả hạng mục kiểm tra kỹ thuật PASS (và đủ 2 video khi truyền --require-videos).
    1 nếu có bất kỳ hạng mục FAIL nào.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUBMISSION_DIR = ROOT / "Nộp đồ án cuối kỳ - Nhóm 11"
CODE_MODULES = (
    "01_data_ingestion",
    "02_pyspark_gigo",
    "03_benchmarks_similarity",
    "04_hcm_dashboard",
)
CODE_ROOT_FILES = ("requirements.txt",)
FORBIDDEN_SLIDE_TOKENS = (
    "[T3]",
    "[K7]",
    "[D1–D3]",
    "PR #10",
    "48f5357",
    "Issue #14",
    "[Trình bày:",
    "Chờ nghiệm thu",
    "Hoàng Cao Sơn",
    "81,7 MiB",
    "3.504 MB",
    "d05ebc49",
)
TEAM_MEMBERS = (
    "Trần Hoàng Hôn",
    "Nguyễn Duy Khang",
    "Phạm Thành Trung",
    "Vũ Văn Duy",
)
JUNK_PATTERNS = ("__pycache__", ".pyc", ".pyo", ".tmp", ".DS_Store", "Thumbs.db")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_video_duration_minutes(path: Path) -> float | None:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return None
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return None
    try:
        return float(proc.stdout.strip()) / 60.0
    except ValueError:
        return None


def is_ignored_repo_path(path: Path) -> bool:
    parts = set(path.parts)
    if "__pycache__" in parts or ".pytest_cache" in parts:
        return True
    if path.suffix in (".pyc", ".pyo", ".tmp") or path.name.startswith("~$"):
        return True
    return False


def check_structure(sub: Path) -> tuple[bool, str]:
    required_dirs = [
        sub / "01 Quyển",
        sub / "02 Trình bày",
        sub / "03 Sản phẩm" / "1. Bộ data + code" / "code",
        sub / "03 Sản phẩm" / "1. Bộ data + code" / "data",
        sub / "03 Sản phẩm" / "2. Video demo sản phẩm",
    ]
    missing = [str(d.relative_to(sub)) for d in required_dirs if not d.is_dir()]
    old_wrong_dir = sub / "03 Sản phẩm" / "2. Video trình bày"
    if old_wrong_dir.exists():
        missing.append("Vẫn còn thư mục tên cũ '03 Sản phẩm/2. Video trình bày'")
    if missing:
        return False, "; ".join(missing)
    return True, "Đủ 3 hạng mục chuẩn (01 Quyển, 02 Trình bày, 03 Sản phẩm/1. Bộ data + code + 2. Video demo sản phẩm)"


def check_junk_and_locks(sub: Path) -> tuple[str, str]:
    junk: list[str] = []
    locks: list[str] = []
    bench_tmp = sub / "03 Sản phẩm" / "1. Bộ data + code" / "data" / "interim" / "bench" / "tmp"
    if bench_tmp.exists():
        junk.append(str(bench_tmp.relative_to(sub)))

    for p in sub.rglob("*"):
        rel = str(p.relative_to(sub))
        if p.name.startswith("~$"):
            locks.append(rel)
            continue
        if p.name in ("__pycache__", ".DS_Store", "Thumbs.db") or p.suffix in (".pyc", ".pyo", ".tmp"):
            junk.append(rel)

    if junk:
        return "FAIL", f"Phát hiện {len(junk)} tệp/thư mục rác: {', '.join(junk[:5])}"
    if locks:
        return "WARN", f"Phát hiện tệp khóa Office đang mở (cần đóng Word/PowerPoint trước khi tải lên Drive): {', '.join(locks)}"
    return "PASS", "0 __pycache__, 0 tệp tạm/bench/tmp, 0 tệp khóa Office (~$)"


def check_data_inputs(sub: Path) -> tuple[bool, str]:
    data = sub / "03 Sản phẩm" / "1. Bộ data + code" / "data"
    missing = []
    for csv_name, stem in (("METR-LA.csv", "metr_la"), ("PEMS-BAY.csv", "pems_bay")):
        raw_parts = (data / "interim" / f"{stem}_sample.parquet").glob("*/*.parquet")
        raw_file = data / "interim" / f"{stem.replace('_', '-')}.parquet"
        clean_parts = (data / "interim" / f"{stem}_cleaned.parquet").glob("*/*.parquet")
        for path in (data / "raw" / csv_name, data / "interim" / f"{stem}_cleaned_gigo_report.json"):
            if not path.is_file() or not path.stat().st_size:
                missing.append(str(path.relative_to(data)))
        if not (raw_file.is_file() and raw_file.stat().st_size) and not any(p.stat().st_size for p in raw_parts):
            missing.append(f"Parquet thô {stem}")
        if not any(p.stat().st_size for p in clean_parts):
            missing.append(f"Parquet sạch {stem}")
    if missing:
        return False, "Thiếu đầu vào trong gói: " + ", ".join(missing)
    return True, "Có CSV thô, Parquet thô/sạch và báo cáo GIGO cho cả hai bộ"


def check_parity(repo: Path, sub: Path) -> tuple[bool, str]:
    pairs = [
        (repo / "Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx", sub / "01 Quyển" / "Báo cáo Đồ án - Nhóm 11.docx"),
        (repo / "Khung Báo cáo Đồ án Phân tích dữ liệu lớn.pdf", sub / "01 Quyển" / "Báo cáo Đồ án - Nhóm 11.pdf"),
        (repo / "Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx", sub / "02 Trình bày" / "Slide Báo cáo Đồ án - Nhóm 11.pptx"),
    ]
    sub_code = sub / "03 Sản phẩm" / "1. Bộ data + code" / "code"
    for f in CODE_ROOT_FILES:
        pairs.append((repo / f, sub_code / f))

    mismatches: list[str] = []
    sub_readme = sub_code / "README.md"
    if not sub_readme.is_file() or sub_readme.stat().st_size == 0:
        mismatches.append("Thiếu hoặc rỗng: 03 Sản phẩm\\1. Bộ data + code\\code\\README.md")
    checked = 0
    for src, dst in pairs:
        if not src.exists() or not dst.exists():
            mismatches.append(f"Thiếu {src.name} hoặc {dst.name}")
            continue
        checked += 1
        if sha256_file(src) != sha256_file(dst):
            mismatches.append(f"Lệch SHA-256: {dst.relative_to(sub)}")

    for mod in CODE_MODULES:
        src_mod = repo / mod
        dst_mod = sub_code / mod
        src_files = {
            p.relative_to(src_mod): p
            for p in src_mod.rglob("*")
            if p.is_file() and not is_ignored_repo_path(p)
        }
        dst_files = {
            p.relative_to(dst_mod): p
            for p in dst_mod.rglob("*")
            if p.is_file() and not is_ignored_repo_path(p)
        }
        for rel in sorted(set(src_files) | set(dst_files)):
            if rel not in dst_files:
                mismatches.append(f"Thiếu trong gói nộp: {mod}/{rel}")
            elif rel not in src_files:
                mismatches.append(f"Tệp thừa trong gói nộp: {mod}/{rel}")
            else:
                checked += 1
                left, right = src_files[rel], dst_files[rel]
                if sha256_file(left) != sha256_file(right):
                    if mod == "01_data_ingestion" and rel == Path("graph_sensor_locations.csv"):
                        if left.read_bytes().replace(b"\r\n", b"\n") == right.read_bytes().replace(b"\r\n", b"\n"):
                            continue
                    mismatches.append(f"Lệch SHA-256: {mod}/{rel}")

    if mismatches:
        return False, f"{len(mismatches)} sai lệch: {'; '.join(mismatches[:5])}"
    return True, f"Khớp {checked} tệp (DOCX, PDF, PPTX, 4 phân hệ code, requirements; CSV tọa độ chấp nhận LF/CRLF)"


def check_report_docx_pdf(sub: Path) -> tuple[bool, str]:
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    from populate_report_docx import verify_docx_toc_integrity

    docx_path = sub / "01 Quyển" / "Báo cáo Đồ án - Nhóm 11.docx"
    pdf_path = sub / "01 Quyển" / "Báo cáo Đồ án - Nhóm 11.pdf"

    stats = verify_docx_toc_integrity(docx_path)
    if stats["bookmark_errors"] or stats["ref_errors"] or stats["missing_toc_bookmarks"]:
        return False, f"DOCX còn lỗi TOC/Bookmark: {stats}"

    try:
        import pymupdf
    except ImportError:
        import fitz as pymupdf  # type: ignore

    doc = pymupdf.open(str(pdf_path))
    n_pages = len(doc)
    err_pages = []
    for i, page in enumerate(doc, 1):
        txt = page.get_text()
        if "Error! Bookmark not defined" in txt or "Reference source not found" in txt:
            err_pages.append(i)
    doc.close()

    if n_pages <= 40:
        return False, f"PDF chỉ có {n_pages} trang (yêu cầu > 40 trang)"
    if err_pages:
        return False, f"PDF có lỗi bookmark/ref tại các trang: {err_pages}"

    return True, (
        f"DOCX & PDF hợp lệ: {n_pages} trang (> 40), "
        f"{stats['defined_toc_bookmarks']} bookmark TOC hợp lệ, 0 lỗi bookmark/ref"
    )


def check_slides_pptx(sub: Path) -> tuple[bool, str]:
    from pptx import Presentation

    pptx_path = sub / "02 Trình bày" / "Slide Báo cáo Đồ án - Nhóm 11.pptx"
    prs = Presentation(str(pptx_path))
    n_slides = len(prs.slides)
    if not (25 <= n_slides <= 30):
        return False, f"Số slide là {n_slides} (yêu cầu 25–30 slide)"

    missing_notes = []
    forbidden_hits = []
    member_counts = {m: 0 for m in TEAM_MEMBERS}

    for idx, slide in enumerate(prs.slides, 1):
        parts = []
        for sh in slide.shapes:
            if sh.has_text_frame:
                parts.append(sh.text_frame.text)
            if sh.has_table:
                for row in sh.table.rows:
                    for cell in row.cells:
                        parts.append(cell.text)
        text = "\n".join(parts)
        for bad in FORBIDDEN_SLIDE_TOKENS:
            if bad in text:
                forbidden_hits.append(f"S{idx}:{bad}")

        notes = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ""
        if not notes:
            missing_notes.append(idx)
        for m in TEAM_MEMBERS:
            if f"Trình bày: {m}" in notes:
                member_counts[m] += 1

    if missing_notes:
        return False, f"Thiếu Speaker Notes tại các slide: {missing_notes}"
    if forbidden_hits:
        return False, f"Phát hiện chuỗi cấm trên slide: {', '.join(forbidden_hits[:5])}"
    under = {m: c for m, c in member_counts.items() if c < 5}
    if under:
        return False, f"Phân công thành viên chưa đều (< 5 slide): {under}"

    summary = ", ".join(f"{m.split()[-1]}={c}" for m, c in member_counts.items())
    return True, f"{n_slides} slide (chuẩn 25–30), đủ Speaker Notes ({summary}), 0 chuỗi cấm"


def check_csv_and_gate_a(sub: Path) -> tuple[bool, str]:
    code = sub / "03 Sản phẩm" / "1. Bộ data + code" / "code"
    bench_csv = code / "03_benchmarks_similarity" / "benchmark_results.csv"
    lsh_csv = code / "03_benchmarks_similarity" / "knn_lsh_faiss_results.csv"
    gate_a_json = code / "02_pyspark_gigo" / "evidence_gate_a" / "summary.json"

    with bench_csv.open(encoding="utf-8") as f:
        brows = list(csv.DictReader(f))
    run_ids = sorted({r["run_id"] for r in brows})
    if "d05ebc49" in run_ids or run_ids != ["2befd6f5", "53585bbd"]:
        return False, f"benchmark_results.csv chứa run_id không chuẩn: {run_ids}"

    with lsh_csv.open(encoding="utf-8") as f:
        lrows = list(csv.DictReader(f))
    methods = sorted({r["method"] for r in lrows})
    expected_methods = [
        "exact_knn",
        "faiss_hnsw",
        "faiss_ivf_flat",
        "faiss_ivf_pq",
        "spark_lsh",
        "spark_lsh_join",
    ]
    if methods != expected_methods:
        return False, f"knn_lsh_faiss_results.csv thiếu phương pháp: {methods}"

    gate = json.loads(gate_a_json.read_text(encoding="utf-8"))
    if set(gate.keys()) != {"METR-LA", "PEMS-BAY"}:
        return False, f"evidence_gate_a/summary.json thiếu khóa: {list(gate.keys())}"

    return True, (
        f"benchmark_results.csv ({len(brows)} dòng, runs={run_ids}); "
        f"knn_lsh_faiss_results.csv ({len(lrows)} dòng, 6/6 phương pháp); Gate A OK"
    )


def run_submission_unit_tests(sub: Path) -> tuple[bool, str]:
    code = sub / "03 Sản phẩm" / "1. Bộ data + code" / "code"
    counts = {}
    for mod in CODE_MODULES:
        proc = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "discover", "-s", mod, "-p", "test_*.py"],
            cwd=str(code),
            capture_output=True,
            text=True,
            check=False,
        )
        out = (proc.stdout or "") + "\n" + (proc.stderr or "")
        if proc.returncode != 0:
            tail = " | ".join(out.strip().splitlines()[-4:])
            return False, f"FAIL tại {mod}: {tail}"
        ran = 0
        for line in out.splitlines():
            if line.startswith("Ran ") and " test" in line:
                ran = int(line.split()[1])
        counts[mod] = ran
    total = sum(counts.values())
    detail = ", ".join(f"{k}={v}" for k, v in counts.items())
    return True, f"Toàn bộ {total}/{total} unit test PASS trực tiếp từ gói nộp ({detail})"


def check_videos(sub: Path, require_videos: bool) -> list[tuple[str, str, str]]:
    specs = [
        (
            "Video Trình bày (02 Trình bày)",
            sub / "02 Trình bày",
            "Video Trình bày Đồ án - Nhóm 11.mp4",
            20.0,
            30.0,
        ),
        (
            "Video Demo sản phẩm (03 Sản phẩm/2. Video demo sản phẩm)",
            sub / "03 Sản phẩm" / "2. Video demo sản phẩm",
            "Video Demo Sản phẩm - Nhóm 11.mp4",
            10.0,
            15.0,
        ),
    ]
    results: list[tuple[str, str, str]] = []
    for label, folder, expected_name, min_m, max_m in specs:
        mp4s = [p for p in folder.glob("*.mp4") if not p.name.startswith("~$")]
        if not mp4s:
            status = "FAIL" if require_videos else "PENDING"
            results.append(
                (status, label, f"Chưa có tệp .mp4 (đặt tên: '{expected_name}', thời lượng {int(min_m)}–{int(max_m)} phút)")
            )
            continue
        if len(mp4s) > 1:
            results.append(
                ("FAIL", label, f"Có nhiều hơn 1 tệp .mp4 ({[p.name for p in mp4s]}) — chỉ giữ duy nhất 1 bản cuối")
            )
            continue
        vid = mp4s[0]
        size_mb = vid.stat().st_size / (1024 * 1024)
        if size_mb < 1.0:
            results.append(("FAIL", label, f"{vid.name} quá nhỏ ({size_mb:.2f} MiB)"))
            continue
        dur = probe_video_duration_minutes(vid)
        if dur is not None:
            if not (min_m <= dur <= max_m):
                results.append(
                    ("FAIL" if require_videos else "WARN", label,
                     f"{vid.name} ({size_mb:.1f} MiB, {dur:.1f} phút — ngoài chuẩn {int(min_m)}–{int(max_m)} phút)")
                )
            else:
                results.append(
                    ("PASS", label, f"{vid.name} ({size_mb:.1f} MiB, {dur:.1f} phút — đạt chuẩn {int(min_m)}–{int(max_m)} phút)")
                )
        else:
            results.append(("FAIL" if require_videos else "WARN", label,
                            f"{vid.name} ({size_mb:.1f} MiB; chưa xác minh được thời lượng bằng ffprobe)"))
    return results


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--skip-tests", action="store_true", help="Bỏ qua chạy unit test (chỉ kiểm tra cấu trúc/đồng bộ)")
    p.add_argument("--require-videos", action="store_true", help="Bắt buộc đủ 2 video .mp4 (trả mã lỗi 1 nếu thiếu)")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    print("=" * 78)
    print(f"KIỂM TRA CỔNG GÓI NỘP CUỐI KỲ: {SUBMISSION_DIR.name}")
    print("=" * 78)

    rows: list[tuple[str, str, str]] = []

    ok, msg = check_structure(SUBMISSION_DIR)
    rows.append(("PASS" if ok else "FAIL", "1. Cấu trúc thư mục chuẩn Nhóm 11", msg))

    st, msg = check_junk_and_locks(SUBMISSION_DIR)
    rows.append((st, "2. Kiểm tra tệp rác & khóa Office", msg))

    ok, msg = check_parity(ROOT, SUBMISSION_DIR)
    rows.append(("PASS" if ok else "FAIL", "3. Đối khớp SHA-256 repo <-> gói nộp", msg))

    ok, msg = check_report_docx_pdf(SUBMISSION_DIR)
    rows.append(("PASS" if ok else "FAIL", "4. Quyển Báo cáo Word & PDF (01 Quyển)", msg))

    ok, msg = check_slides_pptx(SUBMISSION_DIR)
    rows.append(("PASS" if ok else "FAIL", "5. Bộ Slide 26 trang (02 Trình bày)", msg))

    ok, msg = check_csv_and_gate_a(SUBMISSION_DIR)
    rows.append(("PASS" if ok else "FAIL", "6. Tính nhất quán CSV & Cổng A", msg))

    ok, msg = check_data_inputs(SUBMISSION_DIR)
    rows.append(("PASS" if ok else "FAIL", "Dữ liệu đầu vào trong gói nộp", msg))

    if args.skip_tests:
        rows.append(("SKIP", "7. Unit tests trong gói nộp", "Bỏ qua theo cờ --skip-tests"))
    else:
        ok, msg = run_submission_unit_tests(SUBMISSION_DIR)
        rows.append(("PASS" if ok else "FAIL", "7. Unit tests trong gói nộp", msg))

    rows.extend(check_videos(SUBMISSION_DIR, require_videos=args.require_videos))

    for status, name, detail in rows:
        print(f"[{status:<7}] {name}\n          {detail}")

    fails = [r for r in rows if r[0] == "FAIL"]
    pendings = [r for r in rows if r[0] == "PENDING"]
    warns = [r for r in rows if r[0] == "WARN"]
    print("=" * 78)
    passes = sum(status == "PASS" for status, _, _ in rows)
    skips = sum(status == "SKIP" for status, _, _ in rows)
    print(f"TỔNG KẾT: {passes} PASS | {len(warns)} WARN | {len(pendings)} PENDING | {len(fails)} FAIL | {skips} SKIP")
    if pendings and not fails:
        print("-> Toàn bộ kỹ thuật/hồ sơ ĐẠT. Chỉ còn ghi hình 2 video và chạy lại với --require-videos trước khi nộp Drive.")
    print("=" * 78)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
