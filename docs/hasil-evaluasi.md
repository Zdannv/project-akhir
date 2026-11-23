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
| KBF saja (fuzzy Tahani, α = 1,0) | 54,6% (52,0%–57,2%) | 88,5% | 95,1% | 0,716 (0,698–0,733) | < 0,001 | < 0,001 |
| KBF saja (pembobotan, α = 1,0) | 74,5% (72,2%–76,7%) | 96,2% | 99,6% | 0,844 (0,830–0,858) | < 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 72,3% (69,9%–74,6%) | 97,1% | 99,9% | 0,841 (0,827–0,854) | < 0,001 | < 0,001 |
| CBF saja (α = 0,0, tanpa kNN lowongan) | 91,0% (89,4%–92,4%) | 99,1% | 99,9% | 0,949 (0,941–0,958) | < 0,001 | < 0,001 |
| Sisi skill: CBF + kNN lowongan (α = 0,0) | 64,6% (62,0%–67,0%) | 90,6% | 97,8% | 0,780 (0,765–0,797) | < 0,001 | < 0,001 |
| Hibrida tanpa kNN lowongan (β = 0, rancangan sebelumnya) | 83,3% (81,2%–85,1%) | 98,6% | 100,0% | 0,906 (0,895–0,918) | 0,003 | 0,003 |
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 79,6% (77,5%–81,7%) | 98,1% | 99,6% | 0,885 (0,872–0,897) | acuan | acuan |
| Hibrida dengan bobot KBF proposal (α = 0,5) | 68,6% (66,1%–70,9%) | 94,8% | 98,9% | 0,814 (0,800–0,829) | < 0,001 | < 0,001 |
| Hibrida dengan cosine murni (α = 0,5) | 81,1% (79,0%–83,1%) | 98,4% | 99,6% | 0,894 (0,883–0,906) | < 0,001 | < 0,001 |
| Hibrida proposal (Iachan, α = 0,6) | 88,9% (87,2%–90,5%) | 97,9% | 99,4% | 0,934 (0,925–0,944) | < 0,001 | < 0,001 |
| Hibrida tanpa RIASEC (α = 0,5) | 73,8% (71,4%–76,0%) | 97,5% | 99,6% | 0,851 (0,837–0,864) | < 0,001 | < 0,001 |
| Hibrida dengan kepribadian (rancangan sebelumnya) | 71,6% (69,2%–73,9%) | 96,9% | 99,6% | 0,836 (0,822–0,850) | < 0,001 | < 0,001 |
| Baseline: RIASEC saja (indeks Iachan) | 18,1% (16,1%–20,2%) | 35,2% | 44,2% | 0,324 (0,306–0,343) | < 0,001 | < 0,001 |
| Baseline: RIASEC saja (korelasi) | 34,5% (32,1%–37,0%) | 66,4% | 77,6% | 0,534 (0,515–0,553) | < 0,001 | < 0,001 |
| Baseline: kecocokan keahlian Jaccard | 98,6% (97,9%–99,1%) | 100,0% | 100,0% | 0,993 (0,990–0,996) | < 0,001 | < 0,001 |
| Baseline: acak (nilai harapan) | 2,9% | 8,6% | 14,3% | 0,118 | – | – |

### A.2 Kepekaan terhadap α

Kongruensi minat berbasis korelasi (bawaan):

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| α = 0,0 | 64,6% | 90,6% | 97,8% | 0,780 |
| α = 0,1 | 66,9% | 94,0% | 98,6% | 0,802 |
| α = 0,2 | 69,1% | 95,9% | 99,2% | 0,820 |
| α = 0,3 | 72,6% | 96,8% | 99,6% | 0,843 |
| α = 0,4 | 77,3% | 97,6% | 99,6% | 0,871 |
| α = 0,5 | 79,6% | 98,1% | 99,6% | 0,885 |
| α = 0,6 | 77,7% | 97,7% | 99,6% | 0,873 |
| α = 0,7 | 74,3% | 96,9% | 99,4% | 0,853 |
| α = 0,8 | 69,8% | 95,6% | 99,2% | 0,826 |
| α = 0,9 | 65,5% | 94,2% | 98,8% | 0,797 |
| α = 1,0 | 54,6% | 88,5% | 95,1% | 0,716 |

