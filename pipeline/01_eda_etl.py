"""
Tahap 1-2: Exploratory Data Analysis (EDA) dan ETL.
Input default: data/raw/raw.csv
Output: data/processed/air_quality_cleaned.csv,
        outputs/eda_summary.json, outputs/column_summary.csv
Jalankan dari folder utama project:
    py pipeline/01_eda_etl.py
Atau tentukan file:
    py pipeline/01_eda_etl.py --input data/raw/raw.csv
"""
from pathlib import Path
import argparse
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ["hum", "mq", "ts", "temp"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=str(ROOT / "data" / "raw" / "raw.csv"))
    args = parser.parse_args()
    source = Path(args.input)
    if not source.is_absolute():
        source = ROOT / source
    if not source.exists():
        raise FileNotFoundError(
            f"Dataset tidak ditemukan: {source}\n"
            "Letakkan file raw.csv dari Kaggle ke folder data/raw/."
        )

    df = pd.read_csv(source)
    print("\n=== DATA SOURCE ===")
    print("File:", source)
    print("Shape:", df.shape)
    print("\n=== HEAD ===")
    print(df.head())
    print("\n=== INFO ===")
    print(df.info())
    print("\n=== MISSING VALUES ===")
    print(df.isna().sum())
    print("\n=== DUPLICATES ===")
    print(int(df.duplicated().sum()))
    print("\n=== DESCRIPTIVE STATISTICS ===")
    print(df.describe(include="all"))

    missing_columns = [c for c in REQUIRED if c not in df.columns]
    if missing_columns:
        raise ValueError(f"Kolom wajib tidak ditemukan: {missing_columns}")

    # ETL: pilih kolom proyek, ubah ke numerik, hapus baris invalid/duplikat,
    # urutkan berdasarkan ts, dan reset index.
    clean = df[REQUIRED].copy()
    for col in REQUIRED:
        clean[col] = pd.to_numeric(clean[col], errors="coerce")
    before = len(clean)
    clean = clean.dropna(subset=REQUIRED)
    after_null = len(clean)
    clean = clean.drop_duplicates()
    after_duplicates = len(clean)
    clean = clean.sort_values("ts").reset_index(drop=True)

    processed_dir = ROOT / "data" / "processed"
    output_dir = ROOT / "outputs"
    processed_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    clean_path = processed_dir / "air_quality_cleaned.csv"
    clean.to_csv(clean_path, index=False)

    stats = {
        "source_file": str(source.name),
        "rows_raw": int(len(df)),
        "columns_raw": list(df.columns),
        "missing_values_raw": {k: int(v) for k, v in df.isna().sum().items()},
        "duplicate_rows_raw": int(df.duplicated().sum()),
        "rows_before_cleaning": int(before),
        "rows_after_dropna": int(after_null),
        "rows_after_deduplication": int(after_duplicates),
        "rows_cleaned": int(len(clean)),
        "columns_cleaned": REQUIRED,
        "descriptive_statistics": json.loads(clean.describe().to_json()),
        "notes": [
            "Kolom mq merupakan nilai pembacaan sensor gas, bukan konsentrasi polutan terkalibrasi.",
            "Kolom ts dipertahankan sebagai penanda numerik; tidak diubah menjadi tanggal kalender."
        ]
    }
    (output_dir / "eda_summary.json").write_text(
        json.dumps(stats, indent=2), encoding="utf-8"
    )
    clean.describe().to_csv(output_dir / "column_summary.csv")

    print("\n=== ETL RESULT ===")
    print("Rows:", len(clean), "| Columns:", list(clean.columns))
    print("Saved:", clean_path)
    print("Saved:", output_dir / "eda_summary.json")
    print("Saved:", output_dir / "column_summary.csv")

if __name__ == "__main__":
    main()
