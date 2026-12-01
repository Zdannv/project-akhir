"""Evaluasi mesin rekomendasi.

Dua bagian yang sengaja dipisah karena kekuatan buktinya berbeda:

  A. SIMULASI — persona sintetis yang dibangkitkan dari basis pengetahuan.
     Menjawab: apakah mesin konsisten, dan apa sumbangan tiap komponen?
     (KBF saja vs CBF saja vs hibrida, kepekaan terhadap alpha, Iachan vs
     korelasi.) Karena personanya berasal dari data yang sama dengan yang
     dipakai mesin, angka di sini adalah BATAS ATAS dan BUKAN bukti akurasi
     pada manusia.

  B. DATA RESPONDEN — jawaban sungguhan yang tersimpan di SQLite.
     Menjawab pertanyaan pengujian di buku proposal: Hit Rate@5 terhadap
     profesi aktual responden profesional, Precision@K dari penilaian
     relevansi, skor SUS, dan reliabilitas kuesioner (Cronbach's alpha).
     Karena jawaban mentahnya disimpan, perbandingan konfigurasi di bagian A
     diulang juga di sini.

Jalankan:  python scripts/evaluasi.py [--persona 40] [--seed 42] [--lowongan jobs.xlsx]
Keluaran:  docs/hasil-evaluasi.md dan docs/hasil-evaluasi.json

  C. LOWONGAN NYATA — lowongan LinkedIn mentah sebagai kasus uji di luar
     simulasi (app/lowongan.py). Menguji sisi keahlian pada teks lowongan
     apa adanya.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import fuzzy  # noqa: E402
from app import statistik as st  # noqa: E402
from app.evaluasi import (KONFIG_ABLASI, KONFIG_BASELINE, MIN_RELIABILITAS, NAMA_ACAK, NAMA_BAWAAN, NAMA_KBF_BOBOT,  # noqa: E402
                          NAMA_DENGAN_KEPRIBADIAN,
                          NAMA_LOKAL,
                          data_responden, metrik, metrik_acak, metrik_ci, posisi_jaccard, posisi_profesi,
                          uji_berpasangan)
from app.hibrida import peringkat  # noqa: E402
from app.lowongan import baca_lowongan  # noqa: E402
from app.knn import (BERKAS_KASUS_LOWONGAN, IndeksKasus, Kasus, idf, kasus_dari_berkas, kemiripan,  # noqa: E402
                     _vektor)
from app.kbf import saring  # noqa: E402
from app.hibrida import Konfigurasi  # noqa: E402
from app.kb import AKAR, BIG5, RIASEC, BasisPengetahuan, muat_kb  # noqa: E402
from app.kbf import ProfilPengguna  # noqa: E402

KELUARAN = AKAR / "docs" / "hasil-evaluasi.md"
KELUARAN_JSON = AKAR / "docs" / "hasil-evaluasi.json"
BERKAS_UJI_JOBSTREET = AKAR / "data" / "validasi_lowongan" / "jobstreet_my2025.json"
# Data mentah scraping disimpan di luar repositori, di laptop penulis.
BERKAS_LOWONGAN = Path.home() / "Downloads" / "jobs.xlsx"


def jepit(x: float) -> float:
    return max(0.0, min(1.0, x))


# ── A. Simulasi ─────────────────────────────────────────────────────────────
def persona(p: dict, kb: BasisPengetahuan, acak: random.Random,
            sigma: float, semua_skill: list[str], n_derau: int = 2,
            peluang: tuple[float, float] = (0.75, 0.35), n_skill: int | None = None,
            pengalaman: float | None = None, tanggungan: bool | None = None,
            gaji_persis: bool = False) -> ProfilPengguna:
    """Satu orang rekaan yang 'cocok' dengan profesi p, dengan derau.

    Minat dan kepribadian: profil profesi + derau Gauss. Kepribadian tidak lagi
    dipakai skema bawaan; ia hanya diisi untuk skema pembanding (proposal dan
    rancangan sebelumnya) dan karena dibangkitkan dari profil ideal profesi
    sendiri, simulasi ini menguntungkan kepribadian. Skill: sebagian skill
    wajib (peluang 0,75) dan pilihan (0,35) profesi itu, ditambah dua skill
    acak yang tidak berhubungan — orang sungguhan tidak pernah punya persis
    daftar skill sebuah lowongan.

    Varian untuk uji yang lebih sulit:
      n_skill     pemula: hanya sekian skill profesi (wajib didahulukan)
      pengalaman  tahun pengalaman tetap, misalnya 0 untuk mahasiswa
      tanggungan  memaksa ada/tidaknya tanggungan keluarga
      gaji_persis rancangan simulasi lama: ekspektasi gaji = gaji minimum
                  profesi asal persis (lihat di bawah)

    Ekspektasi gaji diambil acak di antara gaji minimum dan gaji tengah
    profesi asal, dibulatkan ke kelipatan Rp500 ribu seperti angka yang
    diketik orang. Rancangan lama menyalin gaji minimum profesi asal apa
    adanya; angka itu membocorkan profesi asal, dan metode yang mencocokkan
    angka masukan dengan angka di basis data (KBF pembobotan) diuntungkan
    olehnya. Rancangan lama tetap diuji di A.10 sebagai pembanding.
    """
    riasec = {t: jepit((p["riasec"][t] - 1) / 6 + acak.gauss(0, sigma)) for t in RIASEC}
    big5 = {d: jepit(p["big5_ideal"][d] + acak.gauss(0, sigma)) for d in BIG5}
    skill = {}
    milik = kb.skill_profesi(p["id"])
    if n_skill is None:
        for s in milik:
            if acak.random() < (peluang[0] if s["wajib"] else peluang[1]):
                skill[s["skill_id"]] = acak.choice((1, 2, 2, 3))
    else:
        wajib = [s["skill_id"] for s in milik if s["wajib"]]
        pilihan = [s["skill_id"] for s in milik if not s["wajib"]]
        acak.shuffle(wajib); acak.shuffle(pilihan)
        for sid in (wajib + pilihan)[:n_skill]:
            skill[sid] = acak.choice((1, 1, 2))
    for sid in acak.sample(semua_skill, n_derau):
        skill.setdefault(sid, acak.choice((1, 2)))
    # Minat bidang: bobot bidang profesi + derau. Pengalaman bawaan: memenuhi
    # syarat profesi asalnya, karena persona ini memang "orang yang cocok" di sana.
    bidang = {b["kode"]: jepit(p["bidang"].get(b["kode"], 0.2) + acak.gauss(0, 2 * sigma)) for b in kb.bidang}
    if pengalaman is None:
        pengalaman = p["pengalaman_min_tahun"] + acak.choice((0, 0.5, 1.5))
    ekspektasi = round(acak.uniform(p["gaji_min"], p["gaji_median"]) / 500_000) * 500_000
    return ProfilPengguna(
        bidang=bidang, pengalaman=pengalaman,
        riasec=riasec, big5=big5,
        rank_pendidikan=max(p["pendidikan_min_rank"], 4),
        domisili="Jakarta", bersedia_relokasi=True,
        ekspektasi_gaji=p["gaji_min"] if gaji_persis else ekspektasi,
        punya_tanggungan=acak.random() < 0.3 if tanggungan is None else tanggungan,
        skill=skill,
    )


def posisi_semua(kasus: list, kb: BasisPengetahuan, konfig: dict) -> dict[str, list]:
    """Peringkat jawaban benar per kasus untuk tiap konfigurasi. Nilai konfig
    berupa Konfigurasi, atau "jaccard" untuk baseline Jaccard."""
    hasil = {}
    for nama, k in konfig.items():
        if k == "jaccard":
            hasil[nama] = [posisi_jaccard(pr, pid, kb) for pid, pr in kasus]
        else:
            hasil[nama] = [posisi_profesi(pr, pid, kb, k) for pid, pr in kasus]
    return hasil


def ringkas(posisi: dict[str, list], acuan: str | None = None, k_uji: int = 1) -> dict:
    """Metrik dengan CI tiap konfigurasi, dan uji berpasangan terhadap `acuan`."""
    out = {nama: metrik_ci(pos) for nama, pos in posisi.items()}
    if acuan:
        for nama, pos in posisi.items():
            if nama != acuan:
                out[nama]["uji"] = uji_berpasangan(posisi[acuan], pos, k_uji)
    return out


NAMA_JACCARD = "Baseline: kecocokan keahlian Jaccard"
NAMA_TANPA_BIDANG = "Hibrida tanpa minat bidang"
NAMA_TANPA_KESIAPAN = "Hibrida tanpa kesiapan pengalaman"
NAMA_DENGAN_STABILITAS = "Hibrida dengan predikat stabilitas (rancangan sebelumnya)"
NAMA_BOBOT_STABILITAS = "Hibrida dengan KBF pembobotan + stabilitas (rancangan sebelumnya)"


def simulasi(kb: BasisPengetahuan, n_persona: int, seed: int, sigma: float) -> dict:
    acak = random.Random(seed)
    semua_skill = [s["id"] for s in kb.skill]
    kasus = [(p["id"], persona(p, kb, acak, sigma, semua_skill))
             for p in kb.profesi for _ in range(n_persona)]

    def jalankan(konfig: Konfigurasi) -> dict:
        return metrik([posisi_profesi(pr, pid, kb, konfig) for pid, pr in kasus])

    # Persona "generalis": profil yang sama kuatnya, tetapi punya 15 skill lain
    # di luar profesinya. Menguji seberapa tahan tiap ruang CBF terhadap orang
    # yang skill-nya banyak.
    acak_g = random.Random(seed)
    generalis = [(p["id"], persona(p, kb, acak_g, sigma, semua_skill, n_derau=15))
                 for p in kb.profesi for _ in range(n_persona)]

    def jalankan_di(daftar: list, konfig: Konfigurasi) -> dict:
        return metrik([posisi_profesi(pr, pid, kb, konfig) for pid, pr in daftar])

    ruang = {}
    for nama_set, daftar in (("spesialis (2 skill lain)", kasus), ("generalis (15 skill lain)", generalis)):
        for r in ("profesi", "global"):
            ruang[f"CBF saja, ruang {r} — {nama_set}"] = jalankan_di(daftar, Konfigurasi(alpha=0.0, beta_lowongan=0.0, ruang_cbf=r))
            ruang[f"Hibrida, ruang {r} — {nama_set}"] = jalankan_di(daftar, Konfigurasi(ruang_cbf=r))

    ablasi_konfig = KONFIG_ABLASI | KONFIG_BASELINE | {NAMA_JACCARD: "jaccard"}
    ablasi = ringkas(posisi_semua(kasus, kb, ablasi_konfig), acuan=NAMA_BAWAAN)
    ablasi[NAMA_ACAK] = metrik_acak([len(saring(pr, kb)[0]) for _, pr in kasus])

    return {
        "ruang": ruang,
        "n": len(kasus),
        "ablasi": ablasi,
        "alpha": {a / 10: jalankan(Konfigurasi(alpha=a / 10)) for a in range(11)},
        "alpha_iachan": {a / 10: jalankan(Konfigurasi(alpha=a / 10, metode_riasec="iachan")) for a in range(11)},
        "riasec": {m: jalankan(Konfigurasi(metode_riasec=m)) for m in ("iachan", "korelasi")},
        "riasec_kbf": {m: jalankan(Konfigurasi(alpha=1.0, metode_riasec=m)) for m in ("iachan", "korelasi")},
        "derau": kurva_derau(kb, n_persona, seed),
        "pemula": uji_pemula(kb, n_persona, seed, sigma),
        "mahasiswa": uji_mahasiswa(kb, n_persona, seed, sigma),
        "tanggungan": uji_tanggungan(kb, n_persona, seed, sigma),
        "kepribadian": uji_kepribadian(kb, n_persona, seed, sigma),
        "fuzzy": uji_fuzzy(kb, n_persona, seed, sigma),
        "label": uji_label(kb, n_persona, seed, sigma),
        "semi_nyata": uji_semi_nyata(kb, 20, seed, sigma),
        "contoh": contoh_perhitungan(kb),
        "contoh_fuzzy": contoh_fuzzy(kb),
    }


KONFIG_KURVA = {
    NAMA_BAWAAN: Konfigurasi(),
    "KBF saja": Konfigurasi(alpha=1.0),
    "CBF saja": Konfigurasi(alpha=0.0, beta_lowongan=0.0),
    NAMA_JACCARD: "jaccard",
}


def kurva_derau(kb: BasisPengetahuan, n_persona: int, seed: int) -> dict:
    """Seberapa cepat ketepatan turun ketika persona makin jauh dari profil
    profesinya: (1) derau minat dibesarkan, (2) keahlian yang
    dimiliki makin sedikit."""
    semua_skill = [s["id"] for s in kb.skill]
    n = max(10, n_persona // 2)
    hasil = {"sigma": {}, "kelengkapan": {}}
    for sigma in (0.06, 0.12, 0.20, 0.30, 0.40):
        acak = random.Random(seed)
        kasus = [(p["id"], persona(p, kb, acak, sigma, semua_skill)) for p in kb.profesi for _ in range(n)]
        hasil["sigma"][sigma] = {nama: metrik(pos) for nama, pos in posisi_semua(kasus, kb, KONFIG_KURVA).items()}
    for skala in (1.0, 0.6, 0.35, 0.15):
        acak = random.Random(seed)
        kasus = [(p["id"], persona(p, kb, acak, 0.20, semua_skill, peluang=(0.75 * skala, 0.35 * skala)))
                 for p in kb.profesi for _ in range(n)]
        hasil["kelengkapan"][skala] = {nama: metrik(pos) for nama, pos in posisi_semua(kasus, kb, KONFIG_KURVA).items()}
    return hasil


def uji_pemula(kb: BasisPengetahuan, n_persona: int, seed: int, sigma: float) -> dict:
    """Hipotesis H1: pada pengguna dengan sedikit keahlian (2–4), komponen minat
    bidang kerja TI menaikkan ketepatan. Pengalaman dibuat memenuhi syarat
    supaya yang diuji hanya minat bidang. Uji McNemar pada Hit@3."""
    acak = random.Random(seed + 1)
    semua_skill = [s["id"] for s in kb.skill]
    kasus = [(p["id"], persona(p, kb, acak, sigma, semua_skill, n_skill=acak.choice((2, 3, 4))))
             for p in kb.profesi for _ in range(n_persona)]
    konfig = {NAMA_BAWAAN: Konfigurasi(), NAMA_TANPA_BIDANG: Konfigurasi(skema_bobot="tanpa_bidang"),
              "KBF saja": Konfigurasi(alpha=1.0), "CBF saja": Konfigurasi(alpha=0.0, beta_lowongan=0.0),
              NAMA_JACCARD: "jaccard"}
    return {"n": len(kasus), "hasil": ringkas(posisi_semua(kasus, kb, konfig), acuan=NAMA_BAWAAN, k_uji=3)}


def uji_mahasiswa(kb: BasisPengetahuan, n_persona: int, seed: int, sigma: float) -> dict:
    """Hipotesis H2: bagi mahasiswa tanpa pengalaman, komponen kesiapan
    pengalaman menurunkan porsi profesi senior (syarat >= 2 tahun) di lima
    rekomendasi teratas tanpa menurunkan ketepatan untuk profesi tingkat awal."""
    acak = random.Random(seed + 2)
    semua_skill = [s["id"] for s in kb.skill]
    awal = [p for p in kb.profesi if p["pengalaman_min_tahun"] == 0]
    kasus = [(p["id"], persona(p, kb, acak, sigma, semua_skill, n_skill=acak.choice((3, 4, 5, 6)), pengalaman=0.0))
             for p in awal for _ in range(n_persona)]
    senior = {p["id"] for p in kb.profesi if p["pengalaman_min_tahun"] >= 2}
    konfig = {NAMA_BAWAAN: Konfigurasi(), NAMA_TANPA_KESIAPAN: Konfigurasi(skema_bobot="tanpa_kesiapan")}
    posisi = posisi_semua(kasus, kb, konfig)
    hasil = ringkas(posisi, acuan=NAMA_BAWAAN, k_uji=3)
    for nama, k in konfig.items():
        porsi = []
        for _, pr in kasus:
            semua, _ = peringkat(pr, kb, k)
            porsi.append(sum(1 for b in semua[:5] if b["profesi_id"] in senior) / 5)
        hasil[nama]["porsi_senior"] = statistics.mean(porsi)
        hasil[nama]["_porsi"] = porsi
    a, b = hasil[NAMA_BAWAAN].pop("_porsi"), hasil[NAMA_TANPA_KESIAPAN].pop("_porsi")
    hasil[NAMA_TANPA_KESIAPAN]["uji_porsi"] = st.wilcoxon(a, b)
    return {"n": len(kasus), "n_profesi": len(awal), "n_senior": len(senior), "hasil": hasil}


def uji_kepribadian(kb: BasisPengetahuan, n_persona: int, seed: int, sigma: float) -> dict:
    """Dampak menghapus kepribadian pada dua keadaan: (a) kepribadian persona
    dibangkitkan dari profil ideal profesinya, keadaan yang paling menguntungkan
    kepribadian; (b) kepribadian persona acak, yaitu orang yang memilih profesi
    walaupun kepribadiannya tidak sesuai profil ideal. Keduanya persona pemula
    (2–4 keahlian), sehingga sisi KBF menanggung beban pembeda terbesar."""
    semua_skill = [s["id"] for s in kb.skill]
    konfig = {NAMA_BAWAAN: Konfigurasi(), NAMA_DENGAN_KEPRIBADIAN: Konfigurasi(metode_kbf="bobot", skema_bobot="dengan_kepribadian")}
    hasil = {}
    for nama, acak_kepribadian in (("sesuai profil ideal", False), ("acak", True)):
        acak = random.Random(seed + 4)
        kasus = []
        for p in kb.profesi:
            for _ in range(n_persona):
                pr = persona(p, kb, acak, sigma, semua_skill, n_skill=acak.choice((2, 3, 4)))
                if acak_kepribadian:
                    pr = replace(pr, big5={d: acak.random() for d in BIG5})
                kasus.append((p["id"], pr))
        hasil[nama] = {"n": len(kasus), "hasil": ringkas(posisi_semua(kasus, kb, konfig), acuan=NAMA_BAWAAN, k_uji=3)}
    return hasil


def uji_tanggungan(kb: BasisPengetahuan, n_persona: int, seed: int, sigma: float) -> dict:
    """Mengapa predikat stabilitas dihapus. Persona yang menanggung keluarga,
    satu-satunya kelompok yang dikenai predikat itu, dihitung dengan dan tanpa
    stabilitas, pada metode fuzzy maupun pembobotan."""
    acak = random.Random(seed + 3)
    semua_skill = [s["id"] for s in kb.skill]
    kasus = [(p["id"], persona(p, kb, acak, sigma, semua_skill, tanggungan=True))
             for p in kb.profesi for _ in range(n_persona)]
    konfig = {NAMA_BAWAAN: Konfigurasi(), NAMA_DENGAN_STABILITAS: Konfigurasi(skema_bobot="dengan_stabilitas"),
              NAMA_KBF_BOBOT: Konfigurasi(metode_kbf="bobot"),
              NAMA_BOBOT_STABILITAS: Konfigurasi(metode_kbf="bobot", skema_bobot="dengan_stabilitas")}
    posisi = posisi_semua(kasus, kb, konfig)
    hasil = ringkas(posisi, acuan=NAMA_BAWAAN)
    # Karena AND = minimum, derajat "stabilitas NOT RENDAH" adalah batas atas skor
    # KBF profesi itu. Profesi berindeks < 0,75 punya derajat < 1, jadi terbatasi.
    batas = {p["id"]: round(1 - fuzzy.STABILITAS.derajat(p["stabilitas"])[fuzzy.RENDAH], 2) for p in kb.profesi}
    terbatas = {pid for pid, v in batas.items() if v < 1}
    sub = {}
    for nama_sub, isi in (("dibatasi", True), ("tidak dibatasi", False)):
        idx = [i for i, (pid, _) in enumerate(kasus) if (pid in terbatas) == isi]
        sub[nama_sub] = {"n": len(idx), "n_profesi": len({kasus[i][0] for i in idx}),
                         "hasil": ringkas({n: [posisi[n][i] for i in idx] for n in (NAMA_BAWAAN, NAMA_DENGAN_STABILITAS)},
                                          acuan=NAMA_BAWAAN)}
    # H3 rancangan sebelumnya: profesi berstabilitas RENDAH makin jarang di lima
    # teratas karena predikat itu menurunkannya.
    kurang = {p["id"] for p in kb.profesi if fuzzy.STABILITAS.tingkat(p["stabilitas"]) == fuzzy.RENDAH}
    berubah, porsi = 0, {NAMA_BAWAAN: [], NAMA_DENGAN_STABILITAS: []}
    for _, pr in kasus:
        a = [b["profesi_id"] for b in peringkat(pr, kb, konfig[NAMA_BAWAAN])[0][:5]]
        b = [b["profesi_id"] for b in peringkat(pr, kb, konfig[NAMA_DENGAN_STABILITAS])[0][:5]]
        berubah += set(a) != set(b)
        porsi[NAMA_BAWAAN].append(sum(x in kurang for x in a) / 5)
        porsi[NAMA_DENGAN_STABILITAS].append(sum(x in kurang for x in b) / 5)
    h3 = {nama: {"porsi": statistics.mean(v)} for nama, v in porsi.items()}
    h3[NAMA_DENGAN_STABILITAS]["uji"] = st.wilcoxon(porsi[NAMA_BAWAAN], porsi[NAMA_DENGAN_STABILITAS])
    kelompok_batas = defaultdict(list)
    for pid in terbatas:
        kelompok_batas[batas[pid]].append(kb.cari_profesi(pid)["nama"])
    return {"n": len(kasus), "hasil": hasil, "sub": sub, "h3": h3, "top5_berubah": berubah / len(kasus),
            "batas": {str(k): sorted(v) for k, v in sorted(kelompok_batas.items())},
            "n_terbatas": len(terbatas), "kurang_stabil": sorted(kb.cari_profesi(x)["nama"] for x in kurang)}


NAMA_KUERI_TEGAS = "Hibrida dengan kueri tegas (tanpa fuzzy)"


PERSONA_LAMA = "umum, rancangan lama (ekspektasi gaji = gaji minimum profesi asal persis)"
NAMA_KBF_FUZZY = "KBF saja (fuzzy Tahani, α = 1,0)"
NAMA_KBF_SAJA_BOBOT = "KBF saja (pembobotan, α = 1,0)"
KONFIG_KBF_SAJA = {NAMA_KBF_FUZZY: Konfigurasi(alpha=1.0), NAMA_KBF_SAJA_BOBOT: Konfigurasi(alpha=1.0, metode_kbf="bobot")}


def uji_fuzzy(kb: BasisPengetahuan, n_persona: int, seed: int, sigma: float) -> dict:
    """Fuzzy query Tahani dibandingkan dengan (a) kueri tegas yang sama tetapi
    tiap syarat hanya 0/1, dan (b) pembobotan komponen (rancangan sebelumnya),
    pada tiga kelompok persona. Ditambah kepekaan batas himpunan kecocokan minat."""
    semua_skill = [s["id"] for s in kb.skill]
    acak = random.Random(seed + 5)
    awal = [p for p in kb.profesi if p["pengalaman_min_tahun"] <= 1]
    kelompok = {
        "umum": [(p["id"], persona(p, kb, acak, sigma, semua_skill)) for p in kb.profesi for _ in range(n_persona)],
        "pemula (2–4 keahlian)": [(p["id"], persona(p, kb, acak, sigma, semua_skill, n_skill=acak.choice((2, 3, 4))))
                                  for p in kb.profesi for _ in range(n_persona)],
        "mahasiswa (0 tahun)": [(p["id"], persona(p, kb, acak, sigma, semua_skill, pengalaman=0))
                                for p in awal for _ in range(n_persona)],
        PERSONA_LAMA: [(p["id"], persona(p, kb, acak, sigma, semua_skill, gaji_persis=True))
                       for p in kb.profesi for _ in range(n_persona)],
    }
    konfig = {NAMA_BAWAAN: Konfigurasi(), NAMA_KUERI_TEGAS: Konfigurasi(metode_kbf="tegas"),
              NAMA_KBF_BOBOT: Konfigurasi(metode_kbf="bobot")}
    hasil = {nama: {"n": len(k), "hasil": ringkas(posisi_semua(k, kb, konfig), acuan=NAMA_BAWAAN)}
             for nama, k in kelompok.items()}
    # KBF saja: fuzzy dan pembobotan dibandingkan langsung, tanpa sisi skill.
    kbf_saja = {nama: {"n": len(k), "hasil": ringkas(posisi_semua(k, kb, KONFIG_KBF_SAJA), acuan=NAMA_KBF_FUZZY)}
                for nama, k in kelompok.items()}
    asli = fuzzy.MINAT
    kepekaan = {}
    # Seed independen: batas dipilih pada kelompok umum di atas, lalu diperiksa
    # pada persona yang tidak dipakai untuk memilih.
    acak_lain = random.Random(seed + 50)
    umum_lain = [(p["id"], persona(p, kb, acak_lain, sigma, semua_skill)) for p in kb.profesi for _ in range(n_persona)]
    try:
        for abc in ((0.4, 0.6, 0.8), (0.5, 0.7, 0.9), (0.6, 0.8, 1.0)):
            fuzzy.MINAT = fuzzy.VARIABEL["minat"] = replace(asli, a=abc[0], b=abc[1], c=abc[2])
            kepekaan[" / ".join(d(x, 1) for x in abc)] = {
                "pilih": metrik([posisi_profesi(pr, pid, kb, Konfigurasi()) for pid, pr in kelompok["umum"]]),
                "uji": metrik([posisi_profesi(pr, pid, kb, Konfigurasi()) for pid, pr in umum_lain])}
    finally:
        fuzzy.MINAT = fuzzy.VARIABEL["minat"] = asli
    return {"kelompok": hasil, "kbf_saja": kbf_saja, "kepekaan_minat": kepekaan,
            "himpunan": {k: {"nama": v.nama, "satuan": v.satuan, "titik": (v.a, v.b, v.c), "label": v.label}
                         for k, v in fuzzy.VARIABEL.items()}}


# ── Validasi label skor ─────────────────────────────────────────────────────
AMBANG_LAMA = (("Sangat Cocok", 0.75), ("Cocok", 0.60), ("Cukup Cocok", 0.45), ("Kurang Cocok", 0.0))
# Arti peluang tiap label untuk kalibrasi isotonik, memakai skala peluang IPCC AR6
# (2023): "likely" >= 66%, "about as likely as not" >= 33%.
KRITERIA_LABEL = (("Sangat Cocok", "tepat", 0.66, "peluang profesinya tepat ≥ 66%"),
                  ("Cocok", "tepat", 0.33, "peluang profesinya tepat ≥ 33%"),
                  ("Cukup Cocok", "sebidang", 0.66, "peluang bidangnya tepat ≥ 66%"))


def _isotonik(titik: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Regresi isotonik (pool adjacent violators) pada (skor, 0/1) yang sudah
    diurutkan menurut skor. Hasil: (skor awal blok, peluang blok), tidak turun."""
    blok: list[list[float]] = []   # [jumlah, banyak, skor awal]
    for x, y in titik:
        blok.append([y, 1, x])
        while len(blok) > 1 and blok[-2][0] / blok[-2][1] > blok[-1][0] / blok[-1][1]:
            jml, n, _ = blok.pop()
            blok[-1][0] += jml
            blok[-1][1] += n
    return [(b[2], b[0] / b[1]) for b in blok]


