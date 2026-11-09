"""Tahap 2d — Collaborative filtering berbasis tetangga terdekat (user-based kNN).

KBF dan CBF menilai profesi dari pengetahuan yang disusun penulis: profil
minat, kebutuhan skill, syarat. Komponen ini menilai dari DATA: orang lain yang
profesinya sudah diketahui. Gagasannya sama dengan collaborative filtering
berbasis pengguna (Resnick dkk., 1994; Herlocker dkk., 1999): pengguna
mendapat rekomendasi dari pengguna lain yang paling mirip dengannya.

    kasus      orang berlabel: profesional yang mengisi profesi aktualnya dan
               merasa cocok dengannya (kecocokan >= 4), atau, di eksperimen,
               lowongan nyata (skill + profesi dari judulnya)
    kemiripan  sim(u, v) = cos_idf(skill)                   kalau v tanpa minat
                         = 1/2 cos_idf(skill) + 1/2 minat(u, v)  kalau ada
               cos_idf : cosine vektor tingkat skill x IDF. IDF menurunkan bobot
                         skill yang dimiliki hampir semua orang (Git, SQL), yang
                         tidak membedakan profesi.
               minat   : rata-rata kemiripan RIASEC ((korelasi + 1) / 2) dan
                         kemiripan minat bidang TI (cosine), yang tersedia.
    tetangga   k kasus dengan kemiripan tertinggi (sim > 0)
    skor(p)    jumlah sim tetangga berlabel p / jumlah sim seluruh tetangga,
               lalu dibagi skor profesi teratas, sehingga profesi yang paling
               banyak didukung tetangga bernilai 1.

Bobot di skor akhir menyusut menurut banyaknya kasus (shrinkage):

    w = gamma x n / (n + kappa)

Tanpa kasus w = 0 dan rekomendasi persis sama dengan hybrid KBF + CBF, jadi
komponen ini aman dipasang sebelum responden terkumpul (masalah cold start
collaborative filtering). Makin banyak profesional yang mengisi, makin besar
pengaruhnya, sampai mendekati gamma.

Sumber kasus kedua: LOWONGAN. Ribuan lowongan publik berlabel profesi
(scripts/olah_lowongan_publik.py) dipakai sebagai tetangga di sisi skill, jadi
kNN aktif sejak pengguna pertama tanpa menunggu responden. Lowongan tidak
memuat minat, sehingga kemiripannya hanya cos_idf skill. `IndeksKasus`
menghitungnya lewat indeks terbalik (skill -> kasus) supaya satu permintaan
tetap cepat di antara ribuan kasus; hasilnya sama persis dengan `tetangga`.
"""

from __future__ import annotations

import heapq
import json
import math
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache

from .cbf import TINGKAT_MAKS
from .kb import AKAR
from .kbf import ProfilPengguna

BERKAS_KASUS_LOWONGAN = AKAR / "data" / "kb" / "kasus_lowongan.json"

K_BAWAAN = 10
GAMMA_BAWAAN = 0.3
KAPPA_BAWAAN = 30.0
# Hanya profesional yang merasa profesinya cocok yang dijadikan contoh: profesi
# yang dijalani belum tentu yang paling cocok untuk orangnya.
MIN_KECOCOKAN = 4


@dataclass(frozen=True)
class Kasus:
    profesi_id: str
    skill: dict[str, int]
    riasec: dict[str, float] | None = None
    bidang: dict[str, float] | None = None


def idf(kasus: list[Kasus]) -> dict[str, float]:
    """IDF halus per skill: log((1 + N) / (1 + df)) + 1."""
    df: dict[str, int] = defaultdict(int)
    for k in kasus:
        for s in k.skill:
            df[s] += 1
    n = len(kasus)
    return {s: math.log((1 + n) / (1 + d)) + 1 for s, d in df.items()}


def _vektor(skill: dict[str, int], bobot_idf: dict[str, float]) -> dict[str, float]:
    # Skill yang tidak pernah muncul di kasus mana pun tidak bisa membedakan
    # tetangga, jadi tidak ikut.
    return {s: t / TINGKAT_MAKS * bobot_idf[s] for s, t in skill.items() if t > 0 and s in bobot_idf}


def _kosinus(a: dict[str, float], b: dict[str, float]) -> float:
    if not a or not b:
        return 0.0
    titik = sum(a[x] * b[x] for x in a.keys() & b.keys())
    if not titik:
        return 0.0
    return titik / (math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values())))


def _korelasi(a: dict[str, float], b: dict[str, float]) -> float:
    kunci = sorted(a.keys() & b.keys())
    xs, ys = [a[k] for k in kunci], [b[k] for k in kunci]
    if len(kunci) < 2:
        return 0.0
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if not sx or not sy:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / (sx * sy)


def kemiripan(profil: ProfilPengguna, kasus: Kasus, bobot_idf: dict[str, float],
              vektor_profil: dict[str, float] | None = None) -> float:
    u = vektor_profil if vektor_profil is not None else _vektor(profil.skill, bobot_idf)
    skill = _kosinus(u, _vektor(kasus.skill, bobot_idf))
    minat = []
    if kasus.riasec:
        minat.append((_korelasi(profil.riasec, kasus.riasec) + 1) / 2)
    if kasus.bidang and profil.bidang:
        minat.append(_kosinus(profil.bidang, kasus.bidang))
    if not minat:
        return skill
    return 0.5 * skill + 0.5 * sum(minat) / len(minat)


