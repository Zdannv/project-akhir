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
| KBF saja (fuzzy Tahani, α = 1,0) | 66,8% (64,3%–69,2%) | 94,0% | 98,0% | 0,802 (0,788–0,818) | < 0,001 | < 0,001 |
| KBF saja (pembobotan, α = 1,0) | 64,9% (62,3%–67,3%) | 94,7% | 99,5% | 0,790 (0,774–0,805) | < 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 71,1% (68,7%–73,5%) | 97,2% | 99,7% | 0,835 (0,821–0,848) | < 0,001 | < 0,001 |
| CBF saja (α = 0,0, tanpa kNN lowongan) | 92,7% (91,2%–94,0%) | 99,0% | 100,0% | 0,959 (0,951–0,966) | < 0,001 | < 0,001 |
| Sisi skill: CBF + kNN lowongan (α = 0,0) | 63,0% (60,4%–65,5%) | 91,9% | 96,8% | 0,776 (0,760–0,791) | < 0,001 | < 0,001 |
| Hibrida tanpa kNN lowongan (β = 0, rancangan sebelumnya) | 90,4% (88,7%–91,8%) | 99,0% | 99,9% | 0,944 (0,935–0,953) | < 0,001 | < 0,001 |
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 83,9% (81,9%–85,8%) | 98,6% | 99,4% | 0,909 (0,898–0,920) | acuan | acuan |
| Hibrida dengan bobot KBF proposal (α = 0,5) | 67,3% (64,8%–69,7%) | 95,3% | 98,9% | 0,808 (0,793–0,822) | < 0,001 | < 0,001 |
| Hibrida dengan cosine murni (α = 0,5) | 84,9% (82,9%–86,6%) | 98,9% | 99,6% | 0,915 (0,905–0,926) | 0,004 | < 0,001 |
| Hibrida proposal (Iachan, α = 0,6) | 86,4% (84,5%–88,1%) | 97,2% | 98,7% | 0,917 (0,906–0,928) | 0,071 | 0,479 |
| Hibrida tanpa RIASEC (α = 0,5) | 81,0% (78,9%–83,0%) | 97,9% | 99,4% | 0,892 (0,880–0,904) | < 0,001 | < 0,001 |
| Hibrida dengan kepribadian (rancangan sebelumnya) | 70,1% (67,7%–72,5%) | 97,0% | 99,7% | 0,830 (0,815–0,842) | < 0,001 | < 0,001 |
| Baseline: RIASEC saja (indeks Iachan) | 16,5% (14,6%–18,5%) | 33,9% | 42,9% | 0,309 (0,290–0,326) | < 0,001 | < 0,001 |
| Baseline: RIASEC saja (korelasi) | 34,1% (31,7%–36,7%) | 64,4% | 77,6% | 0,527 (0,509–0,545) | < 0,001 | < 0,001 |
| Baseline: kecocokan keahlian Jaccard | 98,8% (98,1%–99,2%) | 99,9% | 100,0% | 0,994 (0,990–0,996) | < 0,001 | < 0,001 |
| Baseline: acak (nilai harapan) | 2,9% | 8,6% | 14,3% | 0,118 | – | – |

### A.2 Kepekaan terhadap α

Kongruensi minat berbasis korelasi (bawaan):

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| α = 0,0 | 63,0% | 91,9% | 96,8% | 0,776 |
| α = 0,1 | 65,6% | 94,8% | 98,4% | 0,800 |
| α = 0,2 | 70,6% | 96,6% | 99,1% | 0,832 |
| α = 0,3 | 75,4% | 98,1% | 99,5% | 0,863 |
| α = 0,4 | 81,1% | 98,6% | 99,5% | 0,895 |
| α = 0,5 | 83,9% | 98,6% | 99,4% | 0,909 |
| α = 0,6 | 83,7% | 98,5% | 99,4% | 0,908 |
| α = 0,7 | 83,1% | 97,9% | 99,4% | 0,903 |
| α = 0,8 | 81,8% | 97,4% | 99,1% | 0,894 |
| α = 0,9 | 78,4% | 96,5% | 99,0% | 0,873 |
| α = 1,0 | 66,8% | 94,0% | 98,0% | 0,802 |