def _ambang_isotonik(kartu: list[dict], kunci: str, target: float) -> float | None:
    """Skor terkecil yang peluang terkalibrasinya mencapai target."""
    for x, peluang in _isotonik(sorted((k["skor"], float(k[kunci])) for k in kartu)):
        if peluang >= target:
            return x
    return None


def uji_label(kb: BasisPengetahuan, n_persona: int, seed: int, sigma: float, ulang: int = 300) -> dict:
    """Apakah label skor bermakna? Lima kartu teratas tiap persona (tiga kelompok
    A.10) diberi label, lalu dihitung porsi kartu yang profesinya memang profesi
    asal persona ("tepat") dan yang bidang utamanya sama ("sebidang"). Ambang
    juga diturunkan langsung dari data dengan kalibrasi isotonik, sebagai
    pemeriksaan silang terhadap ambang hedge Zadeh."""
    semua_skill = [s["id"] for s in kb.skill]
    acak = random.Random(seed + 9)
    awal = [p for p in kb.profesi if p["pengalaman_min_tahun"] <= 1]
    persona_ = ([(p["id"], persona(p, kb, acak, sigma, semua_skill)) for p in kb.profesi for _ in range(n_persona)]
                + [(p["id"], persona(p, kb, acak, sigma, semua_skill, n_skill=acak.choice((2, 3, 4))))
                   for p in kb.profesi for _ in range(n_persona)]
                + [(p["id"], persona(p, kb, acak, sigma, semua_skill, pengalaman=0)) for p in awal for _ in range(n_persona)])
    utama = {p["id"]: max(p["bidang"], key=p["bidang"].get) for p in kb.profesi}
    per_persona = []
    for pid, pr in persona_:
        atas = peringkat(pr, kb, Konfigurasi())[0][:5]
        per_persona.append([{"skor": b["skor"], "tepat": b["profesi_id"] == pid, "peringkat": b["peringkat"],
                             "sebidang": utama[b["profesi_id"]] == utama[pid]} for b in atas])
    kartu = [k for ks in per_persona for k in ks]
    n_atas = len(per_persona)

    def ringkas_label(ambang: tuple) -> dict:
        out = {}
        for nama, _ in ambang:
            x = [k for k in kartu if fuzzy.label_skor(k["skor"], ambang) == nama]
            out[nama] = {"kartu": len(x) / len(kartu), "peringkat1": sum(k["peringkat"] == 1 for k in x) / n_atas,
                         "tepat": sum(k["tepat"] for k in x) / len(x) if x else None,
                         "sebidang": sum(k["sebidang"] for k in x) / len(x) if x else None}
        return out

    rng = random.Random(seed)
    kalibrasi = {}
    for nama, kunci, target, arti in KRITERIA_LABEL:
        boot = []
        for _ in range(ulang):
            contoh = [k for ks in (rng.choice(per_persona) for _ in per_persona) for k in ks]
            a = _ambang_isotonik(contoh, kunci, target)
            if a is not None:
                boot.append(a)
        boot.sort()
        kalibrasi[nama] = {"arti": arti, "ambang": _ambang_isotonik(kartu, kunci, target),
                           "ci": (boot[int(0.025 * len(boot))], boot[int(0.975 * len(boot)) - 1]),
                           "hedge": dict(fuzzy.LABEL_SKOR)[nama]}
    keandalan = []
    for i in range(10):
        x = [k for k in kartu if i / 10 <= k["skor"] < (i + 1) / 10 or (i == 9 and k["skor"] == 1.0)]
        if x:
            keandalan.append({"rentang": (i / 10, (i + 1) / 10), "n": len(x),
                              "tepat": sum(k["tepat"] for k in x) / len(x),
                              "sebidang": sum(k["sebidang"] for k in x) / len(x)})
    return {"n_persona": n_atas, "n_kartu": len(kartu), "lama": ringkas_label(AMBANG_LAMA),
            "baru": ringkas_label(fuzzy.LABEL_SKOR), "kalibrasi": kalibrasi, "keandalan": keandalan}


