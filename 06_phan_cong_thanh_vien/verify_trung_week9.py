"""Đối chiếu hồ sơ GIGO Tuần 9; chạy bằng Python >= 3.10 và không dùng -O.

Cần pandas, pyarrow, python-docx và hai Parquet nguồn T1 trên máy (hoặc truyền
--skip-missing-raw nếu máy chỉ có các tệp sạch/bằng chứng đã theo dõi trong repo).
Ghi kết quả kiểm tra vào 03_Trung_doi_chieu_Tuan_9.json (trừ khi truyền --no-write).
"""
from datetime import date
from pathlib import Path
import argparse
import ast
import hashlib
import json
import posixpath
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
import pandas as pd
from docx import Document

if not __debug__:
    raise RuntimeError('Không dùng python -O vì sẽ bỏ các kiểm tra assert')


def sha256_file(path: Path) -> str:
    """Tính SHA-256 tương thích Python 3.10+ (không phụ thuộc hashlib.file_digest)."""
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def current_commit(root: Path) -> str:
    try:
        return subprocess.check_output(
            ['git', 'rev-parse', '--short', 'HEAD'], cwd=root, text=True
        ).strip()
    except Exception:
        return 'unknown'


parser = argparse.ArgumentParser(description='Đối chiếu hồ sơ GIGO Tuần 9.')
parser.add_argument(
    '--skip-missing-raw',
    action='store_true',
    help='Bỏ qua kiểm tra SHA-256 với tệp Parquet nguồn T1 chưa có trên máy cục bộ.',
)
parser.add_argument(
    '--no-write',
    action='store_true',
    help='Chỉ chạy đối chiếu và in kết quả, không ghi đè 03_Trung_doi_chieu_Tuan_9.json.',
)
args = parser.parse_args()

root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / '02_pyspark_gigo'))
from verify_gate_a import validate_clean_contract

summary = json.loads((root/'02_pyspark_gigo/evidence_gate_a/summary.json').read_text(encoding='utf-8'))
checks = {'_review': {'date': date.today().isoformat(), 'base_commit': current_commit(root),
                     'scope': 'GIGO, Data Contract, số liệu Cổng A và KB4 trong tài liệu hiện có'}}
for name, values in summary.items():
    stem = name.lower().replace('-','_')
    report = json.loads((root/f'data/interim/{stem}_cleaned_gigo_report.json').read_text(encoding='utf-8'))
    before, after = report['before_cleaning'], report['after_cleaning']
    assert values['raw_rows'] == before['input_rows']
    assert values['clean_rows'] == after['output_rows']
    assert values['imputed_invalid'] == before['imputed_count']
    assert values['raw_rows'] - values['clean_rows'] == before['unresolved_count']
    per = pd.read_csv(root/f'02_pyspark_gigo/evidence_gate_a/{stem}_per_sensor.csv')
    for key in per.columns:
        if key != 'sensor_id':
            assert int(per[key].sum()) == values[key], (name,key)
    assert len(per) == values['sensor_count']
    skipped_raw = []
    for filename, expected in values['sha256'].items():
        target = root / filename
        if not target.exists():
            if args.skip_missing_raw and filename in (
                'data/interim/metr-la.parquet',
                'data/interim/pems-bay.parquet',
            ):
                skipped_raw.append(filename)
                continue
            raise FileNotFoundError(f'Thiếu tệp nguồn cần đối chiếu SHA-256: {target}')
        assert sha256_file(target) == expected, filename
    validate_clean_contract(root/f'data/interim/{stem}_cleaned.parquet')
    checks[name] = {'rows_and_imputation': 'PASS', 'per_sensor_totals': 'PASS',
                    'source_sha256': 'PASS' if not skipped_raw else f'PARTIAL (thiếu {", ".join(skipped_raw)})',
                    'clean_contract': 'PASS',
                    'input_rows': before['input_rows'], 'output_rows':after['output_rows'],
                    'imputed':before['imputed_count'], 'unresolved':before['unresolved_count']}

