"""Tahap 2c — penggabungan (weighted hybrid) dan penyusunan Top-N.

    Skor_KBF    = fire strength fuzzy query Tahani (AND = minimum)  lihat fuzzy.py
    Skor_Skill  = (1 - beta) * Skor_CBF + beta * Skor_kNN_lowongan  beta = 0,5
    Skor_Hybrid = alpha * Skor_KBF + (1 - alpha) * Skor_Skill        alpha = 0,5
    Skor_Final  = (1 - w) * Skor_Hybrid + w * Skor_kNN_responden
    w           = gamma * n / (n + kappa)       n = banyak responden berlabel

Komponen ketiga (knn.py) adalah collaborative filtering berbasis tetangga:
profesi orang atau lowongan yang paling mirip dengan pengguna. Di sisi skill,
tetangganya ribuan lowongan nyata berlabel profesi (data/kb/kasus_lowongan.json),
jadi komponen ini aktif sejak pengguna pertama. beta dan k dipelajari dengan
validasi silang pada lowongan (docs/hasil-evaluasi.md bagian C.3). Responden
profesional, kalau sudah ada, menjadi tetangga kedua yang juga memakai minat;
tanpa responden w = 0.

Konfigurasi bawaan (alpha 0,5 dan kongruensi minat berbasis korelasi) berbeda
dari buku proposal (alpha 0,6 dan indeks Iachan). Alasannya ada di
docs/keputusan-desain.md; konfigurasi proposal tetap tersedia sebagai
`KONFIG_PROPOSAL` dan selalu dilaporkan berdampingan di evaluasi.

Fungsi `rekomendasi` adalah satu-satunya pintu masuk mesin: API dan skrip
evaluasi memanggil fungsi yang sama, sehingga angka di laporan pengujian
berasal dari kode yang juga dijalankan pengguna.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .cbf import kesenjangan_skill, skor_cbf
from .kb import BasisPengetahuan
from .kbf import METODE_KBF, ProfilPengguna, catatan_lokasi, saring, skor_kbf
from .knn import (GAMMA_BAWAAN, K_BAWAAN, KAPPA_BAWAAN, IndeksKasus, Kasus, bobot_campur, muat_indeks_lowongan,
                  skor_knn)

# Porsi kNN lowongan di sisi skill dan banyak tetangganya. Validasi silang
# 5-lipat pada 6.500-an lowongan 35 profesi memilih beta 0,3 - 0,9 (rata-rata
# 0,56) dan k = 20 paling sering; dibulatkan ke 0,5 supaya CBF dan kNN setara.
BETA_LOWONGAN = 0.5
K_LOWONGAN = 20
from .kuesioner import kode_holland


@dataclass(frozen=True)
class Konfigurasi:
    alpha: float = 0.5              # porsi KBF; 1 = KBF saja, 0 = CBF saja
    metode_riasec: str = "korelasi"  # "korelasi" | "iachan"
    ruang_cbf: str = "global"       # "global" | "profesi"; lihat cbf.py
    metode_kbf: str = "fuzzy"       # "fuzzy" (Tahani) | "bobot" (rancangan sebelumnya); lihat kbf.py
    skema_bobot: str = "lengkap"    # hanya untuk metode_kbf "bobot": "lengkap" | "proposal"; lihat kbf.py
    ukuran_cbf: str = "gabungan"    # "gabungan" | "kosinus"; lihat cbf.py
    saring_relokasi: bool = False   # penyaring mutlak relokasi; lihat kbf.alasan_tersaring
    gamma_knn: float = GAMMA_BAWAAN # porsi maksimum kNN; lihat knn.py
    kappa_knn: float = KAPPA_BAWAAN # 0 = porsi kNN tetap gamma, tanpa penyusutan
    k_knn: int = K_BAWAAN
    beta_lowongan: float = BETA_LOWONGAN  # porsi kNN lowongan di sisi skill; 0 = CBF saja
    k_lowongan: int = K_LOWONGAN
    top_n: int = 5

    def __post_init__(self) -> None:
        if not 0.0 <= self.alpha <= 1.0:
            raise ValueError("alpha harus di antara 0 dan 1")
        if not 0.0 <= self.gamma_knn <= 1.0:
            raise ValueError("gamma_knn harus di antara 0 dan 1")
        if not 0.0 <= self.beta_lowongan <= 1.0:
            raise ValueError("beta_lowongan harus di antara 0 dan 1")
        if self.metode_kbf not in METODE_KBF:
            raise ValueError(f"metode_kbf harus salah satu dari {METODE_KBF}")
        if self.top_n < 1:
            raise ValueError("top_n minimal 1")


# Persis seperti di buku proposal; dipakai sebagai pembanding.
KONFIG_PROPOSAL = Konfigurasi(alpha=0.6, metode_riasec="iachan", metode_kbf="bobot", skema_bobot="proposal",
                              ukuran_cbf="kosinus", saring_relokasi=True, beta_lowongan=0.0)

_BAWAAN = object()


def peringkat(profil: ProfilPengguna, kb: BasisPengetahuan,
              konfig: Konfigurasi = Konfigurasi(),
              kasus: list[Kasus] | None = None,
              lowongan: IndeksKasus | None = _BAWAAN) -> tuple[list[dict], list[dict]]:
    """Semua profesi yang lolos, terurut; ditambah daftar yang tersaring.

    `kasus` adalah responden berlabel untuk kNN kedua. Tanpa kasus, kNN
    responden tidak ikut. `lowongan` adalah indeks kasus lowongan untuk kNN di
    sisi skill; bawaannya data/kb/kasus_lowongan.json, None untuk mematikannya
    (evaluasi memakai indeks per lipatan supaya lowongan uji tidak jadi tetangga).
    """
    lolos, tersaring = saring(profil, kb, konfig.saring_relokasi)
    w = bobot_campur(len(kasus or []), konfig.gamma_knn, konfig.kappa_knn)
    knn = skor_knn(profil, kasus, konfig.k_knn) if w > 0 and kasus else {}
    n_tetangga = sum(v["n_tetangga"] for v in knn.values())
    if lowongan is _BAWAAN:
        lowongan = muat_indeks_lowongan()
    beta = konfig.beta_lowongan if lowongan else 0.0
    knn_low = lowongan.skor(profil.skill, konfig.k_lowongan) if beta > 0 else {}
    n_tetangga_low = sum(v["n_tetangga"] for v in knn_low.values())
    baris = []
    for p in lolos:
        kbf = skor_kbf(profil, p, konfig.metode_riasec, konfig.skema_bobot, konfig.metode_kbf)
        cbf = skor_cbf(profil.skill, kb.skill_profesi(p["id"]), konfig.ruang_cbf, konfig.ukuran_cbf)
        b = {
            "profesi_id": p["id"],
            "nama": p["nama"],
            "sektor": p["sektor"],
            "kbf": kbf,
            "cbf": cbf,
        }
        skill = cbf["skor"]
        if beta > 0:
            kl = knn_low.get(p["id"], {"skor": 0.0, "porsi": 0.0, "n_tetangga": 0})
            b["knn_lowongan"] = {**kl, "bobot": beta, "k": n_tetangga_low, "n_kasus": len(lowongan)}
            skill = (1 - beta) * cbf["skor"] + beta * kl["skor"]
        b["skor_skill"] = round(skill, 4)
        hybrid = konfig.alpha * kbf["skor"] + (1 - konfig.alpha) * skill
        if w > 0:
            k = knn.get(p["id"], {"skor": 0.0, "porsi": 0.0, "n_tetangga": 0})
            b["knn"] = {**k, "bobot": round(w, 4), "n_kasus": len(kasus or []), "k": n_tetangga}
            b["skor"] = round((1 - w) * hybrid + w * k["skor"], 4)
        else:
            b["skor"] = round(hybrid, 4)
        baris.append(b)
    # Seri diputus dengan skor KBF, lalu leximin derajat predikat fuzzy
    # (fuzzy.leximin; kosong untuk metode bobot), lalu id supaya deterministik.
    baris.sort(key=lambda b: (-b["skor"], -b["kbf"]["skor"],
                              [-x for x in b["kbf"].get("fuzzy", {}).get("leximin", [])], b["profesi_id"]))
    for i, b in enumerate(baris, start=1):
        b["peringkat"] = i
    return baris, tersaring


def rekomendasi(profil: ProfilPengguna, kb: BasisPengetahuan,
                konfig: Konfigurasi = Konfigurasi(), kasus: list[Kasus] | None = None,
                lowongan: IndeksKasus | None = _BAWAAN) -> dict:
    semua, tersaring = peringkat(profil, kb, konfig, kasus, lowongan)
    nama = kb.nama_skill()
    teratas = []
    for b in semua[: konfig.top_n]:
        p = kb.cari_profesi(b["profesi_id"])
        teratas.append({
            **b,
            "kode_holland": p["kode_holland"],
            "gaji_min": p["gaji_min"],
            "gaji_maks": p["gaji_maks"],
            "pola_kerja": p["pola_kerja"],
            "pengalaman_min_tahun": p["pengalaman_min_tahun"],
            "kesenjangan": kesenjangan_skill(profil.skill, kb.skill_profesi(p["id"]), nama),
            "alasan": susun_alasan(profil, p, b, {x["kode"]: x["nama"] for x in kb.bidang}),
        })
    return {
        "konfigurasi": asdict(konfig),
        "kode_holland": kode_holland(profil.riasec),
        "n_lolos": len(semua),
        "n_tersaring": len(tersaring),
        "rekomendasi": teratas,
        "peringkat_lengkap": [
            {k: b[k] for k in ("peringkat", "profesi_id", "nama", "sektor", "skor")} | {
                "skor_kbf": b["kbf"]["skor"], "skor_cbf": b["cbf"]["skor"], "skor_skill": b["skor_skill"],
                **({"skor_knn_lowongan": b["knn_lowongan"]["skor"]} if "knn_lowongan" in b else {}),
                **({"skor_knn": b["knn"]["skor"]} if "knn" in b else {}),
                **_ringkas(kb.cari_profesi(b["profesi_id"]))}
            for b in semua
        ],
        "tersaring": tersaring,
    }


def _ringkas(p: dict) -> dict:
    """Data kartu profesi di daftar."""
    return {k: p[k] for k in ("gaji_min", "gaji_maks", "pola_kerja", "kode_holland", "deskripsi",
                              "senioritas", "pengalaman_min_tahun")}


def susun_alasan(profil: ProfilPengguna, profesi: dict, baris: dict,
                 nama_bidang: dict[str, str] | None = None) -> list[dict]:
    """Penjelasan singkat mengapa profesi ini muncul, dari komponen skornya.

    Tiap alasan bernada "cocok" atau "perhatian", supaya antarmuka bisa
    membedakan kekuatan dari hal yang perlu diperhatikan.
    """
    k = baris["kbf"]["komponen"]
    kode = kode_holland(profil.riasec)
    nama_bidang = nama_bidang or {}
    alasan: list[dict] = []

    def tambah(nada: str, teks: str) -> None:
        alasan.append({"nada": nada, "teks": teks})

    f = baris["kbf"].get("fuzzy")
    if f and f["penentu"] and f["derajat"][f["penentu"]] < 0.5:
        i = list(f["derajat"]).index(f["penentu"])
        tambah("perhatian", f"Syarat yang paling menahan kecocokan profilmu: {f['kueri'][i]}, "
                            f"baru terpenuhi {round(f['derajat'][f['penentu']] * 100)}%.")

    sama = [h for h in kode if h in profesi["kode_holland"]]
    # Ambang 0,7: korelasi +0,4 ke atas, atau indeks Iachan dengan huruf pertama sama.
    # Dengan fuzzy, "sejalan" hanya bila predikat minat TINGGI juga terpenuhi setidaknya separuh,
    # supaya tidak bertentangan dengan alasan predikat penentu di atas.
    if k["riasec"] >= 0.7 and (not f or f["derajat"].get("minat", 1.0) >= 0.5):
        tambah("cocok", f"Minatmu ({kode}) sejalan dengan tipe minat profesi ini ({profesi['kode_holland']}).")
    elif sama:
        tambah("cocok", f"Sebagian minatmu ({', '.join(sama)}) cocok dengan tipe minat profesi ini ({profesi['kode_holland']}).")
    else:
        tambah("perhatian", f"Tipe minat profesi ini ({profesi['kode_holland']}) berbeda dari minatmu ({kode}).")

    if "bidang" in k:
        utama = max(profesi["bidang"], key=profesi["bidang"].get)
        if k["bidang"] >= 0.75:
            tambah("cocok", f"Kamu tertarik pada bidang kerja profesi ini ({nama_bidang.get(utama, utama)}).")
        elif k["bidang"] <= 0.4:
            tambah("perhatian", f"Minatmu pada bidang kerja profesi ini ({nama_bidang.get(utama, utama)}) rendah.")

    if k.get("kesiapan", 1) < 1:
        tambah("perhatian", f"Profesi ini umumnya meminta pengalaman minimal {profesi['pengalaman_min_tahun']} tahun. "
                            "Anggap sebagai tujuan jangka menengah.")

    cakupan = baris["cbf"]["cakupan"]
    if cakupan >= 0.5:
        tambah("cocok", f"Kamu sudah menguasai sekitar {round(cakupan * 100)}% bobot skill yang diminta.")
    elif cakupan > 0:
        tambah("perhatian", f"Skill-mu baru menutup sekitar {round(cakupan * 100)}% bobot yang diminta.")
    else:
        tambah("perhatian", "Belum ada skill-mu yang beririsan dengan profesi ini.")

    if profil.ekspektasi_gaji > 0:
        if k["finansial"] >= 1:
            tambah("cocok", "Ekspektasi gajimu terpenuhi oleh rentang gaji profesi ini.")
        elif k["finansial"] <= 0:
            tambah("perhatian", "Ekspektasi gajimu melebihi rentang gaji profesi ini.")
    lokasi = catatan_lokasi(profil, profesi)
    if lokasi:
        tambah("cocok" if profil.bersedia_relokasi else "perhatian", lokasi)
    low = baris.get("knn_lowongan")
    if low and low["n_tetangga"] > 0:
        tambah("cocok", f"{low['n_tetangga']} dari {low['k']} lowongan nyata yang skill-nya paling mirip denganmu "
                        f"adalah lowongan {profesi['nama']}.")
    knn = baris.get("knn")
    if knn and knn["n_tetangga"] > 0:
        tambah("cocok", f"{knn['n_tetangga']} dari {knn['k']} profesional yang paling mirip denganmu "
                        f"bekerja sebagai {profesi['nama']}.")
    if profil.punya_tanggungan and profesi["stabilitas"] >= 0.85:
        tambah("cocok", "Pola kerjanya relatif stabil, sesuai dengan tanggungan keluargamu.")
    return alasan