def bagian_label(lb: dict) -> list[str]:
    L = ["### A.12 Validasi label skor", "",
         "Label di antarmuka membaca skor akhir sebagai derajat keanggotaan profesi pada himpunan fuzzy COCOK, "
         "dengan linguistic hedge Zadeh dan titik silang 0,5: **Sangat Cocok** bila COCOK² ≥ 0,5 (skor ≥ 0,71), "
         "**Cocok** bila COCOK ≥ 0,5, **Cukup Cocok** bila √COCOK ≥ 0,5 (skor ≥ 0,25), selebihnya **Kurang Cocok**. "
         f"Diuji pada lima kartu teratas {lb['n_persona']} persona (tiga kelompok A.10, {lb['n_kartu']} kartu). "
         "*Tepat* = profesi kartu adalah profesi asal persona; *sebidang* = bidang utamanya sama. Karena tiap persona "
         "hanya punya satu profesi asal, porsi *tepat* adalah batas bawah relevansi.", ""]
    for judul, kunci in (("Ambang sebelumnya (0,75 / 0,60 / 0,45)", "lama"), ("Ambang hedge Zadeh (0,71 / 0,50 / 0,25), dipakai aplikasi", "baru")):
        L += [f"{judul}:", "", "| Label | Porsi kartu | Peringkat 1 berlabel ini | Tepat | Sebidang |",
              "|---|---:|---:|---:|---:|"]
        for nama, v in lb[kunci].items():
            L.append(f"| {nama} | {pct(v['kartu'])} | {pct(v['peringkat1'])} | "
                     f"{pct(v['tepat']) if v['tepat'] is not None else '–'} | {pct(v['sebidang']) if v['sebidang'] is not None else '–'} |")
        L.append("")
    L += ["Pemeriksaan silang: ambang yang diturunkan langsung dari data dengan kalibrasi isotonik (tanpa teori hedge), "
          "selang kepercayaan 95% dari bootstrap per persona. Arti peluang mengikuti skala IPCC AR6 (2023).", "",
          "| Label | Arti | Ambang dari data (95% CI) | Ambang hedge |", "|---|---|---:|---:|"]
    for nama, v in lb["kalibrasi"].items():
        L.append(f"| {nama} | {v['arti']} | {d(v['ambang'], 2)} ({d(v['ci'][0], 2)}–{d(v['ci'][1], 2)}) | {d(v['hedge'], 2)} |")
    L += ["", "Keandalan per rentang skor:", "", "| Skor | n kartu | Tepat | Sebidang |", "|---|---:|---:|---:|",
          *[f"| {d(r['rentang'][0], 1)}–{d(r['rentang'][1], 1)} | {r['n']} | {pct(r['tepat'])} | {pct(r['sebidang'])} |"
            for r in lb["keandalan"]], ""]
    return L


# ── Persona semi-nyata: keahlian dari lowongan nyata ───────────────────────
NAMA_SISI_SKILL = "Sisi skill saja: CBF + kNN lowongan (α = 0,0)"
NAMA_CBF_SAJA = "CBF saja (α = 0,0, tanpa kNN lowongan)"
KONFIG_SEMI = {NAMA_BAWAAN: Konfigurasi(), NAMA_KUERI_TEGAS: Konfigurasi(metode_kbf="tegas"),
               NAMA_KBF_BOBOT: Konfigurasi(metode_kbf="bobot"), NAMA_KBF_FUZZY: Konfigurasi(alpha=1.0),
               NAMA_KBF_SAJA_BOBOT: Konfigurasi(alpha=1.0, metode_kbf="bobot"),
               NAMA_SISI_SKILL: Konfigurasi(alpha=0.0), NAMA_CBF_SAJA: Konfigurasi(alpha=0.0, beta_lowongan=0.0)}


def uji_semi_nyata(kb: BasisPengetahuan, n_per_profesi: int, seed: int, sigma: float, lipatan: int = 5) -> dict | None:
    """Persona yang keahliannya diambil dari satu lowongan nyata (data/kb/kasus_lowongan.json,
    Djinni dan LinkedIn 2023), bukan dari daftar skill profesi di basis pengetahuan. Minat,
    minat bidang, pengalaman, dan gaji tetap dibangkitkan seperti persona biasa (belum ada
    data nyata yang memuat semuanya). Komponen kNN lowongan memakai indeks dari lipatan LAIN
    (validasi silang 5-lipat berstrata), sehingga lowongan uji tidak pernah menjadi
    tetangganya sendiri."""
    if not BERKAS_KASUS_LOWONGAN.exists():
        return None
    semua = kasus_dari_berkas(json.loads(BERKAS_KASUS_LOWONGAN.read_text(encoding="utf-8")))
    lip = _lipatan([c.profesi_id for c in semua], lipatan, seed)
    indeks = [IndeksKasus([c for c, l in zip(semua, lip) if l != f]) for f in range(lipatan)]
    acak = random.Random(seed + 13)
    semua_skill = [s["id"] for s in kb.skill]
    per_profesi: dict[str, list[int]] = {}
    for i, c in enumerate(semua):
        per_profesi.setdefault(c.profesi_id, []).append(i)
    pilih = []
    for pid in sorted(per_profesi):
        idx = per_profesi[pid][:]
        acak.shuffle(idx)
        pilih += idx[:n_per_profesi]
    kasus = []
    for i in pilih:
        c = semua[i]
        pr = replace(persona(kb.cari_profesi(c.profesi_id), kb, acak, sigma, semua_skill), skill=dict(c.skill))
        kasus.append((c.profesi_id, pr, indeks[lip[i]]))
    posisi = {}
    for nama, k in KONFIG_SEMI.items():
        posisi[nama] = []
        for pid, pr, idx in kasus:
            urut, _ = peringkat(pr, kb, k, lowongan=idx)
            posisi[nama].append(next((b["peringkat"] for b in urut if b["profesi_id"] == pid), None))
    return {"n": len(kasus), "n_profesi": len(per_profesi), "n_skill_median": statistics.median(len(pr.skill) for _, pr, _ in kasus),
            "hasil": ringkas(posisi, acuan=NAMA_BAWAAN)}


def bagian_semi_nyata(sn: dict | None) -> list[str]:
    L = ["### A.13 Persona semi-nyata: keahlian dari lowongan nyata", ""]
    if sn is None:
        return L + ["Berkas kasus lowongan belum dibangun; bagian ini dilewati.", ""]
    return L + [
        f"Persona pada A.1–A.12 mengambil keahlian dari daftar skill profesi di basis pengetahuan, sehingga sisi skill "
        f"hampir pasti benar (CBF saja di atas 90%). Di sini keahlian tiap persona diambil dari **satu lowongan nyata** "
        f"berlabel profesi (Djinni dan LinkedIn 2023; {sn['n']} persona, {sn['n_profesi']} profesi, median "
        f"{d(sn['n_skill_median'], 0)} keahlian), sedangkan minat, minat bidang, pengalaman, dan gaji tetap dibangkitkan "
        "seperti persona biasa. kNN lowongan memakai indeks dari lipatan lain (validasi silang 5-lipat), jadi lowongan uji "
        "tidak menjadi tetangganya sendiri. Uji berpasangan terhadap hibrida bawaan.", "",
        *tabel_ci(sn["hasil"], 1), ""]


# ── Contoh perhitungan untuk naskah ─────────────────────────────────────────
# Satu responden rekaan yang masukannya ditulis lengkap di naskah, supaya pembaca
# bisa menghitung ulang skornya dengan tangan.
CONTOH = dict(
    # Hasil skor_riasec dari jawaban R 3-2-3, I 5-5-4, A 4-3-3, S 2-2-3, E 2-2-3, C 4-5-4 (kode ICA).
    riasec={"R": 0.4167, "I": 0.9167, "A": 0.5833, "S": 0.3333, "E": 0.3333, "C": 0.8333},
    bidang={"DATA": 1.0, "AI": 0.75, "BISNIS": 0.75, "WEB": 0.25, "MOBILE": 0.25, "INFRA": 0.25,
            "JARINGAN": 0.0, "KEAMANAN": 0.25, "DESAIN": 0.25, "MANAJEMEN": 0.5, "PEMASARAN": 0.25,
            "GIM": 0.0, "PERANGKAT": 0.0, "KUALITAS": 0.25, "DOKUMENTASI": 0.25, "WEB3": 0.0},
    skill={"SK015": 3, "SK001": 3, "SK068": 2, "SK095": 3, "SK064": 2, "SK137": 2,
           "SK187": 2, "SK186": 2, "SK138": 2, "SK134": 1},
    pengalaman=0.5, rank_pendidikan=4, domisili="Surabaya", bersedia_relokasi=True,
    ekspektasi_gaji=7_000_000, punya_tanggungan=False,
)


def contoh_perhitungan(kb: BasisPengetahuan) -> dict:
    pr = ProfilPengguna(**CONTOH)
    semua, tersaring = peringkat(pr, kb, Konfigurasi())
    nama = kb.nama_skill()
    atas = []
    for b in semua[:5]:
        p = kb.cari_profesi(b["profesi_id"])
        atas.append({"nama": b["nama"], "kbf": b["kbf"]["skor"], "cbf": b["cbf"]["skor"], "skor": b["skor"],
                     "label": fuzzy.label_skor(b["skor"]),
                     "komponen": b["kbf"]["komponen"], "fuzzy": b["kbf"].get("fuzzy"),
                     "kosinus": b["cbf"]["kosinus"], "cakupan": b["cbf"]["cakupan"],
                     "gaji_min": p["gaji_min"], "gaji_maks": p["gaji_maks"],
                     "pengalaman_min": p["pengalaman_min_tahun"],
                     "n_skill_profesi": sum(1 for r in kb.skill_profesi(p["id"]) if r["bobot"] > 0),
                     "n_skill_dimiliki": sum(1 for r in kb.skill_profesi(p["id"]) if r["bobot"] > 0 and r["skill_id"] in pr.skill)})
    return {"masukan": {**CONTOH, "skill_nama": [nama[s] for s in CONTOH["skill"]]},
            "n_lolos": len(semua), "n_tersaring": len(tersaring), "teratas": atas}