weather = pd.read_csv(root/'01_data_ingestion/open_meteo_hcm_sample.csv')
ts = pd.to_datetime(weather.timestamp)
rain = weather.precipitation
rain_days = ts[rain > 0].dt.date.nunique()
heavy = rain >= 2
afternoon = heavy & (ts.dt.hour >= 13) & (ts.dt.hour < 18)
nodes = pd.read_csv(root/'01_data_ingestion/hang_xanh_nodes.csv')
edges = pd.read_csv(root/'01_data_ingestion/hang_xanh_edges.csv')
unpaired = int((~edges.bidirectional_pair).sum())
stats = dict(hours=len(weather), rainy_hours=int((rain>0).sum()), days=ts.dt.date.nunique(),
             rainy_days=rain_days, total_rain_mm=round(rain.sum(),1),
             mean_temperature_c=round(weather.temperature_2m.mean(),2),
             heavy_rain_hours=int(heavy.sum()), heavy_rain_afternoon_hours=int(afternoon.sum()),
             nodes=len(nodes), directed_edges=len(edges), unpaired_directed_edges=unpaired)
assert stats == dict(hours=2160,rainy_hours=898,days=90,rainy_days=88,total_rain_mm=696.5,
                     mean_temperature_c=27.81,heavy_rain_hours=111,heavy_rain_afternoon_hours=57,
                     nodes=20,directed_edges=37,unpaired_directed_edges=9), stats
checks['Hàng Xanh và thời tiết'] = stats

doc_path = root / 'Khung Báo cáo Đồ án Phân tích dữ liệu lớn.docx'
doc = Document(doc_path)
doc_text = '\n'.join(p.text for p in doc.paragraphs)
cells = '\n'.join(c.text for table in doc.tables for row in table.rows for c in row.cells)
source = (root/'populate_report_docx.py').read_text(encoding='utf-8')
tree = ast.parse(source)
texts = [n.value for n in ast.walk(tree) if isinstance(n,ast.Constant) and isinstance(n.value,str)]
prefixes = ('Trong pipeline GIGO, zero sentinel', 'Điểm thiếu ở đầu/cuối chuỗi, khoảng quá dài',
            'Quy trình GIGO dùng PySpark DataFrame', 'Kiểm toán mô tả [T3] tính IQR gộp toàn tập')
for prefix in prefixes:
    values = [s for s in texts if s.startswith(prefix)]
    assert len(values) == 1 and values[0] in doc_text, prefix
assert 'sử dụng forward-fill / backward-fill' not in doc_text
for value in ('7.094.304','6.543.256','24.254','551.048','16.937.700','16.937.179','868','521'):
    assert value in cells, value
deck_path = root / 'Khung Slide Báo cáo Phân tích dữ liệu lớn.pptx'
with zipfile.ZipFile(deck_path) as z:
    rels = {r.attrib['Id']:posixpath.normpath('ppt/'+r.attrib['Target']) for r in ET.fromstring(z.read('ppt/_rels/presentation.xml.rels'))}
    slide_ids = ET.fromstring(z.read('ppt/presentation.xml')).findall('.//{http://schemas.openxmlformats.org/presentationml/2006/main}sldId')
    slide_files = [rels[s.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']] for s in slide_ids]
    for slide, needed in {5:('20 phút','3 điểm','IQR'),6:('207','325','20 nút','37 cung'),
                           7:('6.543.256','16.937.179','24.254','551.048','55 phút'),
                           10:('2.160','898','27,81','696,5')}.items():
        text = ' '.join(t.text or '' for t in ET.fromstring(z.read(slide_files[slide-1])).iter() if t.tag.endswith('}t'))
        for value in needed:
            assert value in text, (slide,value)
checks['Office'] = {'word_method_matches_source':'PASS','word_gigo_tables':'PASS',
                    'presentation_slides_5_6_7_10':'PASS',
                    'layout_pdf_and_video':'Chờ nghiệm thu khi khóa bản nộp'}
checks['_review']['document_sha256'] = {}
for path in (doc_path, deck_path, root/'populate_report_docx.py'):
    checks['_review']['document_sha256'][path.relative_to(root).as_posix()] = sha256_file(path)
if not args.no_write:
    out = root/'06_phan_cong_thanh_vien/03_Trung_doi_chieu_Tuan_9.json'
    out.write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(checks,ensure_ascii=False,indent=2))