Kongruensi minat dengan indeks Iachan (proposal):

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| α = 0,0 | 64,6% | 90,6% | 97,8% | 0,780 |
| α = 0,1 | 66,6% | 93,1% | 98,3% | 0,799 |
| α = 0,2 | 68,4% | 94,3% | 98,8% | 0,813 |
| α = 0,3 | 72,1% | 94,7% | 98,7% | 0,835 |
| α = 0,4 | 75,9% | 94,7% | 98,3% | 0,855 |
| α = 0,5 | 75,4% | 94,5% | 98,2% | 0,851 |
| α = 0,6 | 72,1% | 93,6% | 98,1% | 0,830 |
| α = 0,7 | 67,5% | 91,9% | 97,9% | 0,800 |
| α = 0,8 | 61,8% | 90,5% | 97,6% | 0,766 |
| α = 0,9 | 58,6% | 88,2% | 97,1% | 0,742 |
| α = 1,0 | 43,2% | 68,3% | 77,4% | 0,576 |

### A.3 Ukuran kongruensi RIASEC

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| Hibrida, iachan | 75,4% | 94,5% | 98,2% | 0,851 |
| Hibrida, korelasi | 79,6% | 98,1% | 99,6% | 0,885 |
| KBF saja, iachan | 43,2% | 68,3% | 77,4% | 0,576 |
| KBF saja, korelasi | 54,6% | 88,5% | 95,1% | 0,716 |

### A.4 Ruang vektor CBF

Cosine pada seluruh kosakata skill (`global`, bawaan) dibandingkan dengan cosine pada skill profesi
saja (`profesi`), untuk persona spesialis dan generalis.

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| CBF saja, ruang profesi — spesialis (2 skill lain) | 84,1% | 97,7% | 99,7% | 0,909 |
| Hibrida, ruang profesi — spesialis (2 skill lain) | 78,4% | 97,8% | 99,6% | 0,877 |
| CBF saja, ruang global — spesialis (2 skill lain) | 91,0% | 99,1% | 99,9% | 0,949 |
| Hibrida, ruang global — spesialis (2 skill lain) | 79,6% | 98,1% | 99,6% | 0,885 |
| CBF saja, ruang profesi — generalis (15 skill lain) | 82,6% | 96,8% | 99,4% | 0,898 |
| Hibrida, ruang profesi — generalis (15 skill lain) | 74,1% | 96,7% | 99,1% | 0,854 |
| CBF saja, ruang global — generalis (15 skill lain) | 90,4% | 98,7% | 99,9% | 0,945 |
| Hibrida, ruang global — generalis (15 skill lain) | 74,9% | 96,9% | 99,1% | 0,859 |

### A.5 Kurva ketahanan terhadap derau

Derau minat (σ) dibesarkan; keahlian tetap seperti persona bawaan:

| σ | Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) Hit@1 | KBF saja Hit@1 | CBF saja Hit@1 | Baseline: kecocokan keahlian Jaccard Hit@1 |
|---:|---:|---:|---:|---:|
| 0,06 | 80,0% | 58,4% | 93,0% | 98,6% |
| 0,12 | 78,0% | 54,9% | 93,0% | 98,6% |
| 0,20 | 73,1% | 35,0% | 93,0% | 98,6% |
| 0,30 | 66,3% | 21,0% | 93,0% | 98,6% |
| 0,40 | 64,4% | 12,6% | 93,0% | 98,6% |

Keahlian makin sedikit (peluang memiliki keahlian profesi dikalikan faktor), σ = 0,20:

| faktor keahlian | Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) Hit@1 | KBF saja Hit@1 | CBF saja Hit@1 | Baseline: kecocokan keahlian Jaccard Hit@1 |
|---:|---:|---:|---:|---:|
| 1,00 | 73,1% | 35,0% | 93,0% | 98,6% |
| 0,60 | 64,1% | 38,4% | 77,6% | 94,1% |
| 0,35 | 54,0% | 38,7% | 56,1% | 74,9% |
| 0,15 | 38,0% | 36,3% | 24,6% | 33,9% |