Kongruensi minat dengan indeks Iachan (proposal):

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| α = 0,0 | 63,0% | 91,9% | 96,8% | 0,776 |
| α = 0,1 | 65,6% | 94,1% | 97,9% | 0,798 |
| α = 0,2 | 68,8% | 95,3% | 98,6% | 0,819 |
| α = 0,3 | 73,4% | 96,1% | 98,7% | 0,845 |
| α = 0,4 | 75,2% | 96,1% | 98,6% | 0,854 |
| α = 0,5 | 74,9% | 95,1% | 98,6% | 0,849 |
| α = 0,6 | 72,4% | 94,4% | 98,4% | 0,833 |
| α = 0,7 | 70,4% | 92,7% | 98,1% | 0,817 |
| α = 0,8 | 67,4% | 91,2% | 97,6% | 0,796 |
| α = 0,9 | 64,7% | 89,6% | 97,1% | 0,777 |
| α = 1,0 | 52,1% | 82,4% | 91,4% | 0,685 |

### A.3 Ukuran kongruensi RIASEC

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| Hibrida, iachan | 74,9% | 95,1% | 98,6% | 0,849 |
| Hibrida, korelasi | 83,9% | 98,6% | 99,4% | 0,909 |
| KBF saja, iachan | 52,1% | 82,4% | 91,4% | 0,685 |
| KBF saja, korelasi | 66,8% | 94,0% | 98,0% | 0,802 |

### A.4 Ruang vektor CBF

Cosine pada seluruh kosakata skill (`global`, bawaan) dibandingkan dengan cosine pada skill profesi
saja (`profesi`), untuk persona spesialis dan generalis.

| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |
|---|---:|---:|---:|---:|
| CBF saja, ruang profesi — spesialis (2 skill lain) | 85,4% | 98,2% | 99,9% | 0,918 |
| Hibrida, ruang profesi — spesialis (2 skill lain) | 83,3% | 98,4% | 99,4% | 0,905 |
| CBF saja, ruang global — spesialis (2 skill lain) | 92,7% | 99,0% | 100,0% | 0,959 |
| Hibrida, ruang global — spesialis (2 skill lain) | 83,9% | 98,6% | 99,4% | 0,909 |
| CBF saja, ruang profesi — generalis (15 skill lain) | 82,8% | 97,3% | 99,6% | 0,900 |
| Hibrida, ruang profesi — generalis (15 skill lain) | 81,1% | 97,8% | 99,4% | 0,893 |
| CBF saja, ruang global — generalis (15 skill lain) | 91,1% | 98,7% | 99,9% | 0,948 |
| Hibrida, ruang global — generalis (15 skill lain) | 81,4% | 97,7% | 99,4% | 0,895 |

### A.5 Kurva ketahanan terhadap derau

Derau minat (σ) dibesarkan; keahlian tetap seperti persona bawaan:

| σ | Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) Hit@1 | KBF saja Hit@1 | CBF saja Hit@1 | Baseline: kecocokan keahlian Jaccard Hit@1 |
|---:|---:|---:|---:|---:|
| 0,06 | 84,3% | 72,6% | 91,9% | 99,0% |
| 0,12 | 81,3% | 64,9% | 91,9% | 99,0% |
| 0,20 | 76,1% | 48,6% | 91,9% | 99,0% |
| 0,30 | 69,6% | 28,9% | 91,9% | 99,0% |
| 0,40 | 66,6% | 20,4% | 91,9% | 99,0% |

Keahlian makin sedikit (peluang memiliki keahlian profesi dikalikan faktor), σ = 0,20:

| faktor keahlian | Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) Hit@1 | KBF saja Hit@1 | CBF saja Hit@1 | Baseline: kecocokan keahlian Jaccard Hit@1 |
|---:|---:|---:|---:|---:|
| 1,00 | 76,1% | 48,6% | 91,9% | 99,0% |
| 0,60 | 63,7% | 44,3% | 77,0% | 93,6% |
| 0,35 | 54,7% | 44,0% | 54,9% | 73,9% |
| 0,15 | 44,6% | 46,1% | 29,1% | 35,6% |

### A.6 H1: minat bidang pada pengguna berkeahlian sedikit

1400 persona dengan 2–4 keahlian profesi; pengalaman memenuhi syarat. Uji McNemar pada Hit@3.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 71,1% (68,7%–73,5%) | 92,1% | 96,6% | 0,821 (0,805–0,836) | acuan | acuan |
| Hibrida tanpa minat bidang | 57,4% (54,7%–59,9%) | 84,3% | 92,6% | 0,722 (0,705–0,740) | < 0,001 | < 0,001 |
| KBF saja | 65,9% (63,4%–68,4%) | 93,3% | 98,0% | 0,795 (0,780–0,811) | 0,109 | < 0,001 |
| CBF saja | 51,5% (48,9%–54,1%) | 75,9% | 85,9% | 0,661 (0,643–0,680) | < 0,001 | < 0,001 |
| Baseline: kecocokan keahlian Jaccard | 54,2% (51,6%–56,8%) | 80,1% | 89,1% | 0,690 (0,670–0,709) | < 0,001 | < 0,001 |

