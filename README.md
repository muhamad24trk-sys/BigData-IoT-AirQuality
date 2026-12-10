# Big Data Pipeline – IoT Air Quality Monitoring (Complete Starter Project)

Project ini disusun mengikuti alur:
**Data Source → Data Staging (EDA & ETL) → Data Storage → Data Visualization (Web Dashboard).**

Judul:
**Implementasi Big Data Pipeline pada Dataset IoT untuk Analisis Monitoring Kualitas Udara Menggunakan EDA, ETL, Cloud Storage, dan Dashboard Interaktif.**

> Catatan: proyek ini menggunakan dataset IoT yang sudah tersedia dari Kaggle. Tidak membuat perangkat IoT fisik. ZIP ini berisi kode dan struktur proyek, bukan file dataset Kaggle asli. Letakkan `raw.csv` milik Anda ke `data/raw/`.

## Struktur folder
```text
BigData_IoT_AirQuality_Complete/
├── data/
│   ├── raw/                 # letakkan raw.csv di sini
│   └── processed/           # hasil ETL CSV/JSONL
├── outputs/                 # ringkasan EDA
├── pipeline/
│   ├── 01_eda_etl.py
│   ├── 02_export_jsonl.py
│   └── 03_load_mongodb.py
├── dashboard/
│   ├── app.py
│   └── .streamlit/
│       └── secrets.example.toml
├── requirements.txt
├── .gitignore
└── README.md
```

## A. Notebook Google Colab (alternatif untuk EDA/ETL dan Google Drive)\nBuka `notebooks/BigData_IoT_Pipeline_Colab.ipynb` di Google Colab, jalankan sel dari atas ke bawah, unggah `raw.csv` saat diminta, lalu mount Google Drive pada tahap Cloud Storage. Notebook menghasilkan CSV dan JSONL bersih serta menyimpannya ke folder `MyDrive/BigData_IoT`.\n\n## B. Persiapan di Windows + VS Code
1. Download dan ekstrak ZIP.
2. Pindahkan `raw.csv` dari dataset Kaggle ke `data/raw/`.
3. Buka VS Code → File → Open Folder → pilih folder `BigData_IoT_AirQuality_Complete`.
4. Buka Terminal → New Terminal.
5. Pastikan terminal berada di folder utama project. Jalankan `dir` dan pastikan terlihat `pipeline`, `dashboard`, `data`, `outputs`, `requirements.txt`.

Buat virtual environment dan install library:
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
```
Jika PowerShell menolak aktivasi karena execution policy, jalankan hanya pada terminal saat ini:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## C. Data Source – Kaggle / Load Data
Dataset yang digunakan adalah dataset IoT kualitas udara dengan kolom:
- `hum`: pembacaan kelembapan.
- `mq`: nilai pembacaan sensor gas.
- `ts`: penanda waktu numerik dari dataset.
- `temp`: pembacaan suhu.

Pastikan file bernama `raw.csv` berada di `data/raw/raw.csv`. Jangan mengubah nama kolom sebelum menjalankan pipeline kecuali kode ikut disesuaikan.

## D. Data Staging – EDA dan ETL
Jalankan:
```powershell
py pipeline/01_eda_etl.py
```
Script melakukan:
1. Membaca dataset CSV.
2. Menampilkan ukuran, struktur, tipe data, nilai kosong, duplikasi, dan statistik deskriptif.
3. Memilih empat kolom yang diperlukan.
4. Mengubah nilai menjadi numerik.
5. Menghapus baris yang tidak valid/kosong.
6. Menghapus duplikasi.
7. Mengurutkan data berdasarkan `ts`.
8. Menyimpan hasil ke `data/processed/air_quality_cleaned.csv`.
9. Membuat `outputs/eda_summary.json` dan `outputs/column_summary.csv`.

Hasil EDA terdahulu pada dataset yang dibahas menunjukkan 1.477 baris dan 4 kolom, tanpa missing values dan tanpa duplikasi. Hasil aktual akan mengikuti file `raw.csv` yang Anda masukkan.

## E. Ekspor format JSON Lines
Opsional jika diperlukan format JSONL:
```powershell
py pipeline/02_export_jsonl.py
```
Output: `data/processed/air_quality_cleaned.jsonl`.

## F. Data Storage – MongoDB Atlas
1. Buat project dan cluster di MongoDB Atlas.
2. Buat database user khusus project dengan password kuat dan hak akses minimum yang diperlukan.
3. Buat database `BigData_IoT` dan collection `air_quality_data` (collection dapat dibuat otomatis saat insert pertama).
4. Di Network Access, izinkan IP komputer Anda untuk pengujian lokal.
5. Ambil connection string melalui Connect → Drivers → Python.
6. Jangan menuliskan URI di source code dan jangan mengirimkannya ke orang lain.

Atur environment variable di PowerShell (ganti dengan URI Atlas Anda):
```powershell
$env:MONGO_URI="mongodb+srv://USERNAME:PASSWORD@CLUSTER.mongodb.net/?retryWrites=true&w=majority"
$env:MONGO_DB="BigData_IoT"
$env:MONGO_COLLECTION="air_quality_data"
```
Jika password memiliki karakter khusus, URL-encode bagian username/password sesuai ketentuan MongoDB.

Jalankan proses insert:
```powershell
py pipeline/03_load_mongodb.py
```
Script default menambahkan dokumen, tidak menghapus isi collection.
Jika collection memang khusus untuk proyek ini dan Anda ingin mengganti seluruh isinya, gunakan `--replace` dengan hati-hati:
```powershell
py pipeline/03_load_mongodb.py --replace
```
**Peringatan:** opsi `--replace` menghapus semua dokumen yang sudah ada di collection target sebelum memasukkan dataset terbaru. Jangan gunakan pada collection bersama/berisi data penting.

## G. Web Dashboard – Streamlit
1. Salin `dashboard/.streamlit/secrets.example.toml`.
2. Buat salinan dengan nama `secrets.toml` pada folder yang sama.
3. Isi `MONGO_URI`, `MONGO_DB`, dan `MONGO_COLLECTION`.
4. Buka terminal dari folder utama project dan jalankan:
```powershell
py -m streamlit run dashboard/app.py
```
5. Browser akan membuka alamat lokal, biasanya `http://localhost:8501`.

