# Hasil Evaluasi

Dibuat otomatis oleh `backend/scripts/evaluasi.py`. Jangan disunting tangan; jalankan ulang skripnya.

## A. Simulasi persona sintetis

1400 persona (40 per profesi × 35 profesi), derau σ = 0.12, seed 42. Tiap persona dibangkitkan dari satu profesi; mesin dinilai berhasil kalau profesi asal itu muncul di K teratas.

> Persona berasal dari basis pengetahuan yang sama dengan yang dipakai mesin. Angka di bagian ini
> menunjukkan konsistensi mesin dan sumbangan tiap komponen — **bukan** akurasi pada pengguna sungguhan.

### A.1 Ablasi: sumbangan tiap komponen

Selang kepercayaan 95%: Wilson untuk Hit@K, bootstrap 2000 sampel ulang untuk MRR. p-value dari uji
berpasangan terhadap hibrida bawaan pada persona yang sama.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| KBF saja (korelasi, α = 1,0) | 74,5% (72,2%–76,7%) | 96,2% | 99,6% | 0,844 (0,830–0,858) | 0,166 | 0,367 |
| CBF saja (α = 0,0, tanpa kNN lowongan) | 91,0% (89,4%–92,4%) | 99,1% | 99,9% | 0,949 (0,941–0,958) | < 0,001 | < 0,001 |
| Sisi skill: CBF + kNN lowongan (α = 0,0) | 64,6% (62,0%–67,0%) | 90,6% | 97,8% | 0,780 (0,765–0,797) | < 0,001 | < 0,001 |
| Hibrida tanpa kNN lowongan (β = 0, rancangan sebelumnya) | 95,2% (94,0%–96,2%) | 100,0% | 100,0% | 0,974 (0,967–0,980) | < 0,001 | < 0,001 |
| Hibrida bawaan (korelasi, α = 0,5) | 72,3% (69,9%–74,6%) | 97,1% | 99,9% | 0,841 (0,827–0,854) | acuan | acuan |
| Hibrida dengan bobot KBF proposal (α = 0,5) | 68,6% (66,1%–70,9%) | 94,8% | 98,9% | 0,814 (0,800–0,829) | < 0,001 | < 0,001 |
| Hibrida dengan cosine murni (α = 0,5) | 73,5% (71,1%–75,7%) | 97,9% | 100,0% | 0,849 (0,836–0,863) | < 0,001 | < 0,001 |
| Hibrida proposal (Iachan, α = 0,6) | 88,9% (87,2%–90,5%) | 97,9% | 99,4% | 0,934 (0,925–0,944) | < 0,001 | < 0,001 |
| Hibrida tanpa RIASEC (α = 0,5) | 73,8% (71,4%–76,0%) | 97,5% | 99,9% | 0,850 (0,836–0,863) | 0,001 | < 0,001 |
| Hibrida dengan kepribadian (rancangan sebelumnya) | 71,6% (69,2%–73,9%) | 96,9% | 99,6% | 0,836 (0,822–0,850) | 0,004 | < 0,001 |
| Baseline: RIASEC saja (indeks Iachan) | 18,1% (16,1%–20,2%) | 35,2% | 44,2% | 0,324 (0,306–0,343) | < 0,001 | < 0,001 |
| Baseline: RIASEC saja (korelasi) | 34,5% (32,1%–37,0%) | 66,4% | 77,6% | 0,534 (0,515–0,553) | < 0,001 | < 0,001 |
| Baseline: kecocokan keahlian Jaccard | 98,6% (97,9%–99,1%) | 100,0% | 100,0% | 0,993 (0,990–0,996) | < 0,001 | < 0,001 |
| Baseline: acak (nilai harapan) | 2,9% | 8,6% | 14,3% | 0,118 | – | – |

### A.2 Kepekaan terhadap α

Kongruensi minat berbasis korelasi (bawaan):

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| α = 0,0 | 64,6% | 90,6% | 97,8% | 0,780 |
| α = 0,1 | 65,6% | 91,9% | 98,4% | 0,789 |
| α = 0,2 | 66,3% | 93,7% | 98,6% | 0,797 |
| α = 0,3 | 67,8% | 94,7% | 99,1% | 0,809 |
| α = 0,4 | 70,2% | 95,9% | 99,4% | 0,825 |
| α = 0,5 | 72,3% | 97,1% | 99,9% | 0,841 |
| α = 0,6 | 75,1% | 98,0% | 99,9% | 0,859 |
| α = 0,7 | 79,4% | 98,7% | 100,0% | 0,883 |
| α = 0,8 | 82,8% | 99,1% | 100,0% | 0,903 |
| α = 0,9 | 83,2% | 99,2% | 100,0% | 0,899 |
| α = 1,0 | 74,5% | 96,2% | 99,6% | 0,844 |

