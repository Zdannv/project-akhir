# Keputusan Desain

Catatan ini memetakan buku proposal ke implementasi, dan mencatat setiap hal
yang berbeda atau yang masih berupa asumsi. Tujuannya supaya tidak ada angka di
sistem yang tidak bisa dijelaskan asal-usulnya saat sidang.

## 1. Peta proposal → implementasi

| Di proposal | Di kode | Catatan |
|---|---|---|
| Profiling: RIASEC | `kuesioner.py`, 18 butir, 3 per tipe | butir susunan sendiri, lihat §3 |
| Profiling: Big Five | **dihapus** (Oktober 2026) | lihat §2, "Kepribadian dihapus" |
| Profiling: skill, preferensi, kendala sosial-keluarga | langkah 1 dan 3 kuesioner | |
| Profiling: klaster GMM (K = 8) | **tidak dibuat** | lihat §2 |
| Hard filter pendidikan dan relokasi | `kbf.alasan_tersaring` | pendidikan tetap penyaring; relokasi kini hanya catatan (§2) |
| Kongruensi Iachan | `kbf.kongruensi_iachan` | indeks M, maksimum 28; kini pembanding, bawaannya korelasi (§2) |
| Bobot KBF 50/20/15/15 dan 60/25/15/0 | `kbf.SKEMA_BOBOT["proposal"]` | kini pembanding; bawaannya skema enam komponen (§2) |
| CBF cosine similarity skill | `cbf.skor_cbf` | bawaannya kini gabungan cosine × cakupan (§2); cosine murni jadi pembanding |
| `α·KBF + (1−α)·CBF`, α = 0,6 | `hibrida.py` | bawaan kini α = 0,5 (§2); konfigurasi proposal tersedia sebagai `KONFIG_PROPOSAL` |
| Dasbor Top-N + detail 3 tab | layar Explore dan Detail Profesi | Analisa · Skill & Kompetensi · Insight |
| Analisis kesenjangan skill | `cbf.kesenjangan_skill`, `roadmap.py` | ditambah roadmap bertahap dan simulasi skor |
| Precision@K, Recall@K, Hit Rate@5, SUS | `scripts/evaluasi.py` | lihat §5 |

## 2. Yang sengaja berbeda dari proposal

**GMM tidak dimasukkan ke mesin.** Di proposal, keluaran klaster tidak dipakai
oleh rumus matching mana pun; ia hanya label. Melatihnya juga butuh data
pengguna yang belum ada, dan judul yang sudah direvisi tidak lagi menyebutnya.
Kalau penguji memintanya, tempat yang wajar adalah sebagai label profil di
layar Profil, dilatih dari `profil.riasec` dan minat bidang responden yang
terkumpul — tanpa mengubah `hibrida.py`.

**Kongruensi minat: korelasi, bukan Iachan; dan α = 0,5, bukan 0,6.** Ini
penyimpangan terbesar dari proposal, diputuskan pada 13 Oktober 2026 setelah
uji coba dan simulasi.

- *Masalah Iachan.* Indeks Iachan hanya membandingkan tiga huruf teratas dan
  urutannya. Pengguna dengan minat merata (misalnya S 100%, E 100%, C 92%,
  I 83%) mendapat kode SEC, dan kongruensinya dengan profesi berkode ICR jatuh
  ke 7%, padahal minat Investigative-nya 83%. Selisih tipis di kuesioner
  menentukan segalanya. Selain itu 11 profesi berkode sama (ICR), sehingga
  Iachan tidak bisa membedakannya.
- *Penggantinya.* Korelasi Pearson antara keenam skor minat pengguna dan
  profil O*NET profesi, dipetakan ke 0–1. Memakai seluruh bentuk profil.
- *Bukti simulasi.* Hit@1 hibrida naik dari 89,6% (Iachan, α = 0,6) ke 95,9%
  (korelasi, α = 0,5). Dengan Iachan, hibrida α = 0,6 kalah dari CBF saja
  (91,4%); dengan korelasi, hibrida unggul di seluruh rentang α 0,1–0,9.
- *Kenapa α = 0,5.* Dengan korelasi, α 0,5–0,8 memberi hasil hampir sama di
  simulasi. Simulasi menguntungkan KBF (minat persona dibangkitkan dari profil
  profesi itu sendiri), sedangkan minat manusia lebih berderau; pada simulasi
  dengan derau minat dua kali lipat, puncaknya bergeser ke α = 0,5. Maka
  dipilih ujung bawah rentang itu: bobot seimbang antara profil dan skill.

Konfigurasi proposal tidak dibuang. `KONFIG_PROPOSAL` (Iachan, α = 0,6) selalu
dihitung berdampingan di laporan evaluasi dan dasbor peneliti, sehingga Bab 4
bisa menyajikan keduanya. **Keputusan ini perlu disetujui pembimbing**, karena
mengubah rumus yang tertulis di buku proposal.

**Dua komponen KBF baru: minat bidang TI dan kesiapan pengalaman.** Ditambahkan
pada 13 Oktober 2026 karena dua kelemahan yang terlihat saat uji coba.

- *Minat bidang TI.* RIASEC dirancang untuk membedakan bidang pekerjaan besar.
  Di dalam TI hampir semua profesi berkode mirip, sehingga RIASEC nyaris tidak
  membedakan Backend Developer dari Data Engineer dari UI/UX Designer. Yang
  membedakan mereka adalah bidang kerja yang disukai, jadi itu ditanyakan
  langsung: 16 bidang (web, mobile, data, AI, infrastruktur, keamanan, desain,
  manajemen, ...) dinilai 1–5. Tiap profesi punya bobot bidang
  (`bidang_profesi.csv`): bidang utama mengikuti kolom sektor di data lowongan,
  bidang sekunder ditambahkan penulis untuk profesi lintas bidang. Nilainya
  rata-rata berbobot minat pengguna pada bidang profesi itu.
- *Kesiapan pengalaman.* Tanpa ini, profesi senior (IT Project Manager, minimal
  3 tahun) bisa menjadi peringkat satu bagi mahasiswa. Nilainya 1 kalau
  pengalaman memenuhi syarat minimum profesi (kolom `min_experience_year` di
  data lowongan), turun linear sampai 0 saat kurang tiga tahun. Sengaja bukan
  penyaring mutlak: profesi itu tetap tampil, dengan catatan "tujuan jangka
  menengah".

Bobot KBF pembobotan (sekarang hanya pembanding, metode bawaan fuzzy Tahani):
RIASEC 0,35 · minat bidang 0,35 · kesiapan 0,20 · finansial 0,10. Kepribadian
dan stabilitas kerja sudah dihapus (lihat di bawah).

