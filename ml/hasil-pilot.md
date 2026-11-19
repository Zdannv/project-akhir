# Pilot fine-tuning transformer (MiniLM, laptop M1)

Model `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` di-fine-tune
penuh dengan kepala klasifikasi 35 profesi (`ml/latih_transformer.py`, bawaan:
3 epoch, batch 32, lr 3e-5, maks. 1.500 lowongan per profesi, 27.265 lowongan
latih). Perangkat: Apple M1 16 GB (MPS), sekitar 37 menit.

Perbandingan (`ml/banding.py`) memakai kode mesin backend untuk CBF dan kNN dan
bobot penggabungan tetap (1/2 atau 1/3), tidak disetel pada data uji. Acuan uji
McNemar (Hit@1) dan Wilcoxon (reciprocal rank) = konfigurasi aplikasi sekarang.

| Data uji | n | CBF + kNN (sekarang) MRR | CBF + kNN + Transformer MRR | Hit@1 sekarang → baru | p McNemar | p Wilcoxon |
|---|---:|---:|---:|---|---:|---:|
| Uji dalam (lipatan 1 kasus kNN) | 1.304 | 0,693 | 0,718 | 55,9% → 58,1% | 0,018 | < 0,001 |
| Jobstreet Malaysia 2025 | 385 | 0,563 | 0,591 | 42,9% → 46,0% | 0,043 | < 0,001 |
| LinkedIn Indonesia 2026 | 863 | 0,632 | 0,658 | 46,6% → 48,7% | 0,073 | < 0,001 |

Transformer saja sudah lebih baik dari kNN saja di ketiga data (MRR 0,715 / 0,595 /
0,651 vs 0,692 / 0,563 / 0,627). Langkah berikutnya: model lebih besar dan data
tanpa batas per profesi di GPU lab, dengan uji yang sama.