Kongruensi minat dengan indeks Iachan (proposal):

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| α = 0,0 | 64,6% | 90,6% | 97,8% | 0,780 |
| α = 0,1 | 65,7% | 91,9% | 98,1% | 0,791 |
| α = 0,2 | 66,9% | 93,8% | 98,7% | 0,801 |
| α = 0,3 | 68,5% | 94,9% | 99,2% | 0,814 |
| α = 0,4 | 71,0% | 96,1% | 99,5% | 0,831 |
| α = 0,5 | 73,4% | 97,4% | 99,8% | 0,848 |
| α = 0,6 | 77,3% | 98,0% | 100,0% | 0,872 |
| α = 0,7 | 82,2% | 98,5% | 99,9% | 0,899 |
| α = 0,8 | 83,9% | 98,8% | 100,0% | 0,909 |
| α = 0,9 | 79,4% | 97,9% | 99,9% | 0,876 |
| α = 1,0 | 67,4% | 93,6% | 98,2% | 0,799 |

### A.3 Ukuran kongruensi RIASEC

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| Hibrida, iachan | 73,4% | 97,4% | 99,8% | 0,848 |
| Hibrida, korelasi | 72,3% | 97,1% | 99,9% | 0,841 |
| KBF saja, iachan | 67,4% | 93,6% | 98,2% | 0,799 |
| KBF saja, korelasi | 74,5% | 96,2% | 99,6% | 0,844 |

### A.4 Ruang vektor CBF

Cosine pada seluruh kosakata skill (`global`, bawaan) dibandingkan dengan cosine pada skill profesi
saja (`profesi`), untuk persona spesialis dan generalis.

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| CBF saja, ruang profesi — spesialis (2 skill lain) | 84,0% | 97,7% | 99,7% | 0,908 |
| Hibrida, ruang profesi — spesialis (2 skill lain) | 71,7% | 96,6% | 99,8% | 0,836 |
| CBF saja, ruang global — spesialis (2 skill lain) | 91,0% | 99,1% | 99,9% | 0,949 |
| Hibrida, ruang global — spesialis (2 skill lain) | 72,3% | 97,1% | 99,9% | 0,841 |
| CBF saja, ruang profesi — generalis (15 skill lain) | 82,6% | 96,8% | 99,4% | 0,898 |
| Hibrida, ruang profesi — generalis (15 skill lain) | 66,5% | 94,8% | 99,2% | 0,805 |
| CBF saja, ruang global — generalis (15 skill lain) | 90,4% | 98,7% | 99,9% | 0,945 |
| Hibrida, ruang global — generalis (15 skill lain) | 67,2% | 94,7% | 99,4% | 0,809 |

### A.5 Kurva ketahanan terhadap derau

Derau minat (σ) dibesarkan; keahlian tetap seperti persona bawaan:

| σ | Hibrida bawaan (korelasi, α = 0,5) Hit@1 | KBF saja Hit@1 | CBF saja Hit@1 | Baseline: kecocokan keahlian Jaccard Hit@1 |
|---:|---:|---:|---:|---:|
| 0,06 | 73,1% | 78,0% | 93,0% | 98,6% |
| 0,12 | 72,1% | 74,9% | 93,0% | 98,6% |
| 0,20 | 71,3% | 55,6% | 93,0% | 98,6% |
| 0,30 | 70,3% | 38,6% | 93,0% | 98,6% |
| 0,40 | 69,4% | 30,1% | 93,0% | 98,6% |

Keahlian makin sedikit (peluang memiliki keahlian profesi dikalikan faktor), σ = 0,20:

| faktor keahlian | Hibrida bawaan (korelasi, α = 0,5) Hit@1 | KBF saja Hit@1 | CBF saja Hit@1 | Baseline: kecocokan keahlian Jaccard Hit@1 |
|---:|---:|---:|---:|---:|
| 1,00 | 71,3% | 55,6% | 93,0% | 98,6% |
| 0,60 | 58,6% | 53,4% | 77,6% | 94,1% |
| 0,35 | 43,6% | 58,4% | 56,1% | 74,9% |
| 0,15 | 25,4% | 56,1% | 24,6% | 33,9% |

