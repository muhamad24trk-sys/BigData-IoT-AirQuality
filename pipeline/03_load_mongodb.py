"""
Tahap Data Storage: memuat hasil ETL ke MongoDB Atlas.
Set environment variable MONGO_URI terlebih dahulu.
PowerShell:
  $env:MONGO_URI="mongodb+srv://..."
  py pipeline/03_load_mongodb.py

Secara default script menambahkan dokumen (tidak menghapus collection).
Untuk mengganti isi collection khusus proyek ini:
  py pipeline/03_load_mongodb.py --replace
PERINGATAN: --replace menghapus seluruh dokumen dalam collection tujuan.
"""
from pathlib import Path
import argparse
import os
import pandas as pd
from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replace", action="store_true",
                        help="Hapus dokumen lama dalam collection sebelum insert.")
    args = parser.parse_args()

    uri = os.getenv("MONGO_URI")
    if not uri:
        raise EnvironmentError("MONGO_URI belum diatur sebagai environment variable.")
    db_name = os.getenv("MONGO_DB", "BigData_IoT")
    collection_name = os.getenv("MONGO_COLLECTION", "air_quality_data")

    csv_path = ROOT / "data" / "processed" / "air_quality_cleaned.csv"
    if not csv_path.exists():
        raise FileNotFoundError("Jalankan pipeline/01_eda_etl.py terlebih dahulu.")

    df = pd.read_csv(csv_path)
    records = df.to_dict(orient="records")
    client = MongoClient(uri, serverSelectionTimeoutMS=20000)
    try:
        client.admin.command("ping")
        collection = client[db_name][collection_name]
        if args.replace:
            result = collection.delete_many({})
            print("Dokumen lama dihapus:", result.deleted_count)
        if records:
            result = collection.insert_many(records)
            print("Dokumen berhasil dimasukkan:", len(result.inserted_ids))
        print("Database:", db_name)
        print("Collection:", collection_name)
        print("Total dokumen sekarang:", collection.count_documents({}))
    finally:
        client.close()

if __name__ == "__main__":
    main()