### A.6 H1: minat bidang pada pengguna berkeahlian sedikit

1400 persona dengan 2–4 keahlian profesi; pengalaman memenuhi syarat. Uji McNemar pada Hit@3.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 60,2% (57,6%–62,7%) | 90,9% | 97,6% | 0,758 (0,742–0,774) | acuan | acuan |
| Hibrida tanpa minat bidang | 46,9% (44,3%–49,5%) | 73,0% | 83,1% | 0,625 (0,605–0,645) | < 0,001 | < 0,001 |
| KBF saja | 52,1% (49,5%–54,8%) | 88,6% | 94,4% | 0,700 (0,683–0,717) | 0,013 | < 0,001 |
| CBF saja | 52,4% (49,7%–55,0%) | 76,6% | 85,0% | 0,667 (0,649–0,685) | < 0,001 | < 0,001 |
| Baseline: kecocokan keahlian Jaccard | 52,2% (49,6%–54,8%) | 79,9% | 89,8% | 0,678 (0,660–0,697) | < 0,001 | < 0,001 |

### A.7 H2: kesiapan pengalaman bagi mahasiswa

520 persona mahasiswa (pengalaman 0 tahun, 3–6 keahlian) dari 13 profesi tingkat awal. Profesi senior = 12 profesi bersyarat pengalaman ≥ 2 tahun.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 85,8% (82,5%–88,5%) | 96,9% | 98,5% | 0,915 (0,898–0,933) | acuan | acuan |
| Hibrida tanpa kesiapan pengalaman | 82,9% (79,4%–85,9%) | 95,2% | 98,1% | 0,891 (0,871–0,911) | 0,004 | < 0,001 |

| Konfigurasi | Porsi profesi senior di 5 teratas |
|---|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 14,7% |
| Hibrida tanpa kesiapan pengalaman | 20,9% |

Wilcoxon porsi senior per persona: p = < 0,001.

### A.8 Pengaruh indeks stabilitas (proksi) bagi pengguna bertanggungan

1400 persona bertanggungan.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 74,3% (71,9%–76,5%) | 96,4% | 99,3% | 0,852 (0,837–0,866) | acuan | acuan |
| Hibrida tanpa stabilitas kerja | 76,0% (73,7%–78,2%) | 96,9% | 99,4% | 0,863 (0,849–0,876) | < 0,001 | < 0,001 |

Daftar lima teratas berubah pada 2,4% persona bila komponen stabilitas dibuang.

### A.9 Dampak menghapus kepribadian

Persona pemula (2–4 keahlian). Uji McNemar pada Hit@3 terhadap hibrida bawaan (tanpa kepribadian).