def tetangga(profil: ProfilPengguna, kasus: list[Kasus], k: int = K_BAWAAN,
             bobot_idf: dict[str, float] | None = None) -> list[tuple[float, Kasus]]:
    bobot_idf = bobot_idf if bobot_idf is not None else idf(kasus)
    u = _vektor(profil.skill, bobot_idf)
    skor = [(kemiripan(profil, c, bobot_idf, u), i) for i, c in enumerate(kasus)]
    # Indeks memutus seri supaya urutannya deterministik.
    skor.sort(key=lambda x: (-x[0], x[1]))
    return [(s, kasus[i]) for s, i in skor[:k] if s > 0]


def skor_knn(profil: ProfilPengguna, kasus: list[Kasus], k: int = K_BAWAAN,
             bobot_idf: dict[str, float] | None = None) -> dict[str, dict]:
    """Per profesi yang didukung tetangga: skor 0 - 1 dan banyak tetangganya.
    Profesi yang tidak muncul di antara tetangga tidak ada di hasil (skor 0)."""
    return _suara(tetangga(profil, kasus, k, bobot_idf))


def _suara(dekat: list[tuple[float, "Kasus"]]) -> dict[str, dict]:
    """Vote tetangga berbobot kemiripan, dinormalkan ke profesi teratas."""
    total = sum(s for s, _ in dekat)
    if not total:
        return {}
    suara: dict[str, float] = defaultdict(float)
    jumlah: dict[str, int] = defaultdict(int)
    for s, c in dekat:
        suara[c.profesi_id] += s
        jumlah[c.profesi_id] += 1
    puncak = max(suara.values())
    return {pid: {"skor": round(v / puncak, 4), "porsi": round(v / total, 4), "n_tetangga": jumlah[pid]}
            for pid, v in suara.items()}


def bobot_campur(n_kasus: int, gamma: float = GAMMA_BAWAAN, kappa: float = KAPPA_BAWAAN) -> float:
    """Porsi kNN di skor akhir, menyusut kalau kasusnya sedikit."""
    if n_kasus <= 0 or gamma <= 0:
        return 0.0
    return gamma * n_kasus / (n_kasus + kappa) if kappa > 0 else gamma


def kasus_dari_masukan(profesi_id: str, masukan: dict, riasec: dict[str, float]) -> Kasus:
    """Responden profesional sebagai kasus berlabel."""
    bidang = {k: (v - 1) / 4 for k, v in masukan["bidang"].items()} if masukan.get("bidang") else None
    return Kasus(profesi_id=profesi_id, skill=dict(masukan.get("skill", {})), riasec=riasec, bidang=bidang)


class IndeksKasus:
    """Kasus tanpa minat (lowongan) yang siap dicari tetangganya.

    Vektor skill x IDF tiap kasus dinormalkan sekali, lalu disimpan per skill
    (indeks terbalik). Cosine pengguna dengan sebuah kasus = jumlah perkalian
    pada skill yang sama, jadi hanya kasus yang berbagi skill yang dihitung.
    """

    def __init__(self, kasus: list[Kasus]):
        self.kasus = list(kasus)
        self.idf = idf(self.kasus)
        self._isi: dict[str, list[tuple[int, float]]] = defaultdict(list)
        self._memo: dict[tuple, dict[str, dict]] = {}
        for i, c in enumerate(self.kasus):
            v = _vektor(c.skill, self.idf)
            n = math.sqrt(sum(x * x for x in v.values()))
            for s, x in v.items():
                self._isi[s].append((i, x / n))

    def __len__(self) -> int:
        return len(self.kasus)

    def tetangga(self, skill: dict[str, int], k: int) -> list[tuple[float, Kasus]]:
        u = _vektor(skill, self.idf)
        nu = math.sqrt(sum(x * x for x in u.values()))
        if not nu:
            return []
        acc: dict[int, float] = defaultdict(float)
        for s, x in u.items():
            q = x / nu
            for i, y in self._isi[s]:
                acc[i] += q * y
        # Indeks memutus seri, sama seperti `tetangga`.
        dekat = heapq.nsmallest(k, acc.items(), key=lambda t: (-t[1], t[0]))
        return [(v, self.kasus[i]) for i, v in dekat if v > 0]

    def skor(self, skill: dict[str, int], k: int) -> dict[str, dict]:
        # Evaluasi dan simulasi roadmap memanggil profil yang sama berkali-kali
        # dengan konfigurasi berbeda; hasil kNN hanya bergantung pada skill dan k.
        kunci = (frozenset(skill.items()), k)
        if kunci not in self._memo:
            if len(self._memo) >= 4096:
                self._memo.clear()
            self._memo[kunci] = _suara(self.tetangga(skill, k))
        return self._memo[kunci]


def kasus_dari_berkas(data: dict) -> list[Kasus]:
    # Lowongan hanya menyebut skill, tanpa tingkat; dianggap tingkat menengah.
    return [Kasus(x["profesi_id"], {s: 2 for s in x["skill"]}) for x in data["kasus"]]


@lru_cache(maxsize=1)
def muat_indeks_lowongan() -> IndeksKasus | None:
    """Indeks kasus lowongan; None kalau berkasnya belum dibangun."""
    if not BERKAS_KASUS_LOWONGAN.exists():
        return None
    return IndeksKasus(kasus_dari_berkas(json.loads(BERKAS_KASUS_LOWONGAN.read_text(encoding="utf-8"))))