# Jawaban rekaan untuk tabel penerjemahan jawaban -> predikat kueri (A.11).
CONTOH_TERJEMAHAN = (
    ("Ekspektasi gaji 7 juta", dict(ekspektasi_gaji=7_000_000), "gaji"),
    ("Ekspektasi gaji 13 juta", dict(ekspektasi_gaji=13_000_000), "gaji"),
    ("Ekspektasi gaji 20 juta", dict(ekspektasi_gaji=20_000_000), "gaji"),
    ("Pengalaman 0 tahun", dict(pengalaman=0), "pengalaman"),
    ("Pengalaman 2 tahun", dict(pengalaman=2), "pengalaman"),
    ("Pengalaman 5 tahun", dict(pengalaman=5), "pengalaman"),
)


def contoh_fuzzy(kb: BasisPengetahuan) -> dict:
    """Responden contoh (CONTOH) dihitung dengan tiga metode KBF, supaya naskah
    bisa menunjukkan langkah fuzzy Tahani dengan tangan dan membandingkannya
    dengan kueri tegas dan pembobotan pada orang yang sama."""
    pr = ProfilPengguna(**CONTOH)
    konfig = {"fuzzy": Konfigurasi(), "tegas": Konfigurasi(metode_kbf="tegas"), "bobot": Konfigurasi(metode_kbf="bobot")}
    hasil = {m: peringkat(pr, kb, k)[0] for m, k in konfig.items()}
    per_id = {m: {b["profesi_id"]: b for b in baris} for m, baris in hasil.items()}
    # Lima teratas versi fuzzy, ditambah profesi berminat tertinggi yang tertahan
    # syarat lain (derajat penentu < 0,5), untuk menunjukkan peran operator minimum.
    pilih = [b["profesi_id"] for b in hasil["fuzzy"][:5]]
    tertahan = sorted((b for b in hasil["fuzzy"] if b["profesi_id"] not in pilih
                       and b["kbf"]["fuzzy"]["penentu"] != "minat"
                       and b["kbf"]["fuzzy"]["derajat"][b["kbf"]["fuzzy"]["penentu"]] < 0.5),
                      key=lambda b: -b["kbf"]["fuzzy"]["derajat"]["minat"])
    pilih += [b["profesi_id"] for b in tertahan[:1]]
    baris = []
    for pid in pilih:
        f, t, w = per_id["fuzzy"][pid], per_id["tegas"][pid], per_id["bobot"][pid]
        baris.append({"nama": f["nama"], "fuzzy": f["kbf"]["fuzzy"], "kbf": f["kbf"]["skor"],
                      "kbf_tegas": t["kbf"]["skor"], "kbf_bobot": w["kbf"]["skor"], "bobot": w["kbf"]["bobot"],
                      "komponen": w["kbf"]["komponen"], "skill": f["skor_skill"],
                      "skor": {m: per_id[m][pid]["skor"] for m in konfig},
                      "peringkat": {m: per_id[m][pid]["peringkat"] for m in konfig}})
    kosong = dict(riasec=CONTOH["riasec"], rank_pendidikan=4, domisili="Jakarta", bersedia_relokasi=True,
                  ekspektasi_gaji=0, punya_tanggungan=False, skill={}, bidang=None, pengalaman=None)
    terjemahan = []
    for label, ubah, kunci in CONTOH_TERJEMAHAN:
        p = next((p for p in fuzzy.susun_kueri(ProfilPengguna(**(kosong | ubah))) if p.kunci == kunci), None)
        terjemahan.append({"jawaban": label, "predikat": p.teks() if p else None})
    return {"kueri": baris[0]["fuzzy"]["kueri"], "baris": baris, "terjemahan": terjemahan,
            "lima": {m: [b["nama"] for b in hasil[m][:5]] for m in konfig}, "alpha": Konfigurasi().alpha}


# ── C. Lowongan nyata ───────────────────────────────────────────────────────
def uji_lowongan(kb: BasisPengetahuan, berkas: Path) -> dict | None:
    """Kasus uji dari lowongan LinkedIn mentah (lihat app/lowongan.py). Lowongan
    tidak memuat minat atau kepribadian, sehingga yang diuji adalah sisi keahlian
    (CBF) dan baselinenya."""
    if not berkas.exists():
        return None
    data = baca_lowongan(berkas, kb)
    kasus = [(d["profesi_id"], ProfilPengguna(
        riasec={t: 0.5 for t in RIASEC}, rank_pendidikan=6,
        domisili="Jakarta", bersedia_relokasi=True, ekspektasi_gaji=0, punya_tanggungan=False,
        skill={s: 2 for s in d["skill"]})) for d in data]

    # Variasi basis pengetahuan: hanya relasi keahlian yang berasal dari data
    # lowongan, tanpa 591 relasi hasil kurasi penulis.
    tanpa_kurasi = BasisPengetahuan({**kb.mentah, "profesi_skill": {
        pid: [r for r in rel if r["sumber"] == "lowongan"] for pid, rel in kb.mentah["profesi_skill"].items()}})

    posisi = posisi_semua(kasus, kb, {
        "CBF gabungan (bawaan)": Konfigurasi(alpha=0.0, beta_lowongan=0.0),
        "CBF cosine murni": Konfigurasi(alpha=0.0, beta_lowongan=0.0, ukuran_cbf="kosinus"),
        NAMA_JACCARD: "jaccard",
    })
    posisi["CBF gabungan, tanpa relasi kurasi"] = [
        posisi_profesi(pr, pid, tanpa_kurasi, Konfigurasi(alpha=0.0, beta_lowongan=0.0)) for pid, pr in kasus]
    # Baseline popularitas: selalu merekomendasikan profesi dengan lowongan
    # terbanyak di data (leave-one-out, jadi lowongan yang diuji tidak ikut dihitung).
    frek = Counter(pid for pid, _ in kasus)
    semua_id = [p["id"] for p in kb.profesi]
    pop = []
    for pid, _ in kasus:
        f = frek.copy(); f[pid] -= 1
        urut = sorted(semua_id, key=lambda x: (-f[x], x))
        pop.append(urut.index(pid) + 1)
    posisi["Baseline: profesi terpopuler"] = pop

    hasil = ringkas(posisi, acuan="CBF gabungan (bawaan)", k_uji=3)
    hasil[NAMA_ACAK] = metrik_acak([len(kb.profesi)] * len(kasus))
    per_profesi = {}
    for pid in sorted(frek):
        pos = [r for (t, _), r in zip(kasus, posisi["CBF gabungan (bawaan)"]) if t == pid]
        per_profesi[pid] = {"nama": kb.cari_profesi(pid)["nama"], **metrik_ci(pos), "n": len(pos)}
    # Matriks kebingungan peringkat pertama, untuk melihat profesi yang saling tertukar.
    tertukar = Counter()
    for pid, pr in kasus:
        atas = peringkat(pr, kb, Konfigurasi(alpha=0.0, beta_lowongan=0.0))[0][0]["profesi_id"]
        if atas != pid:
            tertukar[(pid, atas)] += 1
    return {"n": len(kasus), "n_skill_median": statistics.median(len(d["skill"]) for d in data),
            "hasil": hasil, "per_profesi": per_profesi,
            "tertukar": [(kb.cari_profesi(a)["nama"], kb.cari_profesi(b)["nama"], n) for (a, b), n in tertukar.most_common(6)]}


# ── kNN: collaborative filtering berbasis tetangga ─────────────────────────
GRID_W = [i / 10 for i in range(11)]
GRID_K = [5, 10, 20, 40]


def _lipatan(label: list[str], n: int, seed: int) -> list[int]:
    """Nomor lipatan per kasus, berstrata per profesi supaya tiap lipatan
    memuat proporsi profesi yang sama."""
    acak = random.Random(seed)
    per: dict[str, list[int]] = {}
    for i, pid in enumerate(label):
        per.setdefault(pid, []).append(i)
    lip = [0] * len(label)
    geser = 0
    for pid in sorted(per):
        idx = per[pid]
        acak.shuffle(idx)
        for j, i in enumerate(idx):
            lip[i] = (j + geser) % n
        geser += len(idx)
    return lip


def _urut_tetangga(pr: ProfilPengguna, latih: list[Kasus], bobot_idf: dict[str, float]) -> list[tuple[float, str]]:
    u = _vektor(pr.skill, bobot_idf)
    s = sorted(((kemiripan(pr, c, bobot_idf, u), i) for i, c in enumerate(latih)), key=lambda x: (-x[0], x[1]))
    return [(v, latih[i].profesi_id) for v, i in s[: max(GRID_K)] if v > 0]


def _skor_dari_tetangga(dekat: list[tuple[float, str]], k: int) -> dict[str, float]:
    suara: dict[str, float] = {}
    for v, pid in dekat[:k]:
        suara[pid] = suara.get(pid, 0.0) + v
    puncak = max(suara.values(), default=0.0)
    return {pid: v / puncak for pid, v in suara.items()} if puncak else {}


def _posisi_campur(target: str, cbf: dict[str, float], knn: dict[str, float], w: float) -> int:
    urut = sorted(cbf, key=lambda pid: (-((1 - w) * cbf[pid] + w * knn.get(pid, 0.0)), -cbf[pid], pid))
    return urut.index(target) + 1


def _mrr(pos: list[int]) -> float:
    return sum(1 / r for r in pos) / len(pos)


def uji_knn_lowongan(kb: BasisPengetahuan, berkas: Path, lipatan: int = 5, seed: int = 42) -> dict | None:
    """Validasi silang k-lipat pada lowongan nyata: CBF saja, kNN saja, dan
    CBF + kNN dengan bobot campuran w dan banyak tetangga k DIPELAJARI dari
    data latih tiap lipatan (validasi dalam 80/20), bukan ditentukan.

    Lowongan uji tidak pernah menjadi tetangganya sendiri dan tidak ikut
    menghitung IDF. Kasus latih hanya skill (lowongan tidak memuat minat), jadi
    yang diuji di sini sisi keahlian kNN."""
    if not berkas.exists():
        return None
    data = baca_lowongan(berkas, kb)
    profil = [ProfilPengguna(riasec={t: 0.5 for t in RIASEC}, rank_pendidikan=6, domisili="Jakarta",
                             bersedia_relokasi=True, ekspektasi_gaji=0, punya_tanggungan=False,
                             skill={s: 2 for s in x["skill"]}) for x in data]
    label = [x["profesi_id"] for x in data]
    kasus = [Kasus(pid, pr.skill) for pid, pr in zip(label, profil)]
    # Skor CBF tidak bergantung pada lipatan: dihitung sekali per lowongan.
    cbf = [{b["profesi_id"]: b["cbf"]["skor"] for b in peringkat(pr, kb, Konfigurasi(alpha=0.0, beta_lowongan=0.0))[0]} for pr in profil]
    lip = _lipatan(label, lipatan, seed)

    # "CBF, 8 profesi" adalah pembanding yang adil untuk kNN: tetangga kNN hanya
    # berasal dari profesi yang ada di data, jadi kNN otomatis memilih di antara
    # profesi itu saja. Tanpa pembanding ini, keunggulan kNN sebagian hanya
    # karena ruang pilihannya lebih sempit.
    posisi = {"CBF saja": [0] * len(data), "CBF, dibatasi profesi di data": [0] * len(data),
              "kNN saja": [0] * len(data), "CBF + kNN (w, k dipelajari)": [0] * len(data)}
    pilihan = []
    for f in range(lipatan):
        latih = [i for i in range(len(data)) if lip[i] != f]
        uji = [i for i in range(len(data)) if lip[i] == f]
        # Validasi dalam: sebagian data latih menyisihkan 20% untuk memilih w dan k.
        dalam = _lipatan([label[i] for i in latih], 5, seed + f)
        l2 = [latih[j] for j in range(len(latih)) if dalam[j] != 0]
        val = [latih[j] for j in range(len(latih)) if dalam[j] == 0]
        b2 = idf([kasus[i] for i in l2])
        dekat_val = {i: _urut_tetangga(profil[i], [kasus[j] for j in l2], b2) for i in val}
        terbaik = max(((w, k) for w in GRID_W for k in GRID_K),
                      key=lambda wk: (_mrr([_posisi_campur(label[i], cbf[i], _skor_dari_tetangga(dekat_val[i], wk[1]), wk[0])
                                            for i in val]), -wk[0]))
        w, k = terbaik
        pilihan.append({"lipatan": f + 1, "w": w, "k": k})

        b = idf([kasus[i] for i in latih])
        ada = {label[i] for i in latih}
        for i in uji:
            knn = _skor_dari_tetangga(_urut_tetangga(profil[i], [kasus[j] for j in latih], b), k)
            posisi["CBF saja"][i] = _posisi_campur(label[i], cbf[i], knn, 0.0)
            posisi["CBF, dibatasi profesi di data"][i] = _posisi_campur(
                label[i], {pid: v for pid, v in cbf[i].items() if pid in ada}, knn, 0.0)
            posisi["kNN saja"][i] = _posisi_campur(label[i], cbf[i], knn, 1.0)
            posisi["CBF + kNN (w, k dipelajari)"][i] = _posisi_campur(label[i], cbf[i], knn, w)

    return {"n": len(data), "n_profesi": len(set(label)), "lipatan": lipatan, "pilihan": pilihan,
            "hasil": ringkas(posisi, acuan="CBF, dibatasi profesi di data", k_uji=3)}


GRID_BETA = GRID_W


def _profil_skill(skill: list[str]) -> ProfilPengguna:
    return ProfilPengguna(riasec={t: 0.5 for t in RIASEC}, rank_pendidikan=6, domisili="Jakarta",
                          bersedia_relokasi=True, ekspektasi_gaji=0, punya_tanggungan=False,
                          skill={s: 2 for s in skill})


def _skor_cbf(kb: BasisPengetahuan, skill: list[str]) -> dict[str, float]:
    return {b["profesi_id"]: b["cbf"]["skor"]
            for b in peringkat(_profil_skill(skill), kb, Konfigurasi(alpha=0.0, beta_lowongan=0.0), lowongan=None)[0]}