**Kepribadian dihapus (Oktober 2026).** Atas masukan dosen pembimbing: pada
pemilihan profesi, kemauan dan minat lebih menentukan daripada kepribadian;
orang yang kepribadiannya "tidak cocok" tetap bisa menjalani profesi yang ia
mau. Alasan pendukung: (1) literatur tidak menemukan efek kecocokan
kepribadian–pekerjaan secara umum (Juchem dkk., 2026), dan tiap sifat
kepribadian berhubungan dengan konfigurasi minat (Etzel dkk., 2025), jadi
sebagian informasinya sudah tertangkap lewat pengukuran minat; (2) profil
kepribadian ideal profesi hanya turunan penulis dari O*NET Work Styles, tanpa
sumber data; (3) BFI-10 dua butir per dimensi bermasalah reliabilitasnya;
(4) pada simulasi, membuangnya tidak mengubah ketepatan secara bermakna,
padahal kepribadian persona dibangkitkan dari profil ideal itu sendiri,
sehingga simulasi justru menguntungkan kepribadian. Bobot lamanya (0,10 /
0,15) dibagi ke RIASEC, minat bidang, dan kesiapan. Skema lama tetap ada
sebagai `dengan_kepribadian` untuk pembanding di evaluasi, dan profil
kepribadian ideal tetap ada di basis pengetahuan untuk skema itu dan skema
proposal.
**Bobot-bobot ini pilihan penulis, bukan hasil dari data.** `scripts/kalibrasi.py`
mencari bobot dan α dari data responden profesional dengan validasi
leave-one-out; jalankan setelah data terkumpul dan ganti bobot hanya kalau
hasil leave-one-out mengungguli bobot bawaan.

**Simulasi tidak mendukung dua komponen ini, dan itu harus dicatat.** KBF saja
memang naik dari 55,9% ke 75,7% (Hit@1), tetapi hibrida justru sedikit turun:
95,6% dengan dua komponen itu, 96,4% tanpanya. Pada persona sintetis, sisi
skill sudah hampir sempurna, sehingga komponen tambahan lebih banyak menambah
derau daripada informasi. Dua komponen ini dipertahankan karena alasan yang
tidak bisa diuji simulasi: pengguna sungguhan sering punya skill sedikit atau
terlalu banyak, dan rekomendasi profesi senior untuk mahasiswa tidak berguna
walaupun "cocok". Kalau data responden profesional juga tidak mendukungnya
(`scripts/kalibrasi.py` akan memberi bobot mendekati nol), keduanya sebaiknya
dibuang.

**Skor skill: gabungan cosine dan cakupan, bukan cosine saja.** Cosine mengukur
arah, bukan kelengkapan. Akibatnya orang dengan tiga skill yang semuanya
penting bagi sebuah profesi mendapat cosine 61% padahal baru menguasai 16%
kebutuhan profesi itu; dua angka itu tampil berdampingan dan saling
bertentangan. Skor CBF bawaan sekarang akar(cosine × cakupan): tinggi hanya
kalau skill-nya searah dan cukup lengkap. Pada simulasi dengan empat jenis
persona (pemula 3 skill, spesialis, generalis, sangat luas), akurasi peringkat
ukuran gabungan setara dengan cosine murni: selisih Hit@1 paling besar 1,1
poin, dan untuk pemula justru 3,5 poin lebih baik. Jadi yang berubah terutama
makna angkanya, bukan urutannya. Roadmap ikut diuntungkan: mempelajari skill
menaikkan cakupan, sehingga skor proyeksi naik.

