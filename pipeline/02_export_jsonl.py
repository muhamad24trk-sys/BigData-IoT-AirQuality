"""
Ekspor CSV hasil ETL menjadi JSON Lines untuk kebutuhan integrasi.
Jalankan: py pipeline/02_export_jsonl.py
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
source = ROOT / "data" / "processed" / "air_quality_cleaned.csv"
target = ROOT / "data" / "processed" / "air_quality_cleaned.jsonl"

if not source.exists():
    raise FileNotFoundError("Jalankan pipeline/01_eda_etl.py terlebih dahulu.")
df = pd.read_csv(source)
df.to_json(target, orient="records", lines=True)
print(f"Berhasil mengekspor {len(df)} record ke {target}")