def _dekat(indeks: IndeksKasus, skill: list[str]) -> list[tuple[float, str]]:
    return [(v, c.profesi_id) for v, c in indeks.tetangga({s: 2 for s in skill}, max(GRID_K))]


def uji_lowongan_publik(kb: BasisPengetahuan, lipatan: int = 5, seed: int = 42,
                        berkas_linkedin: Path | None = None) -> dict | None:
    """kNN lowongan di sisi skill, pada 35 profesi.

    (1) Validasi silang k-lipat berstrata pada kasus lowongan publik
        (data/kb/kasus_lowongan.json): tiap lipatan memilih beta dan k dari
        data latihnya sendiri (validasi dalam 80/20, MRR tertinggi), lalu
        lowongan uji dicarikan tetangga di antara lowongan LATIH saja.
    (2) Uji eksternal dengan konfigurasi bawaan aplikasi (beta, k tetap) dan
        SELURUH kasus lowongan sebagai tetangga: Jobstreet Malaysia 2025 dan
        lowongan LinkedIn Indonesia 2026 (bagian C), yang tidak pernah menjadi
        kasus kNN.
    Semua peringkat dihitung di antara 35 profesi. Karena kasusnya mencakup ke-35
    profesi, pembandingnya CBF penuh, tanpa pembatasan seperti di C.2."""
    if not BERKAS_KASUS_LOWONGAN.exists():
        return None
    data = json.loads(BERKAS_KASUS_LOWONGAN.read_text(encoding="utf-8"))
    kasus = kasus_dari_berkas(data)
    skill = [x["skill"] for x in data["kasus"]]
    label = [k.profesi_id for k in kasus]
    cbf = [_skor_cbf(kb, s) for s in skill]
    lip = _lipatan(label, lipatan, seed)
    bawaan = Konfigurasi()
    nama = {"cbf": "CBF saja", "knn": "kNN lowongan saja",
            "pelajari": "CBF + kNN lowongan (β, k dipelajari per lipatan)",
            "bawaan": f"CBF + kNN lowongan (bawaan: β = {d(bawaan.beta_lowongan, 1)}, k = {bawaan.k_lowongan})"}
    posisi = {n: [0] * len(kasus) for n in nama.values()}
    pilihan = []
    for f in range(lipatan):
        latih = [i for i in range(len(kasus)) if lip[i] != f]
        uji = [i for i in range(len(kasus)) if lip[i] == f]
        dalam = _lipatan([label[i] for i in latih], 5, seed + f)
        l2 = [latih[j] for j in range(len(latih)) if dalam[j] != 0]
        val = [latih[j] for j in range(len(latih)) if dalam[j] == 0]
        indeks2 = IndeksKasus([kasus[i] for i in l2])
        dekat_val = {i: _dekat(indeks2, skill[i]) for i in val}
        beta, k = max(((b, k) for b in GRID_BETA for k in GRID_K),
                      key=lambda bk: (_mrr([_posisi_campur(label[i], cbf[i], _skor_dari_tetangga(dekat_val[i], bk[1]), bk[0])
                                            for i in val]), -bk[0]))
        pilihan.append({"lipatan": f + 1, "beta": beta, "k": k})
        indeks = IndeksKasus([kasus[i] for i in latih])
        for i in uji:
            dekat = _dekat(indeks, skill[i])
            pakai = _skor_dari_tetangga(dekat, k)
            tetap = _skor_dari_tetangga(dekat, bawaan.k_lowongan)
            posisi[nama["cbf"]][i] = _posisi_campur(label[i], cbf[i], pakai, 0.0)
            posisi[nama["knn"]][i] = _posisi_campur(label[i], cbf[i], tetap, 1.0)
            posisi[nama["pelajari"]][i] = _posisi_campur(label[i], cbf[i], pakai, beta)
            posisi[nama["bawaan"]][i] = _posisi_campur(label[i], cbf[i], tetap, bawaan.beta_lowongan)

    per_profesi = {}
    for p in kb.profesi:
        idx = [i for i, t in enumerate(label) if t == p["id"]]
        per_profesi[p["id"]] = {"nama": p["nama"], "n": len(idx),
                                **{k_: metrik([posisi[nama[k_]][i] for i in idx]) for k_ in ("cbf", "bawaan")}}

    indeks_penuh = IndeksKasus(kasus)

    def eksternal(daftar: list[tuple[str, list[str]]]) -> dict:
        pos = {nama["cbf"]: [], nama["knn"]: [], nama["bawaan"]: []}
        for pid, sk in daftar:
            c = _skor_cbf(kb, sk)
            kn = _skor_dari_tetangga(_dekat(indeks_penuh, sk), bawaan.k_lowongan)
            pos[nama["cbf"]].append(_posisi_campur(pid, c, kn, 0.0))
            pos[nama["knn"]].append(_posisi_campur(pid, c, kn, 1.0))
            pos[nama["bawaan"]].append(_posisi_campur(pid, c, kn, bawaan.beta_lowongan))
        return {"n": len(daftar), "hasil": ringkas(pos, acuan=nama["cbf"], k_uji=1)}

    luar = {}
    if BERKAS_UJI_JOBSTREET.exists():
        js = json.loads(BERKAS_UJI_JOBSTREET.read_text(encoding="utf-8"))["kasus"]
        luar["Jobstreet Malaysia 2025"] = eksternal([(x["profesi_id"], x["skill"]) for x in js])
    if berkas_linkedin and berkas_linkedin.exists():
        luar["LinkedIn Indonesia 2026 (8 profesi data/AI)"] = eksternal(
            [(x["profesi_id"], x["skill"]) for x in baca_lowongan(berkas_linkedin, kb)])

    return {"n": len(kasus), "n_profesi": len(set(label)), "lipatan": lipatan, "pilihan": pilihan,
            "meta": data["meta"], "hasil": ringkas(posisi, acuan=nama["cbf"], k_uji=1),
            "per_profesi": per_profesi, "eksternal": luar}