### A.6 H1: minat bidang pada pengguna berkeahlian sedikit

1400 persona dengan 2–4 keahlian profesi; pengalaman memenuhi syarat. Uji McNemar pada Hit@3.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (korelasi, α = 0,5) | 43,3% (40,7%–45,9%) | 83,9% | 94,6% | 0,642 (0,625–0,659) | acuan | acuan |
| Hibrida tanpa minat bidang | 36,6% (34,2%–39,2%) | 71,1% | 84,8% | 0,567 (0,548–0,585) | < 0,001 | < 0,001 |
| KBF saja | 73,7% (71,3%–76,0%) | 95,1% | 99,6% | 0,838 (0,823–0,852) | < 0,001 | < 0,001 |
| CBF saja | 52,4% (49,7%–55,0%) | 76,6% | 85,0% | 0,668 (0,649–0,686) | < 0,001 | 0,005 |
| Baseline: kecocokan keahlian Jaccard | 52,2% (49,6%–54,8%) | 79,9% | 89,8% | 0,678 (0,660–0,697) | 0,003 | < 0,001 |

### A.7 H2: kesiapan pengalaman bagi mahasiswa

520 persona mahasiswa (pengalaman 0 tahun, 3–6 keahlian) dari 13 profesi tingkat awal. Profesi senior = 12 profesi bersyarat pengalaman ≥ 2 tahun.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (korelasi, α = 0,5) | 66,0% (61,8%–69,9%) | 96,0% | 99,2% | 0,807 (0,785–0,830) | acuan | acuan |
| Hibrida tanpa kesiapan pengalaman | 65,4% (61,2%–69,3%) | 94,4% | 98,5% | 0,797 (0,774–0,822) | 0,008 | 0,003 |

| Konfigurasi | Porsi profesi senior di 5 teratas |
|---|---:|
| Hibrida bawaan (korelasi, α = 0,5) | 7,9% |
| Hibrida tanpa kesiapan pengalaman | 21,4% |

Wilcoxon porsi senior per persona: p = < 0,001.

### A.8 Pengaruh indeks stabilitas (proksi) bagi pengguna bertanggungan

1400 persona bertanggungan.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (korelasi, α = 0,5) | 68,8% (66,3%–71,2%) | 95,4% | 99,3% | 0,819 (0,804–0,833) | acuan | acuan |
| Hibrida tanpa stabilitas kerja | 70,6% (68,1%–72,9%) | 96,2% | 99,6% | 0,830 (0,816–0,844) | < 0,001 | < 0,001 |

Daftar lima teratas berubah pada 30,3% persona bila komponen stabilitas dibuang.

### A.9 Dampak menghapus kepribadian

Persona pemula (2–4 keahlian). Uji McNemar pada Hit@3 terhadap hibrida bawaan (tanpa kepribadian).