### A.7 H2: kesiapan pengalaman bagi mahasiswa

520 persona mahasiswa (pengalaman 0 tahun, 3–6 keahlian) dari 13 profesi tingkat awal. Profesi senior = 12 profesi bersyarat pengalaman ≥ 2 tahun.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 88,7% (85,6%–91,1%) | 97,9% | 98,7% | 0,931 (0,914–0,947) | acuan | acuan |
| Hibrida tanpa kesiapan pengalaman | 85,2% (81,9%–88,0%) | 97,7% | 98,5% | 0,910 (0,891–0,928) | 1,000 | < 0,001 |

| Konfigurasi | Porsi profesi senior di 5 teratas |
|---|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 15,9% |
| Hibrida tanpa kesiapan pengalaman | 21,6% |

Wilcoxon porsi senior per persona: p = < 0,001.

### A.8 Pengaruh indeks stabilitas (proksi) bagi pengguna bertanggungan

1400 persona bertanggungan.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 79,6% (77,4%–81,6%) | 98,1% | 99,6% | 0,884 (0,872–0,896) | acuan | acuan |
| Hibrida tanpa stabilitas kerja | 83,4% (81,4%–85,3%) | 98,4% | 99,9% | 0,908 (0,897–0,919) | < 0,001 | < 0,001 |

Daftar lima teratas berubah pada 3,2% persona bila komponen stabilitas dibuang.

H3: porsi profesi berstabilitas RENDAH (Blockchain Developer, Mobile Developer (Flutter/React Native), Technical Writer) di lima teratas persona bertanggungan:

| Konfigurasi | Porsi profesi kurang stabil di 5 teratas |
|---|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 4,6% |
| Hibrida tanpa stabilitas kerja | 5,2% |

Wilcoxon per persona: p = < 0,001. Profesi asal persona dipilih tanpa memperhatikan stabilitas, sehingga predikat yang sengaja menurunkan profesi kurang stabil wajar menurunkan Hit@1 terhadap profesi asal; yang diuji di sini adalah apakah predikat itu bekerja sesuai tujuannya.

### A.9 Dampak menghapus kepribadian

Persona pemula (2–4 keahlian). Uji McNemar pada Hit@3 terhadap hibrida bawaan (tanpa kepribadian).