Kepribadian persona sesuai profil ideal (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 62,6% (60,1%–65,1%) | 91,7% | 95,9% | 0,770 (0,754–0,786) | acuan | acuan |
| Hibrida dengan kepribadian (rancangan sebelumnya) | 38,9% (36,4%–41,5%) | 81,1% | 92,1% | 0,612 (0,595–0,629) | < 0,001 | < 0,001 |

Kepribadian persona acak (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 61,9% (59,4%–64,4%) | 92,2% | 96,8% | 0,770 (0,754–0,786) | acuan | acuan |
| Hibrida dengan kepribadian (rancangan sebelumnya) | 40,6% (38,0%–43,2%) | 79,9% | 92,6% | 0,617 (0,599–0,634) | < 0,001 | < 0,001 |

### A.10 Fuzzy query Tahani pada KBF

Skor KBF bawaan adalah fire strength kueri fuzzy model Tahani (app/fuzzy.py): jawaban pengguna diterjemahkan menjadi kueri linguistik, misalnya *kecocokan minat TINGGI AND minat bidang TINGGI AND gaji (SEDANG OR TINGGI) AND pengalaman PEMULA*, tiap predikat diberi derajat keanggotaan 0–1, lalu AND = minimum. Himpunan fuzzy (RENDAH / SEDANG / TINGGI; bahu kiri, segitiga, bahu kanan):

| Variabel | Satuan | a | b | c |
|---|---|---:|---:|---:|
| Kecocokan minat (RIASEC) (RENDAH / SEDANG / TINGGI) | 0 - 1 | 0,60 | 0,80 | 1,00 |
| Minat bidang kerja (RENDAH / SEDANG / TINGGI) | 0 - 1 | 0,25 | 0,50 | 0,75 |
| Gaji (RENDAH / SEDANG / TINGGI) | juta rupiah/bulan | 8,00 | 12,00 | 18,00 |
| Pengalaman (PEMULA / MENENGAH / SENIOR) | tahun | 0,00 | 1,50 | 3,00 |
| Stabilitas kerja (RENDAH / SEDANG / TINGGI) | 0 - 1 | 0,60 | 0,75 | 0,90 |

Pembanding: **Hibrida dengan kueri tegas (tanpa fuzzy)** memakai kueri yang sama, tetapi tiap syarat hanya terpenuhi atau tidak (potongan α = 0,5), seperti kueri basis data biasa; **Hibrida dengan KBF pembobotan (rancangan sebelumnya)** adalah jumlah berbobot komponen. Uji McNemar pada Hit@1 terhadap hibrida bawaan.

Persona umum (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 79,3% (77,1%–81,3%) | 98,1% | 99,6% | 0,883 (0,870–0,895) | acuan | acuan |
| Hibrida dengan kueri tegas (tanpa fuzzy) | 75,9% (73,6%–78,1%) | 96,4% | 99,4% | 0,860 (0,846–0,872) | < 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 72,1% (69,7%–74,4%) | 96,7% | 99,6% | 0,839 (0,824–0,852) | < 0,001 | < 0,001 |

Persona pemula (2–4 keahlian) (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 61,4% (58,8%–63,9%) | 91,5% | 96,4% | 0,766 (0,749–0,783) | acuan | acuan |
| Hibrida dengan kueri tegas (tanpa fuzzy) | 62,8% (60,2%–65,3%) | 91,1% | 95,9% | 0,769 (0,751–0,785) | 0,179 | 0,657 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 41,4% (38,8%–44,0%) | 84,0% | 94,6% | 0,635 (0,617–0,651) | < 0,001 | < 0,001 |

Persona mahasiswa (0 tahun) (920 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 80,3% (77,6%–82,8%) | 98,3% | 99,5% | 0,889 (0,873–0,903) | acuan | acuan |
| Hibrida dengan kueri tegas (tanpa fuzzy) | 70,1% (67,1%–73,0%) | 93,6% | 98,5% | 0,814 (0,795–0,833) | < 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 77,0% (74,1%–79,6%) | 97,7% | 99,5% | 0,871 (0,855–0,886) | 0,007 | 0,006 |

Persona bertanggungan (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 76,2% (73,9%–78,4%) | 97,3% | 99,4% | 0,866 (0,853–0,879) | acuan | acuan |
| Hibrida dengan kueri tegas (tanpa fuzzy) | 72,4% (70,0%–74,6%) | 96,3% | 99,4% | 0,840 (0,825–0,854) | < 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 68,9% (66,5%–71,3%) | 96,4% | 99,7% | 0,823 (0,809–0,837) | < 0,001 | < 0,001 |

Kepekaan batas himpunan kecocokan minat (a / b / c), persona umum, hibrida bawaan:

| a / b / c | Hit@1 | Hit@3 | MRR |
|---|---:|---:|---:|
| 0,4 / 0,6 / 0,8 | 74,4% | 97,1% | 0,854 |
| 0,5 / 0,7 / 0,9 | 75,4% | 97,6% | 0,860 |
| 0,6 / 0,8 / 1,0 | 79,3% | 98,1% | 0,883 |

Batas yang dipakai aplikasi 0,6 / 0,8 / 1,0. Batas dipilih dari uji ini, jadi selisihnya adalah hasil penyetelan pada simulasi; bandingkan ketiganya dengan KBF pembobotan pada kelompok umum di atas.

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

4 responden, 0 di antaranya profesional yang mengisi profesi aktual.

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

Rata-rata 29.5 skill dipilih per responden. Skill yang diketik sendiri karena tidak ada di pilihan (bahan perluasan basis pengetahuan):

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