Kepribadian persona sesuai profil ideal (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (korelasi, α = 0,5) | 41,2% (38,7%–43,8%) | 82,1% | 93,3% | 0,628 (0,611–0,646) | acuan | acuan |
| Hibrida dengan kepribadian (rancangan sebelumnya) | 38,9% (36,4%–41,5%) | 81,1% | 92,1% | 0,612 (0,595–0,629) | 0,017 | < 0,001 |

Kepribadian persona acak (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (korelasi, α = 0,5) | 42,8% (40,2%–45,4%) | 82,4% | 94,3% | 0,637 (0,620–0,654) | acuan | acuan |
| Hibrida dengan kepribadian (rancangan sebelumnya) | 40,6% (38,0%–43,2%) | 79,9% | 92,6% | 0,617 (0,599–0,634) | < 0,001 | < 0,001 |

## C. Uji pada lowongan nyata

863 lowongan LinkedIn unik (April–Juli 2026) yang judulnya terpetakan ke profesi data/AI dan menyebut ≥ 3 keahlian (median 7). Keahlian yang disebut lowongan menjadi profil, judul lowongan menjadi jawaban benar, dan peringkat dihitung di antara 35 profesi. Uji McNemar pada Hit@3.

> Sebagian relasi keahlian profesi data di basis pengetahuan diringkas dari lowongan yang sama, sehingga uji ini
> belum sepenuhnya lepas; tetapi kasusnya teks lowongan apa adanya, bukan persona yang dibangkitkan mesin.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| CBF gabungan (bawaan) | 34,1% (31,0%–37,3%) | 75,3% | 84,1% | 0,563 (0,541–0,586) | acuan | acuan |
| CBF cosine murni | 41,7% (38,5%–45,0%) | 73,6% | 85,4% | 0,604 (0,581–0,628) | 0,011 | < 0,001 |
| Baseline: kecocokan keahlian Jaccard | 35,0% (31,9%–38,2%) | 63,2% | 78,3% | 0,528 (0,503–0,552) | < 0,001 | < 0,001 |
| CBF gabungan, tanpa relasi kurasi | 33,6% (30,5%–36,8%) | 66,7% | 80,5% | 0,542 (0,518–0,565) | < 0,001 | 0,005 |
| Baseline: profesi terpopuler | 35,7% (32,6%–38,9%) | 70,1% | 93,5% | 0,570 (0,547–0,592) | 0,017 | 0,791 |
| Baseline: acak (nilai harapan) | 2,9% | 8,6% | 14,3% | 0,118 | – | – |

| Profesi | n | Hit@1 | Hit@3 (95% CI) | MRR |
|---|---:|---:|---:|---:|
| Data Analyst | 308 | 31,2% | 80,5% (75,7%–84,6%) | 0,567 |
| Business Intelligence Developer | 90 | 32,2% | 83,3% (74,3%–89,6%) | 0,568 |
| Data Engineer | 179 | 38,5% | 78,2% (71,6%–83,6%) | 0,597 |
| Data Scientist | 112 | 19,6% | 70,5% (61,5%–78,2%) | 0,461 |
| Machine Learning Engineer | 44 | 36,4% | 65,9% (51,1%–78,1%) | 0,550 |
| AI Engineer | 118 | 44,1% | 57,6% (48,6%–66,2%) | 0,563 |
| Computer Vision Engineer | 10 | 80,0% | 90,0% (59,6%–98,2%) | 0,875 |
| NLP Engineer | 2 | 100,0% | 100,0% (34,2%–100,0%) | 1,000 |

Pasangan yang paling sering tertukar di peringkat pertama (jawaban benar → tebakan):

- Data Analyst → Business Intelligence Developer: 112 lowongan
- Data Engineer → Business Intelligence Developer: 44 lowongan
- Business Intelligence Developer → Data Analyst: 37 lowongan
- Data Engineer → Database Administrator: 31 lowongan
- Data Scientist → Data Analyst: 30 lowongan
- Data Analyst → Technical Writer: 30 lowongan

### C.2 Komponen kNN (collaborative filtering berbasis tetangga)

Validasi silang 5-lipat berstrata pada 863 lowongan (8 profesi). Tiap lowongan uji dicarikan tetangga terdekat di antara lowongan LATIH (cosine skill × IDF), lalu profesi tetangganya di-vote berbobot kemiripan. Bobot campuran w dan banyak tetangga k dipelajari dari data latih tiap lipatan (validasi dalam 80/20, MRR tertinggi), bukan ditentukan.

Karena tetangga hanya berasal dari profesi yang ada di data, kNN otomatis memilih di antara 8 profesi itu. Pembanding yang adil karenanya CBF yang juga dibatasi ke profesi tersebut (acuan uji McNemar pada Hit@3 di bawah); CBF di antara 35 profesi tetap ditampilkan.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| CBF saja | 34,1% (31,0%–37,3%) | 75,3% | 84,1% | 0,563 (0,541–0,586) | < 0,001 | < 0,001 |
| CBF, dibatasi profesi di data | 49,2% (45,9%–52,6%) | 89,0% | 96,8% | 0,698 (0,678–0,719) | acuan | acuan |
| kNN saja | 70,9% (67,8%–73,8%) | 93,9% | 96,9% | 0,825 (0,807–0,843) | < 0,001 | < 0,001 |
| CBF + kNN (w, k dipelajari) | 70,3% (67,2%–73,3%) | 93,2% | 96,5% | 0,823 (0,804–0,842) | < 0,001 | < 0,001 |

| Lipatan | w terpilih | k terpilih |
|---:|---:|---:|
| 1 | 0,7 | 5 |
| 2 | 0,6 | 5 |
| 3 | 0,4 | 40 |
| 4 | 0,2 | 5 |
| 5 | 0,4 | 10 |

Rata-rata w terpilih 0,46. Nilai yang berbeda antarlipatan menunjukkan bobot campuran belum stabil pada data sebesar ini; di aplikasi porsi kNN dibatasi dan menyusut menurut banyaknya kasus (lihat app/knn.py).

## B. Data responden

3 responden, 0 di antaranya profesional yang mengisi profesi aktual.

### B.1 Hit Rate terhadap profesi aktual (uji pakar)

Belum ada responden profesional.

### B.2 Precision@K dari penilaian relevansi

| K | Precision@K | n responden |
|---:|---:|---:|
| 1 | 100,0% | 1 |
| 3 | 66,7% | 1 |
| 5 | 60,0% | 1 |

### B.3 Usability (SUS)

Rata-rata **50,0** dari 1 responden (95% CI 50,0–50,0; ambang proposal: ≥ 68).

### B.3b Evaluasi penjelasan rekomendasi

1 responden. Rata-rata keseluruhan **5,00** dari 5 (95% CI 5,00–5,00); 100,0% responden rata-ratanya ≥ 4.

| Butir | Rata-rata |
|---|---:|
| Saya paham mengapa profesi-profesi tersebut direkomendasikan kepada saya. | 5,00 |
| Rincian poin dan alasan membantu saya menilai apakah rekomendasinya tepat. | 5,00 |
| Saya percaya rekomendasi profesi dari sistem ini. | 5,00 |
| Penjelasan skill yang belum saya kuasai membuat saya tahu apa yang harus dipelajari. | 5,00 |

### B.4 Reliabilitas kuesioner (Cronbach's α)

| Skala | α |
|---|---:|
| RIASEC R | – |
| RIASEC I | – |
| RIASEC A | – |
| RIASEC S | – |
| RIASEC E | – |
| RIASEC C | – |

Tiga butir per tipe RIASEC. Koefisien baru dihitung setelah ada minimal 10 responden.

### B.4b Relevansi menurut label skor

Porsi rekomendasi yang dinilai relevan oleh responden pada tiap label. Label yang baik menunjukkan porsi relevan yang menurun dari Sangat Cocok ke Kurang Cocok.

| Label | Porsi relevan | n penilaian |
|---|---:|---:|
| Sangat Cocok | – | 0 |
| Cocok | 50,0% | 4 |
| Cukup Cocok | 100,0% | 1 |
| Kurang Cocok | – | 0 |

### B.5 Skill di luar pilihan

Rata-rata 37.7 skill dipilih per responden. Skill yang diketik sendiri karena tidak ada di pilihan (bahan perluasan basis pengetahuan):

Belum ada.


### C.3 kNN lowongan pada 35 profesi

Kasus: 6516 lowongan publik berlabel (35 profesi, paling banyak 200 per profesi), diambil dari 82.204 lowongan Djinni (2020–2023) dan LinkedIn (2023) yang judulnya terpetakan ke profesi dan menyebut ≥ 3 skill (scripts/olah_lowongan_publik.py). Skill lowongan menjadi profil, profesi dari judul menjadi jawaban benar, peringkat di antara 35 profesi. Uji McNemar pada Hit@1 dan Wilcoxon pada reciprocal rank terhadap CBF saja.

Validasi silang 5-lipat berstrata. β (porsi kNN di sisi skill) dan k dipelajari dari data latih tiap lipatan; lowongan uji tidak pernah menjadi tetangga dan tidak ikut menghitung IDF.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| CBF saja | 42,7% (41,5%–43,9%) | 69,9% | 80,6% | 0,590 (0,581–0,599) | acuan | acuan |
| kNN lowongan saja | 54,4% (53,2%–55,6%) | 78,8% | 86,3% | 0,684 (0,675–0,693) | < 0,001 | < 0,001 |
| CBF + kNN lowongan (β, k dipelajari per lipatan) | 54,7% (53,5%–55,9%) | 79,2% | 87,1% | 0,688 (0,679–0,696) | < 0,001 | < 0,001 |
| CBF + kNN lowongan (bawaan: β = 0,5, k = 20) | 54,6% (53,4%–55,8%) | 79,2% | 87,0% | 0,688 (0,679–0,697) | < 0,001 | < 0,001 |

| Lipatan | β terpilih | k terpilih |
|---:|---:|---:|
| 1 | 0,2 | 20 |
| 2 | 0,5 | 40 |
| 3 | 0,3 | 20 |
| 4 | 1,0 | 40 |
| 5 | 0,6 | 20 |

Rata-rata β terpilih 0,52; aplikasi memakai nilai bawaan yang tertulis di baris tabel.

#### Uji eksternal (konfigurasi bawaan, seluruh kasus lowongan sebagai tetangga)

Jobstreet Malaysia 2025, 385 lowongan:

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| CBF saja | 31,7% (27,2%–36,5%) | 53,2% | 68,3% | 0,473 (0,433–0,511) | acuan | acuan |
| kNN lowongan saja | 43,4% (38,5%–48,4%) | 64,9% | 71,2% | 0,563 (0,522–0,604) | < 0,001 | < 0,001 |
| CBF + kNN lowongan (bawaan: β = 0,5, k = 20) | 42,9% (38,0%–47,8%) | 64,4% | 72,2% | 0,563 (0,521–0,604) | < 0,001 | < 0,001 |

LinkedIn Indonesia 2026 (8 profesi data/AI), 863 lowongan:

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| CBF saja | 34,1% (31,0%–37,3%) | 75,3% | 84,1% | 0,563 (0,541–0,586) | acuan | acuan |
| kNN lowongan saja | 47,0% (43,7%–50,4%) | 70,9% | 87,5% | 0,627 (0,601–0,651) | < 0,001 | < 0,001 |
| CBF + kNN lowongan (bawaan: β = 0,5, k = 20) | 46,6% (43,3%–49,9%) | 76,0% | 86,7% | 0,632 (0,607–0,656) | < 0,001 | < 0,001 |

#### Hit@1 per profesi (validasi silang)

| Profesi | n | CBF saja | CBF + kNN lowongan (bawaan) |
|---|---:|---:|---:|
| Frontend Developer | 200 | 67,0% | 74,5% |
| Backend Developer | 200 | 6,0% | 29,5% |
| Fullstack Developer | 200 | 24,0% | 59,5% |
| Mobile Developer (Android) | 200 | 79,0% | 83,0% |
| Mobile Developer (iOS) | 200 | 86,5% | 86,5% |
| Mobile Developer (Flutter/React Native) | 200 | 24,5% | 88,0% |
| Data Analyst | 200 | 23,0% | 47,5% |
| Business Intelligence Developer | 200 | 53,5% | 47,5% |
| Data Engineer | 200 | 35,0% | 47,0% |
| Data Scientist | 200 | 34,5% | 47,0% |
| Machine Learning Engineer | 200 | 24,5% | 46,5% |
| AI Engineer | 44 | 4,5% | 0,0% |
| Computer Vision Engineer | 161 | 77,6% | 77,6% |
| NLP Engineer | 58 | 37,9% | 36,2% |
| DevOps Engineer | 200 | 28,5% | 44,5% |
| Cloud Engineer | 200 | 36,5% | 20,5% |
| Site Reliability Engineer | 200 | 36,0% | 39,0% |
| Cybersecurity Analyst | 200 | 0,5% | 18,5% |
| Penetration Tester | 53 | 60,4% | 50,9% |
| UI/UX Designer | 200 | 73,0% | 88,5% |
| Product Manager | 200 | 0,5% | 9,0% |
| QA Engineer / Software Tester | 200 | 36,5% | 49,0% |
| IT Project Manager | 200 | 68,0% | 55,5% |
| IT Support / Helpdesk | 200 | 7,0% | 10,0% |
| System Administrator | 200 | 24,0% | 38,0% |
| Network Engineer | 200 | 35,5% | 61,0% |
| Database Administrator | 200 | 67,5% | 62,5% |
| Scrum Master / Agile Coach | 200 | 66,5% | 54,0% |
| Digital Marketing Analyst | 200 | 63,5% | 85,0% |
| Game Developer | 200 | 74,5% | 85,0% |
| IT Business Analyst | 200 | 13,5% | 38,0% |
| ERP Consultant / Developer | 200 | 32,5% | 76,5% |
| Blockchain Developer | 200 | 65,0% | 78,0% |
| IoT Engineer | 200 | 38,5% | 69,5% |
| Technical Writer | 200 | 75,5% | 55,0% |


### B.6 Komponen kNN pada responden profesional

Baru 0 profesional yang merasa cocok dengan profesinya; uji leave-one-out dijalankan setelah ada minimal 10.