Menu dashboard:
- Dashboard: ringkasan KPI dan grafik tren.
- Data Monitoring: tabel data dan unduh CSV.
- Temperature: tren dan distribusi suhu.
- Humidity: tren dan distribusi kelembapan.
- Gas Sensor: tren dan distribusi pembacaan MQ.
- Data Analytics: statistik deskriptif dan korelasi.
- Database: status dan informasi collection.

Dashboard membaca data dari MongoDB Atlas. Dashboard ini bukan pemantauan sensor langsung/real-time; data yang ditampilkan adalah data historis yang sudah disimpan.

## H. Upload ke GitHub
1. Buat repository GitHub baru.
2. Pastikan `dashboard/.streamlit/secrets.toml` tidak ikut diunggah. `.gitignore` sudah disiapkan untuk mengabaikannya.
3. Dari terminal folder utama:
```powershell
git init
git add .
git status
```
Pastikan `secrets.toml` dan file kredensial tidak muncul di daftar staged. Kemudian:
```powershell
git commit -m "Initial Big Data IoT air quality pipeline"
git branch -M main
git remote add origin https://github.com/USERNAME/NAMA-REPOSITORY.git
git push -u origin main
```
Ganti URL remote sesuai repository Anda.

## I. Deploy ke Streamlit Community Cloud
1. Push project ke GitHub.
2. Masuk Streamlit Community Cloud dan buat app baru.
3. Pilih repository, branch `main`, dan main file path `dashboard/app.py`.
4. Pada App settings → Secrets, masukkan isi konfigurasi TOML:
```toml
MONGO_URI = "mongodb+srv://..."
MONGO_DB = "BigData_IoT"
MONGO_COLLECTION = "air_quality_data"
```
5. Simpan dan tunggu proses deployment.
6. Pastikan pengaturan Network Access MongoDB Atlas memungkinkan aplikasi cloud terhubung. Gunakan kebijakan jaringan dan kredensial dengan hak akses minimum; jangan membuka akses luas tanpa memahami risikonya.

## J. Troubleshooting
| Masalah | Pemeriksaan |
|---|---|
| `FileNotFoundError raw.csv` | Pastikan file ada di `data/raw/raw.csv`. |
| `ModuleNotFoundError` | Aktifkan `.venv`, lalu install `requirements.txt`. |
| `MONGO_URI belum diatur` | Set environment variable pada terminal yang sama. |
| `Authentication failed` | Periksa username/password database dan encoding karakter khusus. |
| `ServerSelectionTimeoutError` | Periksa internet, cluster aktif, URI, dan Network Access Atlas. |
| Dashboard kosong | Periksa apakah collection `air_quality_data` sudah berisi dokumen. |
| Kolom wajib tidak ditemukan | Pastikan header CSV adalah `hum,mq,ts,temp`. |

## K. Catatan analisis dan batasan
- `mq` adalah pembacaan sensor gas mentah. Jangan menyebutnya sebagai PM2.5, PM10, ppm, atau AQI tanpa kalibrasi dan metadata yang mendukung.
- `ts` dipertahankan sebagai angka karena format waktu kalender belum dipastikan.
- Karena dataset berasal dari Kaggle dan sudah dikumpulkan sebelumnya, aplikasi menampilkan data historis, bukan data sensor live.
- Nilai statistik di dashboard dihitung dari dokumen yang ada di MongoDB, sehingga bisa berbeda jika dataset yang digunakan berbeda.

## Checklist akhir
- [ ] Dataset Kaggle `raw.csv` sudah diletakkan di `data/raw/`.
- [ ] EDA dan ETL berhasil dijalankan.
- [ ] File cleaned CSV berhasil dibuat.
- [ ] JSONL berhasil dibuat (jika diperlukan).
- [ ] MongoDB Atlas menerima data.
- [ ] Streamlit dashboard berjalan lokal.
- [ ] GitHub repository dibuat tanpa file rahasia.
- [ ] Streamlit Cloud berhasil deploy.
