# Sistem Rekomendasi Profesi Bidang Teknologi Informasi — Hybrid Filtering

Proyek akhir. Merekomendasikan profesi TI dengan menggabungkan
**Knowledge-Based Filtering dengan fuzzy query Tahani** (syarat mutlak pendidikan,
lalu kueri fuzzy atas minat RIASEC, minat bidang TI, syarat pengalaman, gaji, dan
stabilitas), **Content-Based Filtering** (cosine similarity skill), dan
**collaborative filtering berbasis tetangga (kNN)** yang belajar dari
6.500-an lowongan IT nyata di 35 profesi (dan dari responden profesional bila sudah ada):

    Skor_KBF    = fire strength kueri fuzzy (AND = minimum derajat keanggotaan)
    Skor_Skill  = (1 − β) · Skor_CBF + β · Skor_kNN_lowongan     β = 0,5
    Skor_Hybrid = α · Skor_KBF + (1 − α) · Skor_Skill            α = 0,5
    Skor_Final  = (1 − w) · Skor_Hybrid + w · Skor_kNN_responden  w = 0 tanpa responden

## Fitur

- **Profil karier** — kuesioner tiga langkah: latar belakang, minat (RIASEC dan
  bidang kerja TI), dan keahlian. Pencarian skill mengenali nama lain
  ("ReactJS", "Postgres"), dan skill yang tidak ada di daftar bisa diketik sendiri.
- **Explore** — lima profesi teratas beserta alasannya, peringkat lengkap, dan
  profesi yang tersaring berikut sebabnya.
- **Cari & filter** — menjelajah 35 profesi menurut sektor, pola kerja, dan gaji.
- **Detail profesi** — tiga tab: Analisa (rincian skor, diagram radar minat),
  Skill & Kompetensi (analisis kesenjangan skill), Insight (gaji, jenjang karier).
- **Profesi tujuan & roadmap** — skill yang belum dikuasai disusun tiga tahap,
  dengan simulasi: kalau skill ini dipelajari, cakupan, skor, dan peringkatnya
  jadi berapa.
- **Bahan belajar** — tiap skill punya tautan dokumentasi resmi, kursus gratis,
  dan video tutorial YouTube (kebanyakan berbahasa Indonesia); tiap profesi punya peta belajar, ide proyek
  portofolio, dan tautan lowongan.
- **Penilaian** — relevansi tiap rekomendasi dan kuesioner SUS.
- **Dasbor peneliti** (`/peneliti`) — Hit Rate@K, Precision@K, SUS, Cronbach's α,
  daftar responden, dan ekspor CSV.

## Menjalankan

Butuh Python 3.11+ dan Node 20+.

```bash
# 1. Backend
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/bangun_kb.py        # membangun data/kb/basis_pengetahuan.json

# 2. Antarmuka (sekali build, lalu dilayani backend)
cd ../frontend
npm install && npm run build

# 3. Jalankan
cd ../backend
.venv/bin/uvicorn app.main:app --port 8000
```

Buka http://127.0.0.1:8000. Setelah di-build, aplikasinya jalan tanpa internet.

Untuk pengembangan antarmuka: jalankan backend seperti di atas, lalu
`npm run dev` di `frontend/` dan buka http://localhost:5173.

## Hosting

Vercel (antarmuka + API Python) dan Supabase (Postgres). Langkahnya ada di
[docs/HOSTING.md](docs/HOSTING.md).

## Pengujian dan evaluasi

```bash
cd backend
.venv/bin/python -m pytest                   # 73 uji: mesin, fuzzy, kNN, statistik, dan API
.venv/bin/python scripts/olah_lowongan_publik.py  # kasus kNN dari dataset lowongan publik
.venv/bin/python scripts/evaluasi.py         # menulis docs/hasil-evaluasi.md
.venv/bin/python scripts/kalibrasi.py        # mencari bobot dari data responden profesional
.venv/bin/python scripts/kalibrasi_riasec.py # profil RIASEC O*NET vs data profesional lokal
.venv/bin/python scripts/validasi_pakar.py buat      # lembar validasi relasi profesi-skill
.venv/bin/python scripts/validasi_pakar.py hitung pakar1.xlsx pakar2.xlsx pakar3.xlsx
.venv/bin/python scripts/validitas_isi.py buat       # lembar validitas isi kuesioner
.venv/bin/python scripts/validitas_isi.py hitung ahli1.xlsx ahli2.xlsx ahli3.xlsx
```

`evaluasi.py` punya dua bagian: simulasi persona sintetis (ablasi KBF/CBF/hibrida,
kepekaan α, Iachan vs korelasi, ruang vektor CBF) dan metrik dari responden
sungguhan yang tersimpan di `data/pa.db` (Hit Rate@K dan MRR dengan selang
kepercayaan bootstrap, uji McNemar dan Wilcoxon terhadap baseline, Precision@K,
SUS, evaluasi penjelasan, Cronbach's α, skill di luar pilihan). Angka yang sama
tampil langsung di dasbor peneliti.

Baseline yang selalu dihitung berdampingan: RIASEC saja (indeks Iachan dan
korelasi, setara pendekatan penelitian terdahulu), urutan acak, hibrida tanpa
RIASEC, dan hibrida dengan profil RIASEC yang dikalibrasi responden lokal.
Pertanyaan "data O*NET dari AS, relevan untuk Indonesia?" dibahas di
`docs/relevansi-riasec.md`.

## Dasbor peneliti

Buka http://127.0.0.1:8000/peneliti dari komputer yang menjalankan server.
Kalau aplikasinya dipasang di server yang bisa diakses orang lain, isi variabel
lingkungan `PA_KUNCI_PENELITI` sebelum menjalankan; dasbor lalu meminta kunci itu.

## Susunan

```
data/sumber/     berkas sumber: workbook lowongan, O*NET, pelengkap kurasi
data/kb/         basis pengetahuan hasil bangun_kb.py, kasus kNN hasil olah_lowongan_publik.py
data/pa.db       jawaban responden (tidak masuk repo)
backend/app/     kuesioner.py · kbf.py · cbf.py · knn.py · hibrida.py · roadmap.py ·
                 evaluasi.py · main.py (API)
backend/scripts/ bangun_kb.py · evaluasi.py · kalibrasi*.py · validasi_pakar.py · validitas_isi.py
docs/validasi/   lembar penilaian untuk pakar dan ahli
frontend/        React + Vite + Tailwind
api/             titik masuk API di Vercel
supabase/        skema basis data untuk hosting
docs/            keputusan-desain.md · hasil-evaluasi.md
```

Alasan di balik tiap keputusan, dan bedanya dengan buku proposal, ada di
[docs/keputusan-desain.md](docs/keputusan-desain.md).