**Relokasi bukan lagi penyaring mutlak.** Kolom lokasi di data sumber mencatat
kota dengan lowongan terbanyak, bukan kota tempat profesi itu mustahil ada.
Menyaring Mobile Developer bagi orang di luar lima kota besar menyatakan
sesuatu yang tidak didukung datanya, dan bisa menutup pilihan yang sebenarnya
terbuka. Sekarang profesinya tetap dinilai dan pengguna diberi catatan
("lowongannya paling banyak di ...; di kotamu peluangnya mungkin lebih
sedikit"). Catatan itu tidak mengubah skor. Penyaring pendidikan tetap mutlak.

**Tumpukan teknologi.** FastAPI + Python untuk mesin dan evaluasi (satu bahasa
untuk rumus dan pengujiannya), React + Vite untuk antarmuka, SQLite untuk
penyimpanan. Tanpa Supabase dan tanpa login: responden cukup mengisi nama,
dan demo tetap jalan tanpa internet.

**Istilah "hybrid filtering".** Di literatur, istilah ini paling sering berarti
collaborative + content-based. Sistem ini tidak memakai collaborative
filtering (belum ada data interaksi pengguna), jadi di naskah sebaiknya ditulis
lengkap: *hybrid knowledge-based dan content-based filtering*, dengan teknik
penggabungan *weighted hybrid* (Burke, 2002).

## 3. Asumsi yang perlu dipertanggungjawabkan

**Skill hasil kurasi.** Workbook sumber punya dua lubang, dan keduanya ditambal
lewat `data/sumber/pelengkap_*.csv`:

- sembilan profesi (C023, C028–C035) tidak punya relasi skill sama sekali;
- banyak skill umum tidak ada di daftarnya (machine learning, statistika,
  pengujian, jaringan, riset pengguna, dan lain-lain), sehingga responden tidak
  menemukan skill mereka, dan technical skill tiap profesi terlalu sedikit
  (IT Project Manager 4, Scrum Master 2). Ditambahkan 171 skill beserta
  relasinya ke profesi yang sudah ada, dengan bobot sengaja kecil (3–16)
  supaya tidak mengalahkan data lowongan.

Hasilnya 305 skill dan 898 relasi, **591 relasi di antaranya kurasi (66%)**.
Di dalamnya termasuk platform dan perkakas modern (Supabase, Vercel,
Cloudflare, asisten koding AI, dan sejenisnya) yang tidak muncul di data lowongan.
Technical skill per profesi sekarang 12–47. Karena lebih dari separuh relasi
kini berasal dari kurasi, validasi ini bukan lagi pelengkap: basis pengetahuan
skill harus diperiksa pakar atau dicocokkan dengan data lowongan sebelum
hasilnya dilaporkan sebagai temuan. Setiap
relasi membawa penanda `sumber` (`lowongan` atau `kurasi`), dan layar detail
memberi tahu pengguna kalau daftar skill sebuah profesi memuat kurasi. **Ini
perlu divalidasi** dengan data lowongan atau pakar sebelum naskah final.

**Skill di luar daftar.** Responden bisa mengetik skill yang tidak ada di
pilihan. Skill itu disimpan dan dilaporkan (dasbor peneliti dan bagian B.5
laporan evaluasi) tetapi tidak ikut dihitung, karena belum ada profesi yang bisa
dicocokkan dengannya. Daftar itu adalah bahan perluasan basis pengetahuan dan
bisa dilaporkan sebagai ukuran cakupan kosakata.

**Profil ideal Big Five per profesi.** O*NET tidak mengukur Big Five. Profil
ideal diturunkan dari O*NET Work Styles dengan pemetaan yang ditulis di
`bangun_kb.py`. Extraversion paling lemah dasarnya karena data Work Styles
yang tersedia tidak memuat Leadership. Pemetaan ini butuh rujukan literatur
di naskah.

**Indeks stabilitas kerja.** Sumber data tidak punya kolom status kontrak.
Indeksnya proksi dari pola kerja (onsite 1,00 · hybrid 0,80 · remote 0,55)
dikurangi penalti sektor baru. Angka-angka itu penilaian, bukan pengukuran.
Sejak 1 Desember 2026 indeks ini tidak dipakai dalam skor; lihat "Stabilitas
kerja dihapus" di bawah.

**Padanan profesi → kode SOC O*NET.** Tiap padanan punya tingkat keyakinan
(high/medium/low) dan ditampilkan di layar detail. Beberapa profesi berbagi
satu kode SOC sehingga profil RIASEC dan Big Five-nya identik — itulah
sebabnya KBF saja tidak bisa membedakan, misalnya, Backend dari Mobile
Developer, dan CBF diperlukan.

**Butir kuesioner.** 18 butir RIASEC dan 16 butir minat bidang disusun
sendiri dan belum divalidasi. `evaluasi.py` menghitung Cronbach's α dari
jawaban yang terkumpul sebagai bukti awal reliabilitas.

**Skill berbobot nol.** Di data sumber, sebagian soft skill ditandai wajib
tetapi bobotnya 0. Skill itu tampil di analisis kesenjangan, tetapi tidak
menyumbang ke skor CBF.

**Pita kecocokan** (≥ 71% sangat cocok, ≥ 50% cocok, ≥ 25% cukup cocok, di
bawahnya kurang cocok) hanya cara menyajikan skor di antarmuka; mesin tidak
memakainya. Sejak 30 November 2026 ambangnya diturunkan dari linguistic hedge
Zadeh dan diperiksa dengan data (lihat "Label skor dari hedge Zadeh" di bagian
fuzzy di bawah); sebelumnya 75 / 60 / 45%, ditetapkan penulis. Labelnya sengaja
menggambarkan kecocokan, bukan anjuran: profesi peringkat satu tetap
rekomendasi terbaik walau skornya rendah.

**Skor absolut cenderung rendah.** Skor akhir jarang melewati 60–70% karena
tiga hal yang bekerja bersamaan: (a) Iachan memberi nilai sangat rendah kalau
huruf pertama kode minat tidak sama, dan pengguna yang menjawab "suka" di
hampir semua butir mendapat kode tiga huruf yang ditentukan selisih tipis;
(b) cosine pada seluruh kosakata skill menurunkan nilai orang yang memilih
banyak skill; (c) skill bertingkat Dasar dan Menengah dihitung 1/3 dan 2/3.
Yang bermakna adalah URUTAN profesi, bukan angka persennya. Layar detail
merinci berapa poin yang hilang di tiap komponen supaya pengguna bisa melihat
sebabnya.

## 4. Temuan dari simulasi

Angka lengkap ada di `docs/hasil-evaluasi.md`. Tiga hal yang layak dibahas
dengan pembimbing:

1. **Dengan konfigurasi bawaan, hibrida mengungguli KBF saja dan CBF saja**
   (Hit@1 95,6% vs 75,7% dan 91,0%).
2. **Dengan konfigurasi proposal, hibrida kalah dari CBF saja** (88,9% vs
   91,1%). Iachan baru unggul tipis pada α 0,1–0,5 (puncak 93,9% di α = 0,3):
   banyak profesi TI berkode Holland sama, jadi Iachan kurang membedakan dan
   bobot 0,6 padanya terlalu besar. Inilah alasan konfigurasi bawaan diganti (§2).
3. **Korelasi tahan terhadap pilihan α**: Hit@1 di atas 94% untuk α 0,4–0,9.
4. **Cosine global mengungguli cosine pada ruang skill profesi** (Hit@1 92,9%
   vs 65,9%), juga untuk persona yang skill-nya banyak. Varian ruang profesi
   sempat dicoba karena cosine global "mengencerkan" skor orang yang memilih
   banyak skill, tetapi daya bedanya ternyata jauh lebih buruk, jadi cosine
   global — sesuai proposal — dipertahankan.

**Keterbatasan cosine yang perlu disebut di naskah.** Cosine mengukur kemiripan
arah, bukan banyaknya skill. Akibatnya (a) orang yang memilih sangat banyak
skill mendapat skor CBF lebih rendah di semua profesi, dan (b) menambah skill
berbobot kecil bisa sedikit menurunkan skor. Karena itu kemajuan belajar di
roadmap diukur dengan *cakupan* (porsi bobot skill profesi yang dikuasai), yang
selalu naik, sedangkan skor dan peringkat proyeksi ditampilkan apa adanya.

Simulasi memakai persona yang dibangkitkan dari basis pengetahuan itu sendiri,
jadi angkanya batas atas dan **bukan** bukti akurasi pada manusia. Persona
juga dibangkitkan dari vektor minat profesi, sehingga simulasi cenderung
menguntungkan ukuran korelasi. Konfigurasi bawaan dan konfigurasi proposal
harus dibandingkan lagi pada data responden sungguhan.

## 5. Bahan belajar

Roadmap dan layar detail menampilkan bahan belajar. Tidak satu pun ikut dalam
perhitungan skor; semuanya membantu pengguna menindaklanjuti rekomendasi.

| Bahan | Sumber | Catatan |
|---|---|---|
| Sumber belajar per skill | `sumber_belajar.csv`, 216 tautan untuk 182 skill | dokumentasi resmi dan kursus gratis; tiap tautan diperiksa bisa dibuka pada 13 Oktober 2026 |
| Video tutorial per skill | `video_tutorial.csv`, 515 video untuk 271 dari 287 technical skill | dibuat `scripts/ambil_video.py` dari hasil pencarian YouTube, lihat di bawah |
| Tautan cari video dan kursus | dirakit dari nama skill | pencarian YouTube dan Coursera; tersedia untuk semua skill, isinya tidak dikurasi |
| Peta belajar per profesi | `panduan_karier.csv`, 28 profesi | roadmap.sh |
| Ide proyek portofolio | `proyek_portofolio.csv`, 2 per profesi | disusun penulis |
| Tautan lowongan | dirakit dari nama profesi | LinkedIn, Jobstreet, Glints |

**Cara video dipilih.** Tautan video tidak ditulis tangan. Untuk tiap skill,
`ambil_video.py` membuka pencarian YouTube ("tutorial <skill> bahasa
indonesia"), mengambil dua hasil teratas yang durasinya minimal 8 menit dan
judulnya memuat nama skill, lalu memastikan videonya masih ada lewat oEmbed.
Seluruh 563 judul hasilnya dibaca satu per satu; 48 yang meleset dibuang dan
dicatat beserta alasannya di `video_ditolak.csv` (misalnya "dbt" yang ternyata
terapi psikologi, "Helm" yang ternyata helm motor, "risk management" yang
ternyata trading). Video di daftar itu tidak akan terpilih lagi.

Yang dijamin: videonya ada, publik, cukup panjang, dan judulnya relevan. Yang
TIDAK dijamin: mutu isinya, karena tidak ada yang menontonnya. Kanal dan durasi
ditampilkan supaya pengguna bisa menilai sendiri. Sebagian besar berbahasa
Indonesia; untuk skill yang tidak punya tutorial Indonesia, dipakai video
berbahasa Inggris.

Tautan luar bisa berubah. Sebelum demo atau pengujian, jalankan
`scripts/cek_tautan.py` (video diperiksa lewat oEmbed, karena halaman video
yang sudah dihapus tetap menjawab 200) dan perbaiki yang mati.

## 6. Rencana pengujian

| Pengujian | Cara | Target proposal |
|---|---|---|
| Fungsional | `pytest` (40 uji) | semua lulus |
| Validitas isi kuesioner | 3+ ahli menilai kesesuaian dan kejelasan tiap butir; Aiken's V dengan p-value eksak (`scripts/validitas_isi.py`) | butir p ≥ 0,05 diperbaiki sebelum pengambilan data |
| Validasi basis pengetahuan | 2–3 pakar menilai 210 sampel relasi profesi–skill tanpa tahu asalnya; Cohen's/Fleiss' κ dan proporsi relevan kurasi vs lowongan (`scripts/validasi_pakar.py`) | — |
| Kalibrasi bobot | `scripts/kalibrasi.py` pada data profesional, leave-one-out | — |
| Akurasi, uji pakar | profesional TI mengisi sebagai "Profesional TI" beserta profesinya; Hit Rate@K dan MRR dengan 95% CI bootstrap, dibandingkan dengan baseline lewat McNemar dan Wilcoxon | Hit Rate@5 ≥ 60% |
| Relevansi profil RIASEC | profil O*NET vs profil yang dikalibrasi responden lokal, leave-one-out (`scripts/kalibrasi_riasec.py`, `docs/relevansi-riasec.md`) | — |
| Relevansi | responden menilai tiap rekomendasi relevan/tidak di layar detail; Precision@K | — |
| Usability | 10 butir SUS di menu Penilaian | skor ≥ 68 |
| Penjelasan rekomendasi | 4 butir Likert di menu Penilaian: paham, membantu menilai, percaya, tahu apa yang dipelajari | — |
| Reliabilitas instrumen | Cronbach's α per skala | — |

Jumlah responden profesional sebaiknya ≥ 30 supaya selang kepercayaan Hit
Rate@5 tidak terlalu lebar dan uji berpasangan punya daya; dengan kurang dari
10 orang, laporan menandai p-value sebagai indikatif.

Isian yang diperbarui lewat "Ubah jawaban" disimpan sebagai isian baru yang
menunjuk isian lamanya; evaluasi hanya menghitung isian terakhir tiap orang.
Centang di roadmap disimpan terpisah dan tidak pernah mengubah rekomendasi yang
tersimpan, supaya data pengujian tetap mencerminkan jawaban asli.

Recall@K dengan satu jawaban benar per orang sama dengan Hit Rate@K, jadi
tidak dilaporkan terpisah. Jawaban mentah kuesioner disimpan, sehingga
perbandingan konfigurasi (α, Iachan vs korelasi) bisa diulang pada data
responden yang sama tanpa meminta mereka mengisi ulang.

### Alur pengumpulan penilaian

Penilaian relevan/tidak untuk kelima rekomendasi dikumpulkan di satu layar
(`/explore/:id/nilai`), lalu langsung disambung ke SUS dan evaluasi
penjelasan (`/penilaian`). Sebelumnya penilaian hanya ada di layar detail tiap
profesi, sehingga responden harus membuka kelimanya satu per satu dan
kebanyakan hanya menilai satu atau dua. Hit Rate@K dan Precision@K butuh
kelimanya. Penilaian dari layar detail tetap tersedia dan disimpan ke tempat
yang sama.

Setelah selesai, responden mendapat kode hasil (10 karakter awal id, ±10^12
kemungkinan) untuk membuka hasilnya dari perangkat lain. Tanpa kode, hasil
hanya diingat localStorage, dan responden yang berganti perangkat cenderung
mengisi ulang sehingga datanya ganda.

Responden bisa menghapus seluruh jawabannya dari halaman Profil. Penghapusan
mencakup seluruh rantai isian (induk dan penerus) beserta penilaian, SUS, dan
centang roadmap, sesuai janji di teks persetujuan.

### Urutan dan estimasi roadmap

Basis pengetahuan tidak mencatat prasyarat antarskill. Di dalam tiap tahap,
skill diurutkan menurut lapis kategori (dasar → bidang inti → framework dan
alat → soft skill), lalu bobot. Estimasi jam per kategori adalah perkiraan
kasar belajar mandiri sampai tingkat menengah dan ditampilkan sebagai
perkiraan, bukan hasil pengukuran.

### Komponen ketiga: kNN (collaborative filtering berbasis tetangga)

Masukan pembimbing: KBF dan CBF menilai profesi hanya dari pengetahuan yang
disusun penulis, sehingga sistem tidak belajar dari data. Komponen ketiga
(`backend/app/knn.py`) menilai dari orang berlabel: profesional yang mengisi
profesi aktualnya dan merasa cocok dengannya (kecocokan ≥ 4). Kemiripan =
cosine vektor skill × IDF, dirata-rata dengan kemiripan minat (RIASEC dan
bidang) bila tersedia; profesi tetangga di-vote berbobot kemiripan.

    Skor_Final = (1 − w) · (α · KBF + (1 − α) · CBF) + w · kNN
    w = γ · n / (n + κ),  γ = 0,3,  κ = 30,  k = 10

Bobot menyusut menurut banyak kasus (n), jadi tanpa responden profesional
hasilnya sama persis dengan hybrid dua komponen (cold start collaborative
filtering) dan pengaruh kNN tumbuh seiring data terkumpul.

**Kenapa lowongan LinkedIn Indonesia tidak dipakai sebagai tetangga.** 863 lowongan
LinkedIn hanya mencakup 8 profesi data/AI, dan ringkasan Jobstreet terlalu
pendek untuk diekstrak skill-nya (median 0 skill). Tetangga dari lowongan itu akan
membuat rekomendasi condong ke 8 profesi itu bagi semua pengguna. (Diselesaikan
dengan dataset lowongan publik 35 profesi; lihat bagian berikut.) Lowongan
dipakai untuk MEMBUKTIKAN metodenya: validasi silang 5-lipat (hasil-evaluasi.md
bagian C.2) dengan w dan k dipelajari dari data latih tiap lipatan. Pembanding
yang adil adalah CBF yang dibatasi ke 8 profesi yang sama, karena kNN otomatis
hanya memilih di antara profesi yang ada di data.

**Kenapa γ = 0,3, bukan rata-rata w hasil belajar (0,46).** Bobot hasil belajar
berbeda-beda antarlipatan (0,2–0,7) dan dipelajari dari tetangga berbasis skill
saja di 8 profesi. Di aplikasi tetangganya profesional dengan profil lengkap di
35 profesi, yang sebarannya belum diketahui. Batas 0,3 dipilih konservatif dan
dikalibrasi ulang dengan `uji_knn_responden` setelah ada ≥ 10 profesional.

Profesional yang mengubah jawabannya tidak dijadikan tetangga bagi dirinya
sendiri (seluruh rantai isiannya dikecualikan), karena itu membocorkan jawaban
benarnya.

### kNN lowongan di sisi skill (35 profesi)

Masalah yang tersisa dari komponen kNN di atas: tanpa responden profesional
bobotnya 0, jadi di aplikasi sistem tetap hanya mencocokkan isian dengan basis
pengetahuan. Solusinya data, bukan metode baru: 87.700-an lowongan IT berlabel
dari tiga dataset publik di Hugging Face (Djinni 2020–2023 dan LinkedIn 2023,
lisensi MIT; Jobstreet Malaysia 2025), diolah oleh
`backend/scripts/olah_lowongan_publik.py`. Judul lowongan dipetakan ke 35 profesi
(`app.lowongan.profesi_dari_judul_lengkap`), skill diekstrak dengan pola nama dan
alias skill basis pengetahuan, lowongan dengan < 3 skill dan duplikat dibuang.

    Skor_Skill  = (1 − β) · CBF + β · kNN_lowongan,  β = 0,5,  k = 20
    Skor_Hybrid = α · KBF + (1 − α) · Skor_Skill
    Skor_Final  = (1 − w) · Skor_Hybrid + w · kNN_responden   (tetap seperti di atas)

**Kenapa di sisi skill, bukan sebagai komponen sejajar KBF.** Lowongan hanya
memuat skill, tidak memuat minat. Menaruhnya di dalam bagian skill membuat
porsi minat dan kondisi pengguna (α) tidak berubah, dan yang dipelajari dari data
hanya pembagian antara "cocok dengan daftar kebutuhan skill" (CBF, pengetahuan
penulis) dan "mirip lowongan nyata" (kNN, data pasar kerja).

**Kenapa paling banyak 200 lowongan per profesi.** Data mentahnya timpang
(Backend 21.000, AI Engineer 49). Tanpa batas, tetangga terdekat hampir selalu
lowongan Backend, Frontend, atau QA, dan suara kNN condong ke profesi itu bagi
semua orang. 200 per profesi memberi 6.500-an kasus, cukup untuk 35 profesi dan
cukup kecil untuk dimuat fungsi Vercel. Pencarian tetangga memakai indeks
terbalik (`IndeksKasus`), sehingga satu permintaan hanya menghitung kasus yang
berbagi skill dengan pengguna.

**Kenapa β = 0,5 dan k = 20.** Dipelajari, bukan ditentukan: validasi silang
5-lipat (hasil-evaluasi.md bagian C.3) memilih β dan k dari data latih tiap
lipatan; k = 20 paling sering terpilih dan β berkisar 0,3–0,9 (rata-rata sekitar
0,56). Nilai 0,5 dipakai supaya CBF dan kNN setara, dan diuji ulang apa adanya di
dua data luar: Jobstreet Malaysia 2025 dan LinkedIn Indonesia 2026, yang tidak
pernah menjadi kasus kNN.

**Keterbatasan yang dilaporkan.** Sebagian besar kasus berasal dari Djinni
(pasar kerja IT Eropa Timur), bukan Indonesia; uji Jobstreet Malaysia dan
LinkedIn Indonesia dipakai untuk melihat apakah polanya tetap berlaku di Asia
Tenggara. Label profesi berasal dari judul lowongan, jadi kesalahan pemetaan judul
ikut menjadi kesalahan label.

**Simulasi turun, data nyata naik, dan yang dipegang data nyata.** Di simulasi
(bagian A.1, saat KBF masih pembobotan) Hit@1 hibrida turun dari 95,2% (tanpa kNN lowongan) menjadi 72,3%.
Persona simulasi dibangkitkan dari daftar skill basis pengetahuan itu sendiri,
jadi CBF hampir pasti benar di sana (CBF saja 91,0%) dan apa pun yang menariknya
menjauh dari daftar itu terlihat sebagai kesalahan. Pada lowongan nyata
justru sebaliknya: CBF saja hanya 42,7% (validasi silang), 31,7% (Jobstreet
Malaysia), dan 34,1% (LinkedIn Indonesia), dan kNN lowongan menaikkan ketiganya
11–13 poin (p < 0,001). Simulasi mengukur konsistensi mesin dengan basis
pengetahuannya; ketepatan pada orang dan lowongan sungguhan diukur bagian C dan B.

Konfigurasi proposal (`KONFIG_PROPOSAL`) memakai β = 0, dan "Hibrida tanpa kNN
lowongan" dilaporkan di ablasi sebagai rancangan sebelumnya.

### KBF dengan fuzzy query Tahani (November 2026)

Atas saran dosen pembimbing, KBF tidak lagi menjumlahkan komponen berbobot dan
tidak memakai model *deep learning*. KBF kini menjawab **kueri fuzzy model Tahani**
(`backend/app/fuzzy.py`) atas basis data profesi.

**Masalah yang diselesaikan.** Kueri basis data biasa bersifat tegas: "gaji ≥ 13
juta" membuang profesi bergaji 12,9 juta sama kerasnya dengan profesi bergaji 5
juta, dan "syarat pengalaman ≤ 0 tahun" membuang profesi yang hanya meminta 1
tahun. Sistem seperti itu memang hanya mencocokkan isian dengan basis
pengetahuan. Kueri fuzzy memberi derajat kecocokan: hampir memenuhi berarti
derajatnya tinggi, bukan nol.

**Langkah.**

1. Fuzzifikasi. Empat variabel linguistik, tiap variabel tiga himpunan (RENDAH /
   SEDANG / TINGGI; untuk pengalaman PEMULA / MENENGAH / SENIOR) dengan fungsi
   bahu kiri, segitiga, dan bahu kanan. Batasnya diambil dari sebaran data 35
   profesi (gaji: kuartil 9 / 10,5 / 17,5 juta → 8 / 12 / 18), dan tabel
   lengkapnya ada di hasil-evaluasi.md A.10.
2. Penyusunan kueri dari jawaban pengguna (`susun_kueri`):
   - kecocokan minat TINGGI dan minat bidang TINGGI (selalu);
   - gaji pada tingkat ekspektasi pengguna atau di atasnya: ekspektasi RENDAH
     (≤ 10 juta) tidak ikut kueri, SEDANG → gaji NOT RENDAH, TINGGI → gaji TINGGI;
   - syarat pengalaman pada tingkat pengalaman pengguna atau di bawahnya: PEMULA →
     PEMULA, MENENGAH → NOT SENIOR, SENIOR tidak ikut kueri.
   Sampai 30 November 2026 ada predikat kelima, stabilitas NOT RENDAH bagi yang
   menanggung keluarga; sudah dihapus (lihat "Stabilitas kerja dihapus").
3. Derajat keanggotaan tiap predikat untuk tiap profesi (NOT = 1 − derajat).
4. Fire strength = AND = minimum seluruh derajat. Inilah Skor_KBF. Predikat
   dengan derajat terkecil disebut *penentu* dan ditampilkan ke pengguna sebagai
   alasan ("syarat yang paling menahan kecocokan profilmu").
5. Profesi dengan fire strength sama diurutkan dengan **leximin** (Dubois,
   Fargier & Prade, 1996): derajat terkecil kedua, lalu ketiga, dan seterusnya.
   Leximin tidak pernah membalik urutan fire strength; ia hanya memecah seri.

Penyaring mutlak pendidikan tetap tegas, karena syarat ijazah adalah aturan dan
bukan preferensi. CBF, kNN lowongan, dan rumus hibrida tidak berubah.

**Koreksi 26 November 2026: "atau lebih" ditulis dengan NOT, bukan OR.** Versi
pertama menulis syarat "SEDANG atau lebih" sebagai SEDANG OR TINGGI (maksimum).
Ketiga himpunan saling tumpang-tindih dan jumlah derajatnya selalu 1, sehingga di
titik temu dua himpunan maksimumnya hanya 0,5. Akibatnya profesi bergaji 15 juta
(titik temu SEDANG–TINGGI) hanya "setengah memenuhi" syarat gaji SEDANG ke atas,
dan bagi pengguna berekspektasi RENDAH, 21 dari 35 profesi mendapat derajat gaji
di bawah 1 walaupun semuanya memenuhi ekspektasi. Karena skor = minimum, derajat
0,5 itu bisa menjadi penentu dan muncul sebagai alasan yang keliru. Sekarang
syarat "X atau lebih" = NOT (himpunan di bawah X), yang bernilai 1 di seluruh
wilayah X ke atas dan sama dengan X di wilayah peralihan; syarat yang pasti
dipenuhi semua profesi tidak ikut kueri. NOT adalah operator baku model Tahani
(komplemen), jadi metodenya tidak berubah. Contoh perhitungan lengkap ada di
hasil-evaluasi.md A.11.

**Koreksi 30 November 2026: kebocoran gaji di persona simulasi, dan pemecah seri
leximin.** Versi sebelumnya melaporkan *KBF saja* fuzzy 60,6% jauh di bawah KBF
saja pembobotan 74,5%. Dua sebab ditemukan:

1. *Persona membocorkan profesi asalnya.* Ekspektasi gaji persona disalin persis
   dari gaji minimum profesi asal di basis data. Komponen finansial pembobotan
   mencocokkan angka itu dengan angka di basis data, sehingga bisa membedakan,
   misalnya, Mobile Developer Android (gaji minimum 5,5 juta) dari iOS (6 juta)
   hanya karena persona iOS "kebetulan" mengisi tepat 6 juta. Orang sungguhan
   tidak mengetik gaji minimum sebuah profesi di basis data. Itulah persis kritik
   dosen terhadap rancangan lama: sekadar mencocokkan isian dengan basis data.
   Sekarang ekspektasi persona diambil acak di antara gaji minimum dan gaji tengah
   profesi asal, dibulatkan ke kelipatan Rp500 ribu. Rancangan lama tetap diuji
   sebagai pembanding.
2. *Seri diputus sembarang.* AND = minimum hanya melihat satu predikat, dan
   beberapa profesi memang punya profil minat O*NET dan bidang yang identik
   (Backend dan Fullstack Developer, Android dan iOS, Computer Vision dan NLP
   Engineer, IT Project Manager dan Scrum Master). Pada 25,4% persona umum (seed
   42) profesi asal seri di puncak dengan profesi lain, lalu seri itu diputus
   menurut kode profesi. Sekarang diputus dengan leximin (langkah 5 di atas).

Hasil KBF saja (α = 1,0; hasil-evaluasi.md A.10, Hit@1):

| Kelompok | Fuzzy Tahani | Pembobotan lama | p McNemar |
|---|---:|---:|---:|
| Umum | 66,5% | 65,9% | 0,72 |
| Pemula (2–4 keahlian) | 65,7% | 64,4% | 0,38 |
| Mahasiswa (0 tahun) | 64,3% | 62,6% | 0,27 |
| Umum, persona lama (gaji bocor) | 62,4% | 73,4% | < 0,001 |

Tanpa kebocoran, KBF fuzzy sama baiknya atau sedikit lebih baik daripada
pembobotan pada ketiga kelompok, tetapi selisihnya tidak bermakna. Sejak
stabilitas dihapus (1 Desember) kedua metode memakai masukan yang sama; selisih
bermakna pada persona bertanggungan sebelumnya ikut hilang karena kelompok itu
tidak lagi dibedakan. Keunggulan pembobotan sebelumnya (73,4%) hanya muncul bila isian gaji sama persis
dengan angka di basis data. Profesi yang profil minat dan bidangnya identik tetap
tidak bisa dibedakan oleh KBF mana pun; itu tugas sisi skill.

**Hasil hibrida (simulasi, hasil-evaluasi.md A.10, Hit@1).** Pada ketiga kelompok
persona, hibrida dengan fuzzy Tahani lebih baik daripada kueri tegas yang sama dan
daripada pembobotan lama, semuanya p ≤ 0,001 (McNemar):

| Kelompok | Fuzzy Tahani | Kueri tegas | Pembobotan lama |
|---|---:|---:|---:|
| Umum | 82,9% | 77,6% | 71,6% |
| Pemula (2–4 keahlian) | 71,1% | 67,5% | 43,1% |
| Mahasiswa (0 tahun) | 82,9% | 71,0% | 76,3% |

Riwayat: dengan predikat stabilitas (30 November) angkanya 81,6% / 69,4% / 82,0%,
dan kelompok bertanggungan 79,1% (kini dibahas di A.8). Setelah koreksi NOT
(26 November, persona lama) angkanya 82,1% / 67,9% /
79,6% / 77,4%; selisih fuzzy dengan pembobotan pada mahasiswa waktu itu tipis
(p = 0,045). Sebelum koreksi NOT: 79,3% / 61,4% / 80,3% / 76,2%.

**Yang perlu dijelaskan jujur.**

- Selisih KBF saja fuzzy dengan pembobotan kecil dan tidak bermakna. Keunggulan yang jelas ada di hibrida, yaitu
  konfigurasi yang dipakai aplikasi: KBF fuzzy memberi derajat rendah pada profesi
  yang melanggar salah satu syarat, sehingga sisi skill memilih di antara profesi
  yang memang sesuai preferensi.
- Batas himpunan kecocokan minat (0,6 / 0,8 / 1,0) dipilih dari uji kepekaan pada
  simulasi. Pilihan itu diperiksa pada persona dari seed lain yang tidak dipakai
  untuk memilih, dan urutannya sama: 84,4% (0,6 / 0,8 / 1,0), 82,9% (0,5 / 0,7 / 0,9),
  82,1% (0,4 / 0,6 / 0,8).
- Konfigurasi proposal (Iachan, α = 0,6, dengan kepribadian) di A.1 masih sedikit
  di atas hibrida bawaan (86,4% vs 85,1%, p = 0,35, tidak bermakna). Kepribadian persona
  dibangkitkan dari profil ideal profesinya sendiri, jadi simulasi menguntungkan
  kepribadian (lihat hasil-evaluasi.md A.9).
- Uji lowongan nyata (bagian C) hanya mengukur sisi skill (α = 0), karena lowongan
  tidak memuat minat. Bagian itu tidak berubah oleh metode KBF.

**Persona semi-nyata (1 Desember 2026, hasil-evaluasi.md A.13).** Persona simulasi
mengambil keahlian dari daftar skill profesi di basis pengetahuan, sehingga sisi skill
hampir pasti benar dan "CBF saja" tampak lebih tinggi daripada hibrida (92,7% vs
85,1% di A.1). Untuk menutup celah ini, 700 persona (20 per profesi) diberi keahlian
dari satu lowongan nyata berlabel profesi (Djinni dan LinkedIn 2023), sedangkan minat,
bidang, pengalaman, dan gaji tetap dibangkitkan. kNN lowongan memakai indeks dari
lipatan lain (validasi silang 5-lipat), sehingga lowongan uji tidak pernah menjadi
tetangganya sendiri. Hasil Hit@1:

| Konfigurasi | Hit@1 |
|---|---:|
| Hibrida fuzzy Tahani (bawaan) | 80,6% |
| Hibrida kueri tegas | 74,6% |
| KBF saja, fuzzy | 67,6% |
| KBF saja, pembobotan | 64,6% |
| Hibrida pembobotan lama | 64,1% |
| Sisi skill saja (CBF + kNN lowongan) | 55,4% |
| CBF saja | 43,7% |

Dengan keahlian dari data nyata, hibrida mengungguli tiap komponennya dan semua
pembanding (p < 0,001). Keunggulan CBF saja di A.1 hanyalah akibat persona yang
dibangkitkan dari basis pengetahuan. Sisi minat persona semi-nyata tetap dibangkitkan
dari profil profesi, karena belum ada data nyata yang memuat minat dan profesi aktual
sekaligus; celah itu hanya bisa ditutup dengan data responden (bagian B).

**Validasi basis pengetahuan dengan lowongan publik (1 Desember 2026,
hasil-evaluasi.md C.4, C.5, A.8).** Dua asumsi yang sebelumnya hanya bisa menunggu pakar
sekarang diperiksa dengan data yang diolah setelah basis pengetahuan disusun.

- *Relasi skill.* Dengan 82.204 lowongan publik berlabel profesi (Djinni dan LinkedIn
  2023), sebuah relasi dianggap didukung data bila skill itu secara bermakna lebih sering
  disebut lowongan profesi tersebut daripada lowongan profesi lain. Ujinya z dua proporsi
  satu sisi, dengan koreksi Benjamini–Hochberg pada q < 0,05.
  - Relasi dari data lowongan Indonesia: 74,2% didukung (244 dapat dinilai).
  - Relasi hasil kurasi: 70,3% didukung (391 dapat dinilai). Khusus keahlian wajib: 85,3%.
  - Kesimpulannya, relasi kurasi sama sahihnya dengan relasi dari data.
  - 116 relasi kurasi tidak didukung data, dan 200 tidak dapat dinilai karena skill-nya
    tidak pernah terdeteksi di lowongan. Keduanya menjadi prioritas penilaian pakar.
  - Ditemukan 15 calon relasi baru. Calon ini tidak ditambahkan otomatis, karena lowongan
    yang sama dipakai untuk menguji kNN.
- *Indeks stabilitas.* Pembandingnya porsi lowongan berstatus tetap per profesi.
  - Indeks tidak sejalan dengan Jobstreet Malaysia 2025 (ρ = −0,43; p = 0,12; 14 profesi)
    maupun LinkedIn 2023 (ρ = −0,08; p = 0,68; 27 profesi).
  - Kedua sumber itu juga tidak saling sejalan (ρ = −0,08), jadi porsi lowongan tetap belum
    bisa menggantikan indeks.
  - Karena itu predikat stabilitas dihapus; lihat bagian berikut.

**Stabilitas kerja dihapus (1 Desember 2026, hasil-evaluasi.md A.8).** Diputuskan
Zaidan setelah C.5; perlu dilaporkan ke pembimbing karena mengubah rancangan
proposal (penalti stabilitas sosial).

- Yang dihapus: predikat "stabilitas NOT RENDAH" di kueri fuzzy, komponen stabilitas
  di pembobotan, alasan "pola kerjanya relatif stabil", dan pertanyaan tanggungan
  keluarga di kuesioner (juga barisnya di halaman Profil). Indeks tetap di basis
  pengetahuan; skema `dengan_stabilitas` memulihkannya hanya untuk pembanding.
- Masalah utamanya ada pada operator minimum. Derajat NOT RENDAH menjadi batas atas
  skor KBF bagi pengguna bertanggungan: Blockchain Developer 0, Mobile lintas-platform
  dan Technical Writer 0,25, dan 15 profesi hybrid/remote (Backend, Frontend,
  Fullstack, Data Analyst/Engineer/Scientist, AI, ML, NLP, DevOps, Cloud, SRE, UI/UX,
  Pentester, Digital Marketing Analyst) 0,75. Anggapan "remote berarti kurang stabil"
  itulah yang tidak didukung data (C.5).
- Pada 1.400 persona bertanggungan, H3 diterima: porsi profesi berstabilitas RENDAH di
  lima teratas 5,2% tanpa predikat dan 4,6% dengan predikat (p < 0,001). Biayanya
  Hit@1 83,4% tanpa predikat vs 79,6% dengan predikat (p < 0,001).
- Penurunan itu terpusat pada profesi yang terbatasi: 81,2% → 73,2% (720 persona,
  p < 0,001). Pada 17 profesi lain 85,7% vs 86,3% (p = 0,13). Jadi biaya predikat itu
  ditanggung seluruhnya oleh profesi yang terbatasi, demi efek H3 yang kecil.
- Pembobotan juga sedikit lebih baik tanpa stabilitas (71,6% vs 70,3%).

**Label skor dari hedge Zadeh (30 November 2026).** Ambang label di antarmuka
sebelumnya 75 / 60 / 45%, ditetapkan penulis tanpa dasar. Sekarang skor akhir
dibaca sebagai derajat keanggotaan profesi pada himpunan fuzzy COCOK, dan label
diturunkan dengan linguistic hedge Zadeh (1972) pada titik silang 0,5, titik yang
sama dengan potongan α pembanding kueri tegas:

| Label | Hedge | Syarat | Ambang skor |
|---|---|---|---:|
| Sangat Cocok | konsentrasi (*very*) | COCOK² ≥ 0,5 | 0,71 |
| Cocok | – | COCOK ≥ 0,5 | 0,50 |
| Cukup Cocok | dilatasi (*more or less*) | √COCOK ≥ 0,5 | 0,25 |
| Kurang Cocok | – | selebihnya | – |

Skor akhir adalah rata-rata berbobot fire strength dan skor skill; rata-rata
berbobot termasuk operator agregasi rata-rata dalam teori himpunan fuzzy, jadi
hasilnya tetap di 0–1 dan bisa dibaca sebagai derajat keanggotaan.

Pemeriksaan dengan data (hasil-evaluasi.md A.12, 18.600 kartu lima teratas dari
3.720 persona, tiga kelompok A.10):

- Label berurutan sesuai artinya. Porsi kartu yang profesinya memang profesi
  asal persona: Sangat Cocok 88,7%, Cocok 52,9%, Cukup Cocok 14,8%, Kurang Cocok
  1,2%. Porsi yang bidangnya tepat: 99,5% / 95,5% / 64,2% / 14,9%.
- Tidak ada profesi peringkat satu yang berlabel Kurang Cocok. Dengan ambang lama
  15,6% profesi peringkat satu berlabel Kurang Cocok, dan 71,5% seluruh kartu.
- Kalibrasi isotonik, yang menurunkan ambang dari data tanpa teori hedge, memberi
  0,68 (95% CI 0,63–0,69) untuk "peluang profesinya tepat ≥ 66%" dan 0,50
  (0,48–0,51) untuk "≥ 33%"; arti peluang mengikuti skala IPCC AR6. Ambang
  Cocok sama persis; ambang Sangat Cocok sedikit lebih ketat daripada yang
  dibutuhkan data, jadi label itu tidak berlebihan.
- Untuk Cukup Cocok data memberi 0,33, sedangkan hedge 0,25. Label ini dibaca
  "bidangnya cenderung pas, profesinya belum tentu".

Persona hanya punya satu profesi asal, jadi porsi "tepat" adalah batas bawah.
Validasi pada orang sungguhan memakai penilaian relevansi responden (B.4b).

**Rujukan.** Tahani, V. (1977). A conceptual framework for fuzzy query processing:
A step toward very intelligent database systems. *Information Processing &
Management*, 13(5), 289–303. Kusumadewi, S., & Purnomo, H. (2010). *Aplikasi Logika
Fuzzy untuk Pendukung Keputusan* (ed. 2). Graha Ilmu. Dubois, D., Fargier, H., &
Prade, H. (1996). Refinements of the maximin approach to decision-making in a fuzzy
environment. *Fuzzy Sets and Systems*, 81(1), 103–122. Zadeh, L. A. (1972). A
fuzzy-set-theoretic interpretation of linguistic hedges. *Journal of Cybernetics*,
2(3), 4–34. Silva Filho, T., Song, H., Perello-Nieto, M., Santos-Rodriguez, R.,
Kull, M., & Flach, P. (2023). Classifier calibration: A survey on how to assess and
improve predicted class probabilities. *Machine Learning*, 112(9), 3211–3260.
IPCC (2023). *Climate Change 2023: Synthesis Report, Summary for Policymakers*
(skala peluang terkalibrasi).

**Yang dihapus.** Uji coba LLM sebagai *re-ranker* (Groq) dan pilot *fine-tuning*
transformer (`ml/`) tidak dipakai dan sudah dihapus dari repositori. Riwayatnya ada
di commit 8c9bc3b dan f08eb76.