def ribuan(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def bagian_lowongan_publik(lp: dict | None) -> list[str]:
    L = ["### C.3 kNN lowongan pada 35 profesi", ""]
    if not lp:
        return L + ["Berkas data/kb/kasus_lowongan.json belum ada (jalankan scripts/olah_lowongan_publik.py); "
                    "bagian ini dilewati.", ""]
    m = lp["meta"]
    rata_b = statistics.mean(x["beta"] for x in lp["pilihan"])
    L += [f"Kasus: {lp['n']} lowongan publik berlabel ({lp['n_profesi']} profesi, paling banyak "
          f"{m['per_profesi_maks']} per profesi), diambil dari {ribuan(sum(m['terpetakan'].values()))} lowongan Djinni "
          "(2020–2023) dan LinkedIn (2023) yang judulnya terpetakan ke profesi dan menyebut ≥ 3 skill "
          "(scripts/olah_lowongan_publik.py). Skill lowongan menjadi profil, profesi dari judul menjadi jawaban benar, "
          "peringkat di antara 35 profesi. Uji McNemar pada Hit@1 dan Wilcoxon pada reciprocal rank terhadap CBF saja.", "",
          f"Validasi silang {lp['lipatan']}-lipat berstrata. β (porsi kNN di sisi skill) dan k dipelajari dari data latih "
          "tiap lipatan; lowongan uji tidak pernah menjadi tetangga dan tidak ikut menghitung IDF.", "",
          *tabel_ci(lp["hasil"], 1), "",
          "| Lipatan | β terpilih | k terpilih |", "|---:|---:|---:|",
          *[f"| {x['lipatan']} | {d(x['beta'], 1)} | {x['k']} |" for x in lp["pilihan"]], "",
          f"Rata-rata β terpilih {d(rata_b, 2)}; aplikasi memakai nilai bawaan yang tertulis di baris tabel.", "",
          "#### Uji eksternal (konfigurasi bawaan, seluruh kasus lowongan sebagai tetangga)", ""]
    for nama_uji, v in lp["eksternal"].items():
        L += [f"{nama_uji}, {v['n']} lowongan:", "", *tabel_ci(v["hasil"], 1), ""]
    L += ["#### Hit@1 per profesi (validasi silang)", "",
          "| Profesi | n | CBF saja | CBF + kNN lowongan (bawaan) |", "|---|---:|---:|---:|",
          *[f"| {v['nama']} | {v['n']} | {pct(v['cbf']['hit@1'])} | {pct(v['bawaan']['hit@1'])} |"
            for v in lp["per_profesi"].values()], ""]
    return L


FOLDER_PUBLIK = Path.home() / "Downloads" / "dataset_lowongan_publik"


def _p_proporsi(a: int, n1: int, b: int, n2: int) -> float:
    """Uji z dua proporsi, satu sisi (proporsi pertama lebih besar)."""
    if not n1 or not n2:
        return 1.0
    p = (a + b) / (n1 + n2)
    if p in (0.0, 1.0):
        return 1.0
    z = (a / n1 - b / n2) / math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    return 0.5 * math.erfc(z / math.sqrt(2))


def _bh(nilai_p: list[float]) -> list[float]:
    """Koreksi Benjamini-Hochberg (nilai q), urutan sama dengan masukan."""
    m = len(nilai_p)
    urut = sorted(range(m), key=lambda i: nilai_p[i])
    q, terkecil = [0.0] * m, 1.0
    for peringkat_, i in reversed(list(enumerate(urut, 1))):
        terkecil = min(terkecil, nilai_p[i] * m / peringkat_)
        q[i] = terkecil
    return q


def uji_relasi_publik(kb: BasisPengetahuan, folder: Path = FOLDER_PUBLIK) -> dict | None:
    """Validasi relasi profesi-skill basis pengetahuan dengan 82 ribu lowongan publik
    berlabel profesi (Djinni dan LinkedIn 2023, scripts/olah_lowongan_publik.py).

    Sebuah relasi didukung data bila skill itu secara bermakna lebih sering disebut
    lowongan profesi tersebut daripada lowongan profesi lain (uji z dua proporsi satu
    sisi, koreksi Benjamini-Hochberg, q < 0,05). Relasi yang skill-nya tidak pernah
    terdeteksi di lowongan mana pun tidak dapat dinilai. Lowongan publik diolah
    setelah basis pengetahuan disusun, jadi uji ini lepas dari data pembangunnya.
    """
    berkas = folder / "lowongan_terpetakan.csv"
    if not berkas.exists():
        return None
    import csv
    nama2id = {s["nama"]: s["id"] for s in kb.skill}
    per: dict[str, list[set[str]]] = defaultdict(list)
    with open(berkas, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            per[r["profesi_id"]].append({nama2id[n.strip()] for n in (r["skill"] or "").split("; ") if n.strip() in nama2id})
    n_total = sum(len(v) for v in per.values())
    total = Counter(s for v in per.values() for x in v for s in x)
    relasi, ada = [], set()
    for p in kb.profesi:
        n1 = len(per[p["id"]])
        frek = Counter(s for x in per[p["id"]] for s in x)
        for r in kb.skill_profesi(p["id"]):
            if r["bobot"] <= 0:
                continue
            ada.add((p["id"], r["skill_id"]))
            a, b = frek[r["skill_id"]], total[r["skill_id"]] - frek[r["skill_id"]]
            relasi.append({"profesi": p["id"], "skill": r["skill_id"], "sumber": r["sumber"], "wajib": r["wajib"],
                           "dukungan": a / n1 if n1 else 0.0, "dinilai": total[r["skill_id"]] > 0,
                           "p": _p_proporsi(a, n1, b, n_total - n1)})
    dinilai = [x for x in relasi if x["dinilai"]]
    for x, q in zip(dinilai, _bh([x["p"] for x in dinilai])):
        x["q"] = q
    ringkas_ = {}
    for nama, saring_ in (("Dari data lowongan Indonesia", lambda x: x["sumber"] != "kurasi"),
                          ("Hasil kurasi penulis", lambda x: x["sumber"] == "kurasi"),
                          ("Hasil kurasi, keahlian wajib", lambda x: x["sumber"] == "kurasi" and x["wajib"]),
                          ("Semua relasi", lambda x: True)):
        semua_ = [x for x in relasi if saring_(x)]
        d_ = [x for x in semua_ if x["dinilai"]]
        ok = [x for x in d_ if x["q"] < 0.05]
        ringkas_[nama] = {"n": len(semua_), "dinilai": len(d_), "didukung": len(ok),
                          "porsi": len(ok) / len(d_) if d_ else None,
                          "ci": st.wilson(len(ok), len(d_)) if d_ else None,
                          "median_dukungan": statistics.median(x["dukungan"] for x in d_) if d_ else None}
    nama_s, nama_p = kb.nama_skill(), {p["id"]: p["nama"] for p in kb.profesi}
    tak = sorted((x for x in dinilai if x["sumber"] == "kurasi" and x["q"] >= 0.05), key=lambda x: x["dukungan"])
    # Calon relasi baru: skill yang kuat terkait profesi di data tetapi belum tercatat.
    calon = []
    for p in kb.profesi:
        n1 = len(per[p["id"]])
        if n1 < 100:
            continue
        frek = Counter(s for x in per[p["id"]] for s in x)
        for s_, a in frek.items():
            if (p["id"], s_) in ada or a / n1 < 0.2:
                continue
            b = total[s_] - a
            lift = (a / n1) / (b / (n_total - n1)) if b else float("inf")
            if lift >= 2:
                calon.append((p["id"], s_, a / n1, lift))
    calon.sort(key=lambda x: -x[2])
    return {"n_lowongan": n_total, "n_profesi": len(per), "lowongan_per_profesi": {nama_p[k]: len(v) for k, v in per.items()},
            "ringkas": ringkas_, "n_relasi": len(relasi),
            "tak_didukung": [{"profesi": nama_p[x["profesi"]], "skill": nama_s[x["skill"]], "dukungan": x["dukungan"]} for x in tak],
            "calon_baru": [{"profesi": nama_p[p_], "skill": nama_s[s_], "dukungan": dk, "lift": lf} for p_, s_, dk, lf in calon]}


def _spearman(xs: list[float], ys: list[float]) -> float:
    def rank(v):
        urut = sorted(range(len(v)), key=lambda i: v[i])
        r, i = [0.0] * len(v), 0
        while i < len(urut):
            j = i
            while j + 1 < len(urut) and v[urut[j + 1]] == v[urut[i]]:
                j += 1
            for k in range(i, j + 1):
                r[urut[k]] = (i + j) / 2
            i = j + 1
        return r
    a, b = rank(xs), rank(ys)
    ma, mb = statistics.mean(a), statistics.mean(b)
    pembilang = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    penyebut = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return pembilang / penyebut if penyebut else float("nan")


def uji_stabilitas_publik(kb: BasisPengetahuan, folder: Path = FOLDER_PUBLIK) -> dict | None:
    """Apakah indeks stabilitas (proksi dari pola kerja) sejalan dengan data pasar?
    Ukuran pembanding: porsi lowongan berstatus tetap/penuh waktu per profesi pada
    Jobstreet Malaysia 2025 dan LinkedIn 2023 (judul dipetakan ke profesi). Korelasi
    Spearman dengan uji permutasi; hanya profesi dengan cukup lowongan."""
    if not (folder / "jobstreet.parquet").exists() or not (folder / "linkedin.parquet").exists():
        return None
    import pyarrow.parquet as pq
    from app.lowongan import profesi_dari_judul_lengkap

    def hitung(baris, kolom_judul, kolom_tipe, tetap):
        c: dict[str, list[int]] = defaultdict(lambda: [0, 0])
        for r in baris:
            pid = profesi_dari_judul_lengkap(r[kolom_judul] or "")
            if pid and r[kolom_tipe]:
                c[pid][0] += 1
                c[pid][1] += tetap(r[kolom_tipe])
        return c
    js = hitung(pq.read_table(folder / "jobstreet.parquet", columns=["job_title", "type"]).to_pylist(),
                "job_title", "type", lambda t: "Full time" in t and "Contract" not in t)
    li = hitung(pq.read_table(folder / "linkedin.parquet", columns=["title", "formatted_work_type"]).to_pylist(),
                "title", "formatted_work_type", lambda t: t == "Full-time")
    stab = {p["id"]: p["stabilitas"] for p in kb.profesi}
    acak = random.Random(7)

    def korelasi(xs, ys):
        rho = _spearman(xs, ys)
        lebih = 0
        for _ in range(5000):
            y2 = ys[:]
            acak.shuffle(y2)
            lebih += abs(_spearman(xs, y2)) >= abs(rho) - 1e-12
        return {"rho": rho, "p": (lebih + 1) / 5001, "n": len(xs)}
    hasil = {}
    for nama, c, minimal in (("Jobstreet Malaysia 2025", js, 10), ("LinkedIn 2023", li, 20)):
        ids = [p for p in stab if c.get(p, [0])[0] >= minimal]
        hasil[nama] = {"minimal": minimal, "n_lowongan": sum(c[p][0] for p in ids),
                       "porsi_tetap": {kb.cari_profesi(p)["nama"]: c[p][1] / c[p][0] for p in ids},
                       "korelasi": korelasi([stab[p] for p in ids], [c[p][1] / c[p][0] for p in ids])}
    dua = [p for p in stab if js.get(p, [0])[0] >= 10 and li.get(p, [0])[0] >= 20]
    hasil["antar_sumber"] = korelasi([js[p][1] / js[p][0] for p in dua], [li[p][1] / li[p][0] for p in dua])
    return hasil


def bagian_validasi_kb(rp: dict | None, sp: dict | None) -> list[str]:
    L = ["### C.4 Validasi relasi keahlian dengan lowongan publik", ""]
    if rp is None:
        L += ["Berkas lowongan publik terpetakan tidak ditemukan; bagian ini dilewati.", ""]
    else:
        L += [f"{ribuan(rp['n_lowongan'])} lowongan publik berlabel profesi ({rp['n_profesi']} profesi; Djinni dan LinkedIn 2023), diolah "
              "setelah basis pengetahuan disusun. Relasi didukung data bila skill itu secara bermakna lebih sering disebut lowongan "
              "profesi tersebut daripada lowongan profesi lain (uji z dua proporsi satu sisi, koreksi Benjamini–Hochberg, q < 0,05). "
              "Relasi yang skill-nya tidak pernah terdeteksi di lowongan mana pun (misalnya sebagian keahlian nonteknis) tidak dapat dinilai.", "",
              "| Asal relasi | Relasi | Dapat dinilai | Didukung data (95% CI) | Median porsi lowongan yang menyebut |",
              "|---|---:|---:|---:|---:|"]
        for nama, v in rp["ringkas"].items():
            L.append(f"| {nama} | {v['n']} | {v['dinilai']} | {pct(v['porsi'])} ({ci(v['ci'])}) | {pct(v['median_dukungan'])} |")
        L += ["", f"Relasi hasil kurasi yang dapat dinilai tetapi tidak didukung data: {len(rp['tak_didukung'])}. Daftar lengkapnya ada di "
              "hasil-evaluasi.json dan menjadi prioritas penilaian pakar. Contoh dengan dukungan terendah: " +
              "; ".join(f"{x['profesi']} – {x['skill']}" for x in rp["tak_didukung"][:8]) + ".", "",
              f"Calon relasi baru (skill disebut ≥ 20% lowongan sebuah profesi dan ≥ 2 kali lebih sering daripada di profesi lain, "
              f"tetapi belum tercatat): {len(rp['calon_baru'])}. Contoh: " +
              "; ".join(f"{x['profesi']} – {x['skill']} ({pct(x['dukungan'])})" for x in rp["calon_baru"][:8]) +
              ". Calon ini tidak ditambahkan otomatis, karena lowongan yang sama dipakai menguji kNN.", ""]
    L += ["### C.5 Pemeriksaan indeks stabilitas dengan data lowongan", ""]
    if sp is None:
        return L + ["Berkas lowongan Jobstreet/LinkedIn mentah tidak ditemukan; bagian ini dilewati.", ""]
    L += ["Indeks stabilitas di basis pengetahuan adalah proksi dari pola kerja. Pembandingnya porsi lowongan berstatus tetap/penuh "
          "waktu per profesi (judul dipetakan ke profesi). Korelasi Spearman, p dari uji permutasi 5.000 kali.", "",
          "| Pembanding | Profesi | Lowongan | ρ dengan indeks stabilitas | p |", "|---|---:|---:|---:|---:|"]
    for nama in ("Jobstreet Malaysia 2025", "LinkedIn 2023"):
        v = sp[nama]
        L.append(f"| Porsi lowongan tetap, {nama} (profesi dengan ≥ {v['minimal']} lowongan) | {v['korelasi']['n']} | "
                 f"{ribuan(v['n_lowongan'])} | {d(v['korelasi']['rho'], 2)} | {p_teks(v['korelasi']['p'])} |")
    a = sp["antar_sumber"]
    L += [f"| Antarsumber: Jobstreet Malaysia dengan LinkedIn | {a['n']} | – | {d(a['rho'], 2)} | {p_teks(a['p'])} |", "",
          "Indeks stabilitas tidak sejalan dengan porsi lowongan tetap di kedua sumber, dan kedua sumber itu pun tidak saling "
          "sejalan, sehingga porsi lowongan tetap belum dapat dijadikan pengganti yang andal. Predikat stabilitas dihapus "
          "dari kueri bawaan (A.8).", ""]
    return L


def uji_knn_responden(kb: BasisPengetahuan) -> dict | None:
    """Leave-one-out pada responden profesional yang merasa cocok dengan
    profesinya: tiap orang diuji dengan profesional LAIN sebagai tetangga.
    Membandingkan hybrid KBF + CBF dengan hybrid + kNN (bobot bawaan, menyusut
    menurut banyaknya kasus)."""
    from app import kuesioner as q
    from app import penyimpanan as db
    from app.knn import MIN_KECOCOKAN, kasus_dari_masukan
    from app.evaluasi import profil_dari_masukan
    if not db.tersedia():
        return None
    baris = [r for r in db.profesional_berlabel()
             if kb.cari_profesi(r["profesi_aktual"])
             and (r["masukan"].get("kecocokan_profesi") or MIN_KECOCOKAN) >= MIN_KECOCOKAN]
    if len(baris) < MIN_RELIABILITAS:
        return {"n": len(baris)}
    kasus = [kasus_dari_masukan(r["profesi_aktual"], r["masukan"], q.skor_riasec(r["masukan"]["riasec"])) for r in baris]
    posisi = {"Hybrid KBF + CBF": [], "Hybrid + kNN": []}
    for i, r in enumerate(baris):
        pr = profil_dari_masukan(r["masukan"], kb)
        lain = kasus[:i] + kasus[i + 1:]
        for nama, ks in (("Hybrid KBF + CBF", None), ("Hybrid + kNN", lain)):
            semua, _ = peringkat(pr, kb, Konfigurasi(), ks)
            posisi[nama].append(next((b["peringkat"] for b in semua if b["profesi_id"] == r["profesi_aktual"]), None))
    return {"n": len(baris), "hasil": ringkas(posisi, acuan="Hybrid KBF + CBF", k_uji=3)}


# ── Laporan ─────────────────────────────────────────────────────────────────
def pct(x: float) -> str:
    return f"{x * 100:.1f}%".replace(".", ",")


def d(x: float, digit: int = 2) -> str:
    return f"{x:.{digit}f}".replace(".", ",")


def ci(pasangan) -> str:
    return f"{pct(pasangan[0])}–{pct(pasangan[1])}"


def p_teks(p: float) -> str:
    return "< 0,001" if p < 0.001 else f"{p:.3f}".replace(".", ",")


def tabel_pakar(uji: dict) -> list[str]:
    out = ["| Konfigurasi | Hit@1 | Hit@3 | Hit@5 (95% CI) | MRR (95% CI) |", "|---|---:|---:|---:|---:|"]
    for nama, m in uji["metrik"].items():
        hit5 = pct(m["hit@5"]) + (f" ({ci(m['ci_hit@5'])})" if "ci_hit@5" in m else "")
        mrr = f"{m['mrr']:.3f}".replace(".", ",") + (
            f" ({m['ci_mrr'][0]:.3f}–{m['ci_mrr'][1]:.3f})".replace(".", ",") if "ci_mrr" in m else "")
        out.append(f"| {nama} | {pct(m['hit@1'])} | {pct(m['hit@3'])} | {hit5} | {mrr} |")
    return out


def tabel_uji(uji: dict) -> list[str]:
    out = ["| Dibandingkan dengan hibrida bawaan | Hanya bawaan benar | Hanya pembanding benar | p McNemar (Hit@5) | p Wilcoxon (RR) |",
           "|---|---:|---:|---:|---:|"]
    for nama, u in uji["uji"].items():
        m, w = u["mcnemar_hit@5"], u["wilcoxon_rr"]
        out.append(f"| {nama} | {m['hanya_a']} | {m['hanya_b']} | {p_teks(m['p'])} | {p_teks(w['p'])} |")
    return out


def tabel_metrik(baris: dict) -> list[str]:
    out = ["| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR |", "|---|---:|---:|---:|---:|"]
    for nama, m in baris.items():
        out.append(f"| {nama} | {pct(m['hit@1'])} | {pct(m['hit@3'])} | {pct(m['hit@5'])} | "
                   f"{m['mrr']:.3f} |".replace(".", ","))
    return out


def rumus_derajat(p: "fuzzy.Predikat", x: float) -> str:
    """Langkah hitung derajat satu predikat, untuk ditulis di naskah."""
    v = fuzzy.VARIABEL[p.kunci]
    t = p.tingkat
    if t == fuzzy.TINGGI:        # bahu kanan b..c
        lo, hi, naik = v.b, v.c, True
    elif t == fuzzy.RENDAH:      # bahu kiri a..b
        lo, hi, naik = v.a, v.b, False
    else:
        raise ValueError("contoh hanya memakai himpunan tepi")
    mu = v.derajat(x)[t]
    xs = d(x, 0) if float(x).is_integer() else d(x, 3)
    g = lambda y: f"{y:g}".replace(".", ",")
    if x <= lo:
        langkah = f"{xs} ≤ {g(lo)}, jadi μ = {d(0 if naik else 1, 0)}"
    elif x >= hi:
        langkah = f"{xs} ≥ {g(hi)}, jadi μ = {d(1 if naik else 0, 0)}"
    elif naik:
        langkah = f"μ = ({xs} − {g(lo)}) / ({g(hi)} − {g(lo)}) = {d(mu, 3)}"
    else:
        langkah = f"μ = ({g(hi)} − {xs}) / ({g(hi)} − {g(lo)}) = {d(mu, 3)}"
    if p.negasi:
        langkah += f"; NOT: 1 − {d(mu, 3)} = {d(1 - mu, 3)}"
    return langkah


def bagian_contoh_fuzzy(cf: dict, masukan: dict) -> list[str]:
    from app.kuesioner import kode_holland
    pr = ProfilPengguna(**{k: v for k, v in masukan.items() if k != "skill_nama"})
    kueri = fuzzy.susun_kueri(pr)
    b0 = cf["baris"][0]
    f0 = b0["fuzzy"]
    kunci = [p.kunci for p in kueri]
    judul = {"minat": "Minat (korelasi → μ)", "bidang": "Bidang (nilai → μ)", "pengalaman": "Syarat pengalaman (tahun → μ)",
             "gaji": "Gaji (juta → μ)"}
    kecil = lambda k: fuzzy.VARIABEL[k].nama[0].lower() + fuzzy.VARIABEL[k].nama[1:]
    angka = lambda k, x: d(x, 0 if k == "pengalaman" and float(x).is_integer() else (1 if k == "gaji" else 3))
    L = ["### A.11 Contoh perhitungan fuzzy Tahani", "",
         f"Responden contoh yang sama dengan contoh perhitungan di naskah: kode Holland {kode_holland(pr.riasec)}, "
         f"pengalaman {d(pr.pengalaman, 1)} tahun, ekspektasi gaji {d(pr.ekspektasi_gaji / 1e6, 0)} juta, "
         f"{len(pr.skill)} keahlian.", "",
         "**Langkah 1 — jawaban diterjemahkan menjadi predikat.** Contoh penerjemahan untuk beberapa jawaban:", "",
         "| Jawaban | Predikat kueri |", "|---|---|",
         *[f"| {t['jawaban']} | {t['predikat'] or 'tidak ikut kueri (semua profesi memenuhi)'} |" for t in cf["terjemahan"]], "",
         f"Kueri responden contoh: **{' AND '.join(cf['kueri'])}**. Ekspektasi gaji "
         f"{d(pr.ekspektasi_gaji / 1e6, 0)} juta termasuk RENDAH, sehingga syarat gaji tidak ikut kueri.", "",
         f"**Langkah 2 — derajat keanggotaan.** Untuk {b0['nama']}:", "",
         *[f"- {p.teks()}: {rumus_derajat(p, f0['nilai'][p.kunci])}" for p in kueri if p.kunci in f0["nilai"]], "",
         f"**Langkah 3 — fire strength (AND = minimum).** "
         f"min({'; '.join(d(f0['derajat'][k], 3) for k in kunci if k in f0['derajat'])}) = **{d(b0['kbf'], 3)}**. "
         f"Predikat penentunya {kecil(f0['penentu'])}.", "",
         "Derajat tiap predikat untuk lima profesi teratas, ditambah satu profesi yang minatnya tinggi tetapi tertahan "
         "syarat lain. Dua kolom terakhir adalah skor KBF profesi yang sama bila dihitung dengan kueri tegas "
         "(predikat < 0,5 dianggap tidak terpenuhi) dan dengan pembobotan lama:", "",
         "| Profesi | " + " | ".join(judul[k] for k in kunci) + " | Fire strength | Penentu | KBF tegas | KBF bobot |",
         "|---|" + "---:|" * len(kunci) + "---:|---|---:|---:|"]
    for b in cf["baris"]:
        f = b["fuzzy"]
        sel = [f"{angka(k, f['nilai'][k])} → {d(f['derajat'][k], 3)}" if k in f["derajat"] else "–" for k in kunci]
        L.append(f"| {b['nama']} | " + " | ".join(sel) + f" | **{d(b['kbf'], 3)}** | "
                 f"{kecil(f['penentu'])} | {d(b['kbf_tegas'], 3)} | {d(b['kbf_bobot'], 3)} |")
    a = cf["alpha"]
    L += ["", f"**Langkah 4 — digabung dengan sisi skill.** Skor akhir = {d(a, 1)} × KBF + {d(1 - a, 1)} × Skor skill "
          f"(Skor skill = CBF dan kNN lowongan). Untuk {b0['nama']}: {d(a, 1)} × {d(b0['kbf'], 3)} + "
          f"{d(1 - a, 1)} × {d(b0['skill'], 3)} = **{d(b0['skor']['fuzzy'], 3)}**.", "",
          "| Profesi | KBF fuzzy | Skor skill | Skor akhir fuzzy (peringkat) | Skor akhir tegas (peringkat) | Skor akhir bobot (peringkat) |",
          "|---|---:|---:|---:|---:|---:|",
          *[f"| {b['nama']} | {d(b['kbf'], 3)} | {d(b['skill'], 3)} | "
            + " | ".join(f"{d(b['skor'][m], 3)} ({b['peringkat'][m]})" for m in ("fuzzy", "tegas", "bobot")) + " |"
            for b in cf["baris"]], "",
          "Lima teratas responden contoh menurut ketiga metode KBF (sisi skill sama):", "",
          "| # | Fuzzy Tahani | Kueri tegas | Pembobotan lama |", "|---:|---|---|---|",
          *[f"| {i + 1} | {cf['lima']['fuzzy'][i]} | {cf['lima']['tegas'][i]} | {cf['lima']['bobot'][i]} |" for i in range(5)], ""]
    return L


def tabel_ci(baris: dict, k_uji: int = 1) -> list[str]:
    """Metrik dengan CI 95% dan p-value uji berpasangan terhadap acuan (kalau ada)."""
    out = [f"| Konfigurasi | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@{k_uji} | p Wilcoxon RR |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for nama, m in baris.items():
        h1 = pct(m["hit@1"]) + (f" ({ci(m['ci_hit@1'])})" if "ci_hit@1" in m else "")
        mrr = d(m["mrr"], 3) + (f" ({d(m['ci_mrr'][0], 3)}–{d(m['ci_mrr'][1], 3)})" if "ci_mrr" in m else "")
        u = m.get("uji")
        pm = p_teks(u["mcnemar"]["p"]) if u else "acuan" if "ci_mrr" in m else "–"
        pw = p_teks(u["wilcoxon"]["p"]) if u else "acuan" if "ci_mrr" in m else "–"
        out.append(f"| {nama} | {h1} | {pct(m['hit@3'])} | {pct(m['hit@5'])} | {mrr} | {pm} | {pw} |")
    return out


def tabel_kurva(kurva: dict, label: str) -> list[str]:
    nama = list(next(iter(kurva.values())))
    out = [f"| {label} | " + " | ".join(f"{n} Hit@1" for n in nama) + " |", "|---:|" + "---:|" * len(nama)]
    for x, baris in kurva.items():
        out.append(f"| {d(x)} | " + " | ".join(pct(baris[n]["hit@1"]) for n in nama) + " |")
    return out


def bagian_lanjut(sim: dict, low: dict | None) -> list[str]:
    pm, mh, tg, kv = sim["pemula"], sim["mahasiswa"], sim["tanggungan"], sim["derau"]
    L = ["### A.5 Kurva ketahanan terhadap derau", "",
         "Derau minat (σ) dibesarkan; keahlian tetap seperti persona bawaan:", "",
         *tabel_kurva(kv["sigma"], "σ"), "",
         "Keahlian makin sedikit (peluang memiliki keahlian profesi dikalikan faktor), σ = 0,20:", "",
         *tabel_kurva(kv["kelengkapan"], "faktor keahlian"), "",
         "### A.6 H1: minat bidang pada pengguna berkeahlian sedikit", "",
         f"{pm['n']} persona dengan 2–4 keahlian profesi; pengalaman memenuhi syarat. Uji McNemar pada Hit@3.", "",
         *tabel_ci(pm["hasil"], 3), "",
         "### A.7 H2: kesiapan pengalaman bagi mahasiswa", "",
         f"{mh['n']} persona mahasiswa (pengalaman 0 tahun, 3–6 keahlian) dari {mh['n_profesi']} profesi tingkat awal. "
         f"Profesi senior = {mh['n_senior']} profesi bersyarat pengalaman ≥ 2 tahun.", "",
         *tabel_ci(mh["hasil"], 3), "",
         "| Konfigurasi | Porsi profesi senior di 5 teratas |", "|---|---:|",
         *[f"| {n} | {pct(m['porsi_senior'])} |" for n, m in mh["hasil"].items()], "",
         f"Wilcoxon porsi senior per persona: p = {p_teks(mh['hasil'][NAMA_TANPA_KESIAPAN]['uji_porsi']['p'])}.", "",
         "### A.8 Predikat stabilitas kerja: alasan penghapusan", "",
         "Rancangan sebelumnya menambahkan predikat *stabilitas kerja NOT RENDAH* ke kueri pengguna yang menanggung "
         "keluarga (pada pembobotan: komponen stabilitas berbobot 0,15). Indeksnya proksi dari pola kerja (onsite 1,0, "
         "hybrid 0,8, remote 0,55, dikurangi untuk sektor baru) dan tidak sejalan dengan porsi lowongan berstatus tetap "
         "(C.5). Karena AND = minimum, derajat predikat itu menjadi batas atas skor KBF. "
         f"{tg['n_terbatas']} profesi berindeks di bawah 0,75 terbatasi:", "",
         "| Batas atas skor KBF | Profesi |", "|---:|---|",
         *[f"| {d(float(k), 2)} | {', '.join(v)} |" for k, v in tg["batas"].items()], "",
         "Predikat ini dihapus pada 1 Desember 2026. Dampaknya diukur pada "
         f"{tg['n']} persona bertanggungan, satu-satunya kelompok yang dikenai predikat itu:", "",
         *tabel_ci(tg["hasil"]), "",
         f"Daftar lima teratas berubah pada {pct(tg['top5_berubah'])} persona. Menurut profesi asal persona:", ""]
    for nama_sub, v in tg["sub"].items():
        L += [f"Profesi asal {nama_sub} predikat ({v['n']} persona, {v['n_profesi']} profesi):", "",
              *tabel_ci(v["hasil"]), ""]
    L += [f"H3 rancangan sebelumnya: porsi profesi berstabilitas RENDAH ({', '.join(tg['kurang_stabil'])}) "
          "di lima teratas persona bertanggungan:", "",
          "| Konfigurasi | Porsi profesi kurang stabil di 5 teratas |", "|---|---:|",
          *[f"| {n} | {pct(m['porsi'])} |" for n, m in tg["h3"].items()], "",
          f"Wilcoxon per persona: p = {p_teks(tg['h3'][NAMA_DENGAN_STABILITAS]['uji']['p'])}. Predikat itu memang "
          "menurunkan profesi berindeks rendah, tetapi indeksnya tidak didukung data lowongan (C.5), dan batas atasnya "
          "juga menahan profesi hybrid/remote berindeks sedang (tabel batas di atas). Karena itu predikat dihapus.", "",
          "### A.9 Dampak menghapus kepribadian", "",
         "Persona pemula (2–4 keahlian). Uji McNemar pada Hit@3 terhadap hibrida bawaan (tanpa kepribadian).", ""]
    for nama, v in sim["kepribadian"].items():
        L += [f"Kepribadian persona {nama} ({v['n']} persona):", "", *tabel_ci(v["hasil"], 3), ""]
    fz = sim["fuzzy"]
    L += ["### A.10 Fuzzy query Tahani pada KBF", "",
          "Skor KBF bawaan adalah fire strength kueri fuzzy model Tahani (app/fuzzy.py): jawaban pengguna "
          "diterjemahkan menjadi kueri linguistik, misalnya *kecocokan minat TINGGI AND minat bidang TINGGI AND "
          "gaji NOT RENDAH AND pengalaman PEMULA*, tiap predikat diberi derajat keanggotaan 0–1 (NOT = 1 − derajat), "
          "lalu AND = minimum. Syarat \"tingkat X atau lebih\" ditulis sebagai NOT terhadap himpunan di bawahnya, "
          "karena OR (maksimum) dua himpunan yang tumpang-tindih turun ke 0,5 di titik temunya. "
          "Himpunan fuzzy (RENDAH / SEDANG / TINGGI; bahu kiri, segitiga, bahu kanan):", "",
          "| Variabel | Satuan | a | b | c |", "|---|---|---:|---:|---:|",
          *[f"| {h['nama']} ({' / '.join(h['label'])}) | {h['satuan']} | {d(h['titik'][0], 2)} | {d(h['titik'][1], 2)} | {d(h['titik'][2], 2)} |"
            for h in fz["himpunan"].values()], "",
          f"Pembanding: **{NAMA_KUERI_TEGAS}** memakai kueri yang sama, tetapi tiap syarat hanya terpenuhi atau "
          "tidak (potongan α = 0,5), seperti kueri basis data biasa, dengan pemecah seri yang sama (leximin pada "
          "derajat 0/1, yaitu banyaknya syarat yang terpenuhi); **"
          f"{NAMA_KBF_BOBOT}** adalah jumlah berbobot komponen. Uji McNemar pada Hit@1 terhadap hibrida bawaan.", ""]
    for nama, v in fz["kelompok"].items():
        L += [f"Persona {nama} ({v['n']} persona):", "", *tabel_ci(v["hasil"], 1), ""]
    L += ["**KBF saja (α = 1,0): fuzzy Tahani dibandingkan langsung dengan pembobotan**, tanpa sisi skill. "
          "Uji berpasangan pada persona yang sama; p < 0,05 berarti selisihnya bermakna.", "",
          "| Kelompok persona | n | Hit@1 fuzzy | Hit@1 pembobotan | p McNemar | MRR fuzzy | MRR pembobotan | p Wilcoxon |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for nama, v in fz["kbf_saja"].items():
        f, b = v["hasil"][NAMA_KBF_FUZZY], v["hasil"][NAMA_KBF_SAJA_BOBOT]
        L.append(f"| {nama} | {v['n']} | {pct(f['hit@1'])} | {pct(b['hit@1'])} | {p_teks(b['uji']['mcnemar']['p'])} | "
                 f"{d(f['mrr'], 3)} | {d(b['mrr'], 3)} | {p_teks(b['uji']['wilcoxon']['p'])} |")
    L += ["", "Profesi yang serinya diputus: fire strength sama diurutkan dengan leximin (derajat terkecil kedua, "
          "ketiga, dan seterusnya; Dubois, Fargier & Prade, 1996). Baris rancangan lama menunjukkan dari mana "
          "keunggulan pembobotan sebelumnya berasal: ekspektasi gaji persona disalin dari gaji minimum profesi "
          "asalnya, dan pembobotan mencocokkan angka itu dengan angka di basis data. Beberapa profesi punya profil "
          "minat O*NET dan bidang yang identik (misalnya Backend dan Fullstack Developer), sehingga sisi KBF "
          "memang tidak bisa membedakannya; itu tugas sisi skill.", ""]
    L += ["Kepekaan batas himpunan kecocokan minat (a / b / c), persona umum, hibrida bawaan. Batas dipilih pada "
          "persona penyetelan (kelompok umum di atas), lalu diperiksa pada persona dari seed lain yang tidak dipakai "
          "untuk memilih:", "",
          "| a / b / c | Hit@1 penyetelan | MRR penyetelan | Hit@1 seed lain | MRR seed lain |", "|---|---:|---:|---:|---:|",
          *[f"| {k} | {pct(m['pilih']['hit@1'])} | {d(m['pilih']['mrr'], 3)} | {pct(m['uji']['hit@1'])} | {d(m['uji']['mrr'], 3)} |"
            for k, m in fz["kepekaan_minat"].items()], "",
          "Batas yang dipakai aplikasi 0,6 / 0,8 / 1,0. Urutan ketiga pilihan pada seed lain menunjukkan apakah "
          "pilihan itu bertahan di luar data penyetelan.", ""]
    L += bagian_contoh_fuzzy(sim["contoh_fuzzy"], sim["contoh"]["masukan"])
    L += bagian_label(sim["label"])
    L += bagian_semi_nyata(sim["semi_nyata"])
    L += ["## C. Uji pada lowongan nyata", ""]
    if low is None:
        L += ["Berkas lowongan mentah tidak ditemukan; bagian ini dilewati.", ""]
        return L
    L += [f"{low['n']} lowongan LinkedIn unik (April–Juli 2026) yang judulnya terpetakan ke profesi data/AI dan "
          f"menyebut ≥ 3 keahlian (median {d(low['n_skill_median'], 0)}). Keahlian yang disebut lowongan menjadi profil, "
          "judul lowongan menjadi jawaban benar, dan peringkat dihitung di antara 35 profesi. Uji McNemar pada Hit@3.", "",
          "> Sebagian relasi keahlian profesi data di basis pengetahuan diringkas dari lowongan yang sama, sehingga uji ini",
          "> belum sepenuhnya lepas; tetapi kasusnya teks lowongan apa adanya, bukan persona yang dibangkitkan mesin.", "",
          *tabel_ci(low["hasil"], 3), "",
          "| Profesi | n | Hit@1 | Hit@3 (95% CI) | MRR |", "|---|---:|---:|---:|---:|",
          *[f"| {m['nama']} | {m['n']} | {pct(m['hit@1'])} | {pct(m['hit@3'])} ({ci(m['ci_hit@3'])}) | {d(m['mrr'], 3)} |"
            for m in low["per_profesi"].values()], "",
          "Pasangan yang paling sering tertukar di peringkat pertama (jawaban benar → tebakan):", "",
          *[f"- {a} → {b}: {n} lowongan" for a, b, n in low["tertukar"]], ""]
    kn = low.get("knn")
    if kn:
        rata_w = statistics.mean(x["w"] for x in kn["pilihan"])
        L += ["### C.2 Komponen kNN (collaborative filtering berbasis tetangga)", "",
              f"Validasi silang {kn['lipatan']}-lipat berstrata pada {kn['n']} lowongan ({kn['n_profesi']} profesi). "
              "Tiap lowongan uji dicarikan tetangga terdekat di antara lowongan LATIH (cosine skill × IDF), lalu "
              "profesi tetangganya di-vote berbobot kemiripan. Bobot campuran w dan banyak tetangga k dipelajari "
              "dari data latih tiap lipatan (validasi dalam 80/20, MRR tertinggi), bukan ditentukan.", "",
              "Karena tetangga hanya berasal dari profesi yang ada di data, kNN otomatis memilih di antara "
              f"{kn['n_profesi']} profesi itu. Pembanding yang adil karenanya CBF yang juga dibatasi ke profesi "
              "tersebut (acuan uji McNemar pada Hit@3 di bawah); CBF di antara 35 profesi tetap ditampilkan.", "",
              *tabel_ci(kn["hasil"], 3), "",
              "| Lipatan | w terpilih | k terpilih |", "|---:|---:|---:|",
              *[f"| {x['lipatan']} | {d(x['w'], 1)} | {x['k']} |" for x in kn["pilihan"]], "",
              f"Rata-rata w terpilih {d(rata_w, 2)}. Nilai yang berbeda antarlipatan menunjukkan bobot campuran "
              "belum stabil pada data sebesar ini; di aplikasi porsi kNN dibatasi dan menyusut menurut banyaknya "
              "kasus (lihat app/knn.py).", ""]
    return L


def bagian_knn_responden(kr: dict | None) -> list[str]:
    L = ["### B.6 Komponen kNN pada responden profesional", ""]
    if not kr or "hasil" not in kr:
        n = (kr or {}).get("n", 0)
        return L + [f"Baru {n} profesional yang merasa cocok dengan profesinya; uji leave-one-out dijalankan "
                    f"setelah ada minimal {MIN_RELIABILITAS}.", ""]
    return L + [f"Leave-one-out pada {kr['n']} profesional: tiap orang diuji dengan profesional lain sebagai "
                "tetangga. Uji McNemar pada Hit@3.", "", *tabel_ci(kr["hasil"], 3), ""]


def laporan(sim: dict, resp: dict | None, argumen: argparse.Namespace, kb: BasisPengetahuan,
            low: dict | None = None) -> str:
    L = [
        "# Hasil Evaluasi",
        "",
        "Dibuat otomatis oleh `backend/scripts/evaluasi.py`. Jangan disunting tangan; jalankan ulang skripnya.",
        "",
        "## A. Simulasi persona sintetis",
        "",
        f"{sim['n']} persona ({argumen.persona} per profesi × {len(kb.profesi)} profesi), "
        f"derau σ = {argumen.sigma}, seed {argumen.seed}. Tiap persona dibangkitkan dari satu profesi; "
        "mesin dinilai berhasil kalau profesi asal itu muncul di K teratas.",
        "",
        "> Persona berasal dari basis pengetahuan yang sama dengan yang dipakai mesin. Angka di bagian ini",
        "> menunjukkan konsistensi mesin dan sumbangan tiap komponen — **bukan** akurasi pada pengguna sungguhan.",
        "",
        "### A.1 Ablasi: sumbangan tiap komponen",
        "",
        "Selang kepercayaan 95%: Wilson untuk Hit@K, bootstrap 2000 sampel ulang untuk MRR. p-value dari uji",
        "berpasangan terhadap hibrida bawaan pada persona yang sama.",
        "",
        *tabel_ci(sim["ablasi"]),
        "",
        "### A.2 Kepekaan terhadap α",
        "",
        "Kongruensi minat berbasis korelasi (bawaan):",
        "",
        *tabel_metrik({f"α = {a:.1f}".replace(".", ","): m for a, m in sim["alpha"].items()}),
        "",
        "Kongruensi minat dengan indeks Iachan (proposal):",
        "",
        *tabel_metrik({f"α = {a:.1f}".replace(".", ","): m for a, m in sim["alpha_iachan"].items()}),
        "",
        "### A.3 Ukuran kongruensi RIASEC",
        "",
        *tabel_metrik({f"Hibrida, {m}": v for m, v in sim["riasec"].items()}
                      | {f"KBF saja, {m}": v for m, v in sim["riasec_kbf"].items()}),
        "",
        "### A.4 Ruang vektor CBF",
        "",
        "Cosine pada seluruh kosakata skill (`global`, bawaan) dibandingkan dengan cosine pada skill profesi",
        "saja (`profesi`), untuk persona spesialis dan generalis.",
        "",
        *tabel_metrik(sim["ruang"]),
        "",
        *bagian_lanjut(sim, low),
        "## B. Data responden",
        "",
    ]
    if resp is None:
        L += ["Belum ada responden di basis data. Bagian ini terisi setelah pengujian dengan "
              "mahasiswa dan profesional TI dijalankan lewat aplikasinya.", ""]
        return "\n".join(L)

    L += [f"{resp['n']} responden, {resp['n_pakar']} di antaranya profesional yang mengisi profesi aktual.", ""]
    L += ["### B.1 Hit Rate terhadap profesi aktual (uji pakar)", ""]
    if resp.get("pakar_uji"):
        uji = resp["pakar_uji"]
        L += [*tabel_pakar(uji), "",
              "Selang kepercayaan 95% dari 2000 sampel ulang bootstrap. Target proposal: Hit Rate@5 ≥ 60% "
              "dengan 15–20 profesional.", "",
              f"`{NAMA_LOKAL}`: profil RIASEC tiap profesi disusutkan ke rata-rata minat responden "
              "profesional Indonesia di profesi itu, tanpa menyertakan responden yang sedang diuji. "
              "Kalau baris ini lebih baik daripada hibrida bawaan, profil O*NET kurang mewakili kondisi lokal; "
              "jalankan `scripts/kalibrasi_riasec.py`. Lihat `docs/relevansi-riasec.md`.", "",
              "#### Uji berpasangan terhadap hibrida bawaan", "", *tabel_uji(uji), "",
              "McNemar (eksak) membandingkan apakah profesi aktual masuk 5 teratas pada kasus yang sama; "
              "Wilcoxon membandingkan reciprocal rank per kasus. p < 0,05 berarti perbedaannya kecil "
              "kemungkinan terjadi karena kebetulan." +
              (" **Responden profesional kurang dari 10, jadi p-value di atas hanya indikatif.**"
               if uji["n"] < 10 else ""), ""]
        if resp.get("pakar_cocok"):
            L += ["#### Khusus profesional yang menilai profesinya cocok (≥ 4 dari 5)", "",
                  f"{resp['pakar_cocok']['n']} responden.", "", *tabel_pakar(resp["pakar_cocok"]), ""]
    else:
        L += ["Belum ada responden profesional.", ""]

    L += ["### B.2 Precision@K dari penilaian relevansi", "",
          "| K | Precision@K | n responden |", "|---:|---:|---:|"]
    for k, v in resp["presisi"].items():
        L.append(f"| {k} | {pct(v[0])} | {v[1]} |" if v else f"| {k} | – | 0 |")
    L += [""]

    L += ["### B.3 Usability (SUS)", ""]
    if resp["sus"]:
        rata, n = resp["sus"]
        lo, hi = resp["sus_ci"]
        L += [f"Rata-rata **{d(rata, 1)}** dari {n} responden (95% CI {d(lo, 1)}–{d(hi, 1)}; "
              "ambang proposal: ≥ 68).", ""]
    else:
        L += ["Belum ada jawaban SUS.", ""]

    L += ["### B.3b Evaluasi penjelasan rekomendasi", ""]
    pj = resp.get("penjelasan")
    if pj:
        L += [f"{pj['n']} responden. Rata-rata keseluruhan **{d(pj['rata'])}** dari 5 "
              f"(95% CI {d(pj['ci'][0])}–{d(pj['ci'][1])}); {pct(pj['setuju'])} responden rata-ratanya ≥ 4.",
              "", "| Butir | Rata-rata |", "|---|---:|",
              *[f"| {t} | {d(v)} |" for t, v in pj["butir"]], ""]
    else:
        L += ["Belum ada jawaban.", ""]

    L += ["### B.4 Reliabilitas kuesioner (Cronbach's α)", "", "| Skala | α |", "|---|---:|"]
    for nama, a in resp["reliabilitas"].items():
        L.append(f"| {nama} | {'–' if a is None else f'{a:.2f}'.replace('.', ',')} |")
    L += ["", f"Tiga butir per tipe RIASEC. Koefisien baru dihitung setelah ada minimal {MIN_RELIABILITAS} responden.", ""]
    L += ["### B.4b Relevansi menurut label skor", "",
          "Porsi rekomendasi yang dinilai relevan oleh responden pada tiap label. Label yang baik menunjukkan "
          "porsi relevan yang menurun dari Sangat Cocok ke Kurang Cocok.", "",
          "| Label | Porsi relevan | n penilaian |", "|---|---:|---:|"]
    for nama, v in resp["relevansi_label"].items():
        L.append(f"| {nama} | {pct(v[0])} | {v[1]} |" if v else f"| {nama} | – | 0 |")
    L += [""]

    L += ["### B.5 Skill di luar pilihan", "",
          f"Rata-rata {resp['n_skill']:.1f} skill dipilih per responden. Skill yang diketik sendiri "
          "karena tidak ada di pilihan (bahan perluasan basis pengetahuan):", ""]
    if resp["skill_lain"]:
        L += ["| Skill | Disebut |", "|---|---:|", *[f"| {s} | {n} |" for s, n in resp["skill_lain"]], ""]
    else:
        L += ["Belum ada.", ""]
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--persona", type=int, default=40, help="persona per profesi")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--sigma", type=float, default=0.12, help="simpangan baku derau profil")
    ap.add_argument("--lowongan", default=str(BERKAS_LOWONGAN),
                    help="berkas lowongan LinkedIn mentah (di luar repositori)")
    a = ap.parse_args()

    kb = muat_kb()
    sim = simulasi(kb, a.persona, a.seed, a.sigma)
    low = uji_lowongan(kb, Path(a.lowongan).expanduser())
    if low:
        low["knn"] = uji_knn_lowongan(kb, Path(a.lowongan).expanduser(), seed=a.seed)
    knn_resp = uji_knn_responden(kb)
    publik = uji_lowongan_publik(kb, seed=a.seed, berkas_linkedin=Path(a.lowongan).expanduser())
    relasi_publik, stabilitas_publik = uji_relasi_publik(kb), uji_stabilitas_publik(kb)
    teks = (laporan(sim, data_responden(kb), a, kb, low) + "\n\n" + "\n".join(bagian_lowongan_publik(publik))
            + "\n\n" + "\n".join(bagian_validasi_kb(relasi_publik, stabilitas_publik))
            + "\n\n" + "\n".join(bagian_knn_responden(knn_resp)))
    KELUARAN.write_text(teks + "\n", encoding="utf-8")
    # Angka yang sama dalam bentuk mesin, dibaca penyusun buku supaya naskah
    # tidak pernah berbeda dengan laporan ini.
    KELUARAN_JSON.write_text(json.dumps({"simulasi": sim, "lowongan": low, "lowongan_publik": publik, "knn_responden": knn_resp,
                                         "relasi_publik": relasi_publik, "stabilitas_publik": stabilitas_publik,
                                         "argumen": {**vars(a), "lowongan": Path(a.lowongan).name}},
                                        ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(teks)
    print(f"\n-> {KELUARAN.relative_to(AKAR)}")


if __name__ == "__main__":
    main()