Kepribadian persona sesuai profil ideal (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 71,2% (68,8%–73,5%) | 94,6% | 97,8% | 0,828 (0,814–0,843) | acuan | acuan |
| Hibrida dengan kepribadian (rancangan sebelumnya) | 40,9% (38,4%–43,5%) | 81,4% | 93,1% | 0,623 (0,607–0,640) | < 0,001 | < 0,001 |

Kepribadian persona acak (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@3 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 72,3% (69,9%–74,6%) | 93,4% | 97,1% | 0,832 (0,817–0,847) | acuan | acuan |
| Hibrida dengan kepribadian (rancangan sebelumnya) | 39,0% (36,5%–41,6%) | 79,7% | 92,4% | 0,609 (0,592–0,626) | < 0,001 | < 0,001 |

### A.10 Fuzzy query Tahani pada KBF

Skor KBF bawaan adalah fire strength kueri fuzzy model Tahani (app/fuzzy.py): jawaban pengguna diterjemahkan menjadi kueri linguistik, misalnya *kecocokan minat TINGGI AND minat bidang TINGGI AND gaji NOT RENDAH AND pengalaman PEMULA*, tiap predikat diberi derajat keanggotaan 0–1 (NOT = 1 − derajat), lalu AND = minimum. Syarat "tingkat X atau lebih" ditulis sebagai NOT terhadap himpunan di bawahnya, karena OR (maksimum) dua himpunan yang tumpang-tindih turun ke 0,5 di titik temunya. Himpunan fuzzy (RENDAH / SEDANG / TINGGI; bahu kiri, segitiga, bahu kanan):

| Variabel | Satuan | a | b | c |
|---|---|---:|---:|---:|
| Kecocokan minat (RIASEC) (RENDAH / SEDANG / TINGGI) | 0 - 1 | 0,60 | 0,80 | 1,00 |
| Minat bidang kerja (RENDAH / SEDANG / TINGGI) | 0 - 1 | 0,25 | 0,50 | 0,75 |
| Gaji (RENDAH / SEDANG / TINGGI) | juta rupiah/bulan | 8,00 | 12,00 | 18,00 |
| Pengalaman (PEMULA / MENENGAH / SENIOR) | tahun | 0,00 | 1,50 | 3,00 |
| Stabilitas kerja (RENDAH / SEDANG / TINGGI) | 0 - 1 | 0,60 | 0,75 | 0,90 |

Pembanding: **Hibrida dengan kueri tegas (tanpa fuzzy)** memakai kueri yang sama, tetapi tiap syarat hanya terpenuhi atau tidak (potongan α = 0,5), seperti kueri basis data biasa, dengan pemecah seri yang sama (leximin pada derajat 0/1, yaitu banyaknya syarat yang terpenuhi); **Hibrida dengan KBF pembobotan (rancangan sebelumnya)** adalah jumlah berbobot komponen. Uji McNemar pada Hit@1 terhadap hibrida bawaan.

Persona umum (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 81,6% (79,5%–83,5%) | 98,1% | 99,4% | 0,896 (0,884–0,908) | acuan | acuan |
| Hibrida dengan kueri tegas (tanpa fuzzy) | 76,6% (74,3%–78,7%) | 95,8% | 99,1% | 0,863 (0,849–0,877) | < 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 71,0% (68,6%–73,3%) | 96,6% | 99,7% | 0,832 (0,817–0,846) | < 0,001 | < 0,001 |

Persona pemula (2–4 keahlian) (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 69,4% (66,9%–71,7%) | 93,3% | 96,9% | 0,815 (0,800–0,830) | acuan | acuan |
| Hibrida dengan kueri tegas (tanpa fuzzy) | 66,5% (64,0%–68,9%) | 91,0% | 94,9% | 0,789 (0,773–0,805) | 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 42,4% (39,9%–45,0%) | 82,8% | 94,1% | 0,638 (0,622–0,656) | < 0,001 | < 0,001 |

Persona mahasiswa (0 tahun) (920 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 82,0% (79,3%–84,3%) | 98,7% | 99,7% | 0,898 (0,884–0,913) | acuan | acuan |
| Hibrida dengan kueri tegas (tanpa fuzzy) | 69,5% (66,4%–72,3%) | 95,1% | 98,7% | 0,817 (0,798–0,835) | < 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 75,3% (72,4%–78,0%) | 98,5% | 99,7% | 0,863 (0,847–0,878) | < 0,001 | < 0,001 |

Persona bertanggungan (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 79,1% (76,9%–81,1%) | 98,6% | 99,9% | 0,881 (0,869–0,893) | acuan | acuan |
| Hibrida dengan kueri tegas (tanpa fuzzy) | 73,7% (71,3%–76,0%) | 96,3% | 99,1% | 0,845 (0,831–0,859) | < 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 69,6% (67,1%–71,9%) | 96,4% | 99,5% | 0,827 (0,812–0,841) | < 0,001 | < 0,001 |

Persona umum, rancangan lama (ekspektasi gaji = gaji minimum profesi asal persis) (1400 persona):

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 81,6% (79,5%–83,5%) | 98,3% | 99,6% | 0,895 (0,883–0,907) | acuan | acuan |
| Hibrida dengan kueri tegas (tanpa fuzzy) | 77,5% (75,2%–79,6%) | 96,6% | 99,4% | 0,869 (0,855–0,882) | < 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 72,9% (70,5%–75,2%) | 96,9% | 99,8% | 0,845 (0,831–0,858) | < 0,001 | < 0,001 |

**KBF saja (α = 1,0): fuzzy Tahani dibandingkan langsung dengan pembobotan**, tanpa sisi skill. Uji berpasangan pada persona yang sama; p < 0,05 berarti selisihnya bermakna.

| Kelompok persona | n | Hit@1 fuzzy | Hit@1 pembobotan | p McNemar | MRR fuzzy | MRR pembobotan | p Wilcoxon |
|---|---:|---:|---:|---:|---:|---:|---:|
| umum | 1400 | 66,1% | 65,0% | 0,476 | 0,797 | 0,789 | 0,154 |
| pemula (2–4 keahlian) | 1400 | 64,6% | 63,8% | 0,609 | 0,787 | 0,782 | 0,343 |
| mahasiswa (0 tahun) | 920 | 64,6% | 63,7% | 0,621 | 0,788 | 0,790 | 0,869 |
| bertanggungan | 1400 | 67,3% | 63,1% | 0,004 | 0,803 | 0,781 | 0,003 |
| umum, rancangan lama (ekspektasi gaji = gaji minimum profesi asal persis) | 1400 | 61,5% | 75,0% | < 0,001 | 0,768 | 0,847 | < 0,001 |

Profesi yang serinya diputus: fire strength sama diurutkan dengan leximin (derajat terkecil kedua, ketiga, dan seterusnya; Dubois, Fargier & Prade, 1996). Baris rancangan lama menunjukkan dari mana keunggulan pembobotan sebelumnya berasal: ekspektasi gaji persona disalin dari gaji minimum profesi asalnya, dan pembobotan mencocokkan angka itu dengan angka di basis data. Beberapa profesi punya profil minat O*NET dan bidang yang identik (misalnya Backend dan Fullstack Developer), sehingga sisi KBF memang tidak bisa membedakannya; itu tugas sisi skill.

Kepekaan batas himpunan kecocokan minat (a / b / c), persona umum, hibrida bawaan. Batas dipilih pada persona penyetelan (kelompok umum di atas), lalu diperiksa pada persona dari seed lain yang tidak dipakai untuk memilih:

| a / b / c | Hit@1 penyetelan | MRR penyetelan | Hit@1 seed lain | MRR seed lain |
|---|---:|---:|---:|---:|
| 0,4 / 0,6 / 0,8 | 79,6% | 0,883 | 80,6% | 0,890 |
| 0,5 / 0,7 / 0,9 | 80,7% | 0,889 | 81,4% | 0,895 |
| 0,6 / 0,8 / 1,0 | 81,6% | 0,896 | 83,1% | 0,905 |

Batas yang dipakai aplikasi 0,6 / 0,8 / 1,0. Urutan ketiga pilihan pada seed lain menunjukkan apakah pilihan itu bertahan di luar data penyetelan.

### A.11 Contoh perhitungan fuzzy Tahani

Responden contoh yang sama dengan contoh perhitungan di naskah: kode Holland ICA, pengalaman 0,5 tahun, ekspektasi gaji 7 juta, tidak menanggung keluarga, 10 keahlian.

**Langkah 1 — jawaban diterjemahkan menjadi predikat.** Contoh penerjemahan untuk beberapa jawaban:

| Jawaban | Predikat kueri |
|---|---|
| Ekspektasi gaji 7 juta | tidak ikut kueri (semua profesi memenuhi) |
| Ekspektasi gaji 13 juta | Gaji NOT RENDAH |
| Ekspektasi gaji 20 juta | Gaji TINGGI |
| Pengalaman 0 tahun | Pengalaman PEMULA |
| Pengalaman 2 tahun | Pengalaman NOT SENIOR |
| Pengalaman 5 tahun | tidak ikut kueri (semua profesi memenuhi) |
| Menanggung keluarga | Stabilitas kerja NOT RENDAH |

Kueri responden contoh: **Kecocokan minat (RIASEC) TINGGI AND Minat bidang kerja TINGGI AND Pengalaman PEMULA**. Ekspektasi gaji 7 juta termasuk RENDAH, sehingga syarat gaji tidak ikut kueri; stabilitas hanya ditanyakan bagi yang menanggung keluarga.

**Langkah 2 — derajat keanggotaan.** Untuk Data Analyst:

- Kecocokan minat (RIASEC) TINGGI: μ = (0,846 − 0,8) / (1 − 0,8) = 0,228
- Minat bidang kerja TINGGI: 0,942 ≥ 0,75, jadi μ = 1
- Pengalaman PEMULA: 0 ≤ 0, jadi μ = 1

**Langkah 3 — fire strength (AND = minimum).** min(0,228; 1,000; 1,000) = **0,228**. Predikat penentunya kecocokan minat (RIASEC).

Derajat tiap predikat untuk lima profesi teratas, ditambah satu profesi yang minatnya tinggi tetapi tertahan syarat lain. Dua kolom terakhir adalah skor KBF profesi yang sama bila dihitung dengan kueri tegas (predikat < 0,5 dianggap tidak terpenuhi) dan dengan pembobotan lama:

| Profesi | Minat (korelasi → μ) | Bidang (nilai → μ) | Syarat pengalaman (tahun → μ) | Fire strength | Penentu | KBF tegas | KBF bobot |
|---|---:|---:|---:|---:|---|---:|---:|
| Data Analyst | 0,846 → 0,228 | 0,942 → 1,000 | 0 → 1,000 | **0,228** | kecocokan minat (RIASEC) | 0,000 | 0,897 |
| Data Scientist | 0,985 → 0,925 | 0,853 → 1,000 | 1 → 0,333 | **0,333** | pengalaman | 0,000 | 0,910 |
| Business Intelligence Developer | 0,846 → 0,228 | 0,929 → 1,000 | 1 → 0,333 | **0,228** | kecocokan minat (RIASEC) | 0,000 | 0,888 |
| IT Business Analyst | 0,950 → 0,750 | 0,735 → 0,941 | 1 → 0,333 | **0,333** | pengalaman | 0,000 | 0,857 |
| Database Administrator | 0,857 → 0,284 | 0,625 → 0,500 | 1 → 0,333 | **0,284** | kecocokan minat (RIASEC) | 0,000 | 0,774 |
| Machine Learning Engineer | 0,985 → 0,925 | 0,694 → 0,778 | 2 → 0,000 | **0,000** | pengalaman | 0,000 | 0,788 |

**Langkah 4 — digabung dengan sisi skill.** Skor akhir = 0,5 × KBF + 0,5 × Skor skill (Skor skill = CBF dan kNN lowongan). Untuk Data Analyst: 0,5 × 0,228 + 0,5 × 0,794 = **0,511**.

| Profesi | KBF fuzzy | Skor skill | Skor akhir fuzzy (peringkat) | Skor akhir tegas (peringkat) | Skor akhir bobot (peringkat) |
|---|---:|---:|---:|---:|---:|
| Data Analyst | 0,228 | 0,794 | 0,511 (1) | 0,397 (1) | 0,846 (1) |
| Data Scientist | 0,333 | 0,374 | 0,354 (2) | 0,187 (3) | 0,642 (3) |
| Business Intelligence Developer | 0,228 | 0,405 | 0,317 (3) | 0,203 (2) | 0,646 (2) |
| IT Business Analyst | 0,333 | 0,134 | 0,234 (4) | 0,067 (5) | 0,495 (4) |
| Database Administrator | 0,284 | 0,114 | 0,199 (5) | 0,057 (6) | 0,444 (8) |
| Machine Learning Engineer | 0,000 | 0,106 | 0,053 (9) | 0,053 (9) | 0,447 (7) |

Lima teratas responden contoh menurut ketiga metode KBF (sisi skill sama):

| # | Fuzzy Tahani | Kueri tegas | Pembobotan lama |
|---:|---|---|---|
| 1 | Data Analyst | Data Analyst | Data Analyst |
| 2 | Data Scientist | Business Intelligence Developer | Business Intelligence Developer |
| 3 | Business Intelligence Developer | Data Scientist | Data Scientist |
| 4 | IT Business Analyst | Digital Marketing Analyst | IT Business Analyst |
| 5 | Database Administrator | IT Business Analyst | NLP Engineer |

### A.12 Validasi label skor

Label di antarmuka membaca skor akhir sebagai derajat keanggotaan profesi pada himpunan fuzzy COCOK, dengan linguistic hedge Zadeh dan titik silang 0,5: **Sangat Cocok** bila COCOK² ≥ 0,5 (skor ≥ 0,71), **Cocok** bila COCOK ≥ 0,5, **Cukup Cocok** bila √COCOK ≥ 0,5 (skor ≥ 0,25), selebihnya **Kurang Cocok**. Diuji pada lima kartu teratas 5120 persona (empat kelompok A.10, 25600 kartu). *Tepat* = profesi kartu adalah profesi asal persona; *sebidang* = bidang utamanya sama. Karena tiap persona hanya punya satu profesi asal, porsi *tepat* adalah batas bawah relevansi.

Ambang sebelumnya (0,75 / 0,60 / 0,45):

| Label | Porsi kartu | Peringkat 1 berlabel ini | Tepat | Sebidang |
|---|---:|---:|---:|---:|
| Sangat Cocok | 4,4% | 21,9% | 92,9% | 99,7% |
| Cocok | 8,7% | 34,3% | 68,4% | 98,8% |
| Cukup Cocok | 15,7% | 28,0% | 37,2% | 92,5% |
| Kurang Cocok | 71,2% | 15,9% | 5,5% | 33,4% |

Ambang hedge Zadeh (0,71 / 0,50 / 0,25), dipakai aplikasi:

| Label | Porsi kartu | Peringkat 1 berlabel ini | Tepat | Sebidang |
|---|---:|---:|---:|---:|
| Sangat Cocok | 7,2% | 34,5% | 89,3% | 99,7% |
| Cocok | 14,9% | 41,2% | 51,0% | 95,8% |
| Cukup Cocok | 36,0% | 24,3% | 14,8% | 65,2% |
| Kurang Cocok | 42,0% | 0,0% | 1,2% | 15,4% |

Pemeriksaan silang: ambang yang diturunkan langsung dari data dengan kalibrasi isotonik (tanpa teori hedge), selang kepercayaan 95% dari bootstrap per persona. Arti peluang mengikuti skala IPCC AR6 (2023).

| Label | Arti | Ambang dari data (95% CI) | Ambang hedge |
|---|---|---:|---:|
| Sangat Cocok | peluang profesinya tepat ≥ 66% | 0,68 (0,64–0,69) | 0,71 |
| Cocok | peluang profesinya tepat ≥ 33% | 0,50 (0,48–0,51) | 0,50 |
| Cukup Cocok | peluang bidangnya tepat ≥ 66% | 0,34 (0,33–0,35) | 0,25 |

Keandalan per rentang skor:

| Skor | n kartu | Tepat | Sebidang |
|---|---:|---:|---:|
| 0,0–0,1 | 5207 | 0,4% | 5,2% |
| 0,1–0,2 | 3921 | 1,5% | 20,9% |
| 0,2–0,3 | 3935 | 3,0% | 32,7% |
| 0,3–0,4 | 3533 | 13,2% | 66,6% |
| 0,4–0,5 | 3355 | 24,6% | 87,4% |
| 0,5–0,6 | 2283 | 43,8% | 94,1% |
| 0,6–0,7 | 1445 | 60,5% | 98,4% |
| 0,7–0,8 | 1419 | 85,9% | 99,5% |
| 0,8–0,9 | 500 | 97,0% | 100,0% |
| 0,9–1,0 | 2 | 100,0% | 100,0% |

### A.13 Persona semi-nyata: keahlian dari lowongan nyata

Persona pada A.1–A.12 mengambil keahlian dari daftar skill profesi di basis pengetahuan, sehingga sisi skill hampir pasti benar (CBF saja di atas 90%). Di sini keahlian tiap persona diambil dari **satu lowongan nyata** berlabel profesi (Djinni dan LinkedIn 2023; 700 persona, 35 profesi, median 6 keahlian), sedangkan minat, minat bidang, pengalaman, dan gaji tetap dibangkitkan seperti persona biasa. kNN lowongan memakai indeks dari lipatan lain (validasi silang 5-lipat), jadi lowongan uji tidak menjadi tetangganya sendiri. Uji berpasangan terhadap hibrida bawaan.

| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p Wilcoxon RR |
|---|---:|---:|---:|---:|---:|---:|
| Hibrida bawaan (KBF fuzzy Tahani, α = 0,5) | 79,4% (76,3%–82,3%) | 97,1% | 98,4% | 0,880 (0,861–0,897) | acuan | acuan |
| Hibrida dengan kueri tegas (tanpa fuzzy) | 73,0% (69,6%–76,2%) | 94,0% | 98,3% | 0,840 (0,819–0,861) | < 0,001 | < 0,001 |
| Hibrida dengan KBF pembobotan (rancangan sebelumnya) | 63,7% (60,1%–67,2%) | 90,1% | 97,6% | 0,778 (0,755–0,800) | < 0,001 | < 0,001 |
| KBF saja (fuzzy Tahani, α = 1,0) | 67,7% (64,2%–71,1%) | 93,6% | 98,0% | 0,806 (0,784–0,827) | < 0,001 | < 0,001 |
| KBF saja (pembobotan, α = 1,0) | 63,9% (60,2%–67,3%) | 94,3% | 99,1% | 0,781 (0,759–0,803) | < 0,001 | < 0,001 |
| Sisi skill saja: CBF + kNN lowongan (α = 0,0) | 55,4% (51,7%–59,1%) | 78,6% | 87,7% | 0,693 (0,666–0,719) | < 0,001 | < 0,001 |
| CBF saja (α = 0,0, tanpa kNN lowongan) | 43,7% (40,1%–47,4%) | 71,3% | 82,7% | 0,603 (0,577–0,631) | < 0,001 | < 0,001 |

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
| Cocok | 60,0% | 5 |
| Cukup Cocok | – | 0 |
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


### C.4 Validasi relasi keahlian dengan lowongan publik

82.204 lowongan publik berlabel profesi (35 profesi; Djinni dan LinkedIn 2023), diolah setelah basis pengetahuan disusun. Relasi didukung data bila skill itu secara bermakna lebih sering disebut lowongan profesi tersebut daripada lowongan profesi lain (uji z dua proporsi satu sisi, koreksi Benjamini–Hochberg, q < 0,05). Relasi yang skill-nya tidak pernah terdeteksi di lowongan mana pun (misalnya sebagian keahlian nonteknis) tidak dapat dinilai.

| Asal relasi | Relasi | Dapat dinilai | Didukung data (95% CI) | Median porsi lowongan yang menyebut |
|---|---:|---:|---:|---:|
| Dari data lowongan Indonesia | 251 | 244 | 74,2% (68,3%–79,3%) | 24,0% |
| Hasil kurasi penulis | 591 | 391 | 70,3% (65,6%–74,6%) | 6,1% |
| Hasil kurasi, keahlian wajib | 39 | 34 | 85,3% (69,9%–93,6%) | 33,6% |
| Semua relasi | 842 | 635 | 71,8% (68,2%–75,2%) | 11,5% |

Relasi hasil kurasi yang dapat dinilai tetapi tidak didukung data: 116. Daftar lengkapnya ada di hasil-evaluasi.json dan menjadi prioritas penilaian pakar. Contoh dengan dukungan terendah: Mobile Developer (Android) – AI Coding Assistants (GitHub Copilot / Cursor / Claude Code); Mobile Developer (iOS) – AI Coding Assistants (GitHub Copilot / Cursor / Claude Code); Mobile Developer (Flutter/React Native) – Kotlin Multiplatform; Data Analyst – Statistics & Probability; Data Analyst – Time Series Forecasting; Business Intelligence Developer – Data Quality & Governance; Data Engineer – Data Quality & Governance; Data Scientist – Exploratory Data Analysis (EDA).

Calon relasi baru (skill disebut ≥ 20% lowongan sebuah profesi dan ≥ 2 kali lebih sering daripada di profesi lain, tetapi belum tercatat): 15. Contoh: Mobile Developer (Flutter/React Native) – React.js (68,3%); Scrum Master / Agile Coach – Project Management (32,1%); QA Engineer / Software Tester – Jira / Confluence (31,0%); DevOps Engineer – GitHub / GitLab (30,6%); Fullstack Developer – Angular (28,6%); Site Reliability Engineer – Microsoft Azure (26,8%); Machine Learning Engineer – Natural Language Processing (26,7%); Business Intelligence Developer – Microsoft Azure (23,6%). Calon ini tidak ditambahkan otomatis, karena lowongan yang sama dipakai menguji kNN.

### C.5 Pemeriksaan indeks stabilitas dengan data lowongan

Indeks stabilitas di basis pengetahuan adalah proksi dari pola kerja. Pembandingnya porsi lowongan berstatus tetap/penuh waktu per profesi (judul dipetakan ke profesi). Korelasi Spearman, p dari uji permutasi 5.000 kali.

| Pembanding | Profesi | Lowongan | ρ dengan indeks stabilitas | p |
|---|---:|---:|---:|---:|
| Porsi lowongan tetap, Jobstreet Malaysia 2025 (profesi dengan ≥ 10 lowongan) | 14 | 621 | -0,43 | 0,117 |
| Porsi lowongan tetap, LinkedIn 2023 (profesi dengan ≥ 20 lowongan) | 27 | 3.994 | -0,08 | 0,676 |
| Antarsumber: Jobstreet Malaysia dengan LinkedIn | 14 | – | -0,08 | 0,768 |

Indeks stabilitas tidak sejalan dengan porsi lowongan tetap di kedua sumber, dan kedua sumber itu pun tidak saling sejalan, sehingga porsi lowongan tetap belum dapat dijadikan pengganti yang andal. Predikat stabilitas dipertahankan sesuai proposal sampai dinilai pakar.


### B.6 Komponen kNN pada responden profesional

Baru 0 profesional yang merasa cocok dengan profesinya; uji leave-one-out dijalankan setelah ada minimal 10.

