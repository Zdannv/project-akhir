"""Roadmap skill menuju profesi tujuan, dengan simulasi skor.

Setelah pengguna memilih satu profesi sebagai tujuan, skill profesi itu yang
belum dikuasai disusun menjadi tiga tahap berdasarkan data yang sama dengan
yang dipakai CBF:

    Fondasi     skill wajib
    Penguatan   skill pilihan dengan bobot di atas atau sama dengan median
    Pelengkap   skill pilihan sisanya

Pengguna bisa mencentang skill yang sudah (atau akan) dipelajari. Centang itu
TIDAK mengubah profil maupun rekomendasi yang tersimpan — data pengujian harus
tetap mencerminkan jawaban asli. Ia hanya dipakai untuk menghitung proyeksi:
"kalau skill ini sudah kukuasai, cakupan, skor, dan peringkatku jadi berapa?"

Ukuran kemajuannya adalah CAKUPAN (porsi bobot skill profesi yang dikuasai),
karena ia selalu naik saat skill bertambah. Skor cosine tidak dijamin begitu:
ia mengukur kemiripan arah, jadi skill berbobot kecil bisa sedikit
menurunkannya. Skor dan peringkat proyeksi tetap ditampilkan apa adanya.

Di dalam tiap tahap, skill diurutkan dari yang menjadi dasar ke yang dibangun
di atasnya (LAPIS), baru kemudian menurut bobot. Basis pengetahuan tidak
mencatat prasyarat per skill, jadi urutan ini memakai kategori skill:
bahasa pemrograman dan konsep dasar dulu, lalu bidang inti, lalu framework
dan alat yang memakainya. Soft skill diletakkan terakhir karena dilatih
bersamaan, bukan berurutan.

Estimasi jam belajar juga per kategori (ESTIMASI_JAM): perkiraan kasar
belajar mandiri sampai tingkat menengah, untuk memberi gambaran beban,
bukan janji. Antarmuka menyebutnya "perkiraan".
"""

from __future__ import annotations

import statistics
from dataclasses import replace

from .hibrida import Konfigurasi, peringkat
from .kb import BasisPengetahuan
from .kbf import ProfilPengguna
from .knn import Kasus

# Skill yang dicentang di roadmap dianggap dikuasai pada tingkat menengah.
TINGKAT_PROYEKSI = 2

# Urutan belajar per kategori skill: 0 dasar, 1 bidang inti, 2 framework dan
# alat yang dibangun di atasnya, 3 soft skill (dilatih bersamaan).
_LAPIS_DASAR = {"Programming Language", "Computer Science", "Version Control", "Networking",
                "Database", "Analysis", "Methodology", "Design"}
_LAPIS_ALAT = {"Backend Framework", "Frontend Framework", "Mobile Framework", "ML Framework",
               "AI Framework", "Data Science Library", "Cloud Platform", "DevOps", "Design Tool",
               "Data Tool", "Game Engine", "ML Infrastructure", "AI Infrastructure", "Project Tool",
               "ERP Platform", "ML Specialization"}
NAMA_LAPIS = ["Dasar", "Inti", "Framework & alat", "Soft skill"]

# Perkiraan jam belajar mandiri sampai tingkat menengah, per kategori.
ESTIMASI_JAM = {
    "Programming Language": 60, "Computer Science": 40, "Database": 30, "Networking": 30,
    "Cybersecurity": 35, "Data Science": 40, "Data Engineering": 35, "AI Technique": 40,
    "ML Specialization": 40, "Backend": 30, "Frontend": 30, "Mobile": 30, "Game Development": 35,
    "Blockchain": 30, "Infrastructure": 25, "IoT": 30, "Architecture": 30,
    "Backend Framework": 35, "Frontend Framework": 35, "Mobile Framework": 35, "ML Framework": 30,
    "AI Framework": 25, "Data Science Library": 20, "Cloud Platform": 30, "DevOps": 25,
    "ML Infrastructure": 25, "AI Infrastructure": 25, "Game Engine": 35, "ERP Platform": 30,
    "Testing": 20, "Design": 25, "Design Tool": 15, "Data Visualization": 15, "Data Tool": 15,
    "Analysis": 20, "Analytics": 15, "Methodology": 10, "Documentation": 10, "Product": 20,
    "Project Management": 20, "Project Tool": 8, "IT Support": 20, "Digital Marketing": 20,
    "Version Control": 8, "Soft Skill": 10,
}
ESTIMASI_BAKU = 20


def lapis(kategori: str, tipe: str) -> int:
    if tipe == "soft_skill" or kategori == "Soft Skill":
        return 3
    if kategori in _LAPIS_DASAR:
        return 0
    if kategori in _LAPIS_ALAT:
        return 2
    return 1


TAHAP = [
    ("pondasi", "Fondasi", "Skill wajib. Tanpa ini sulit melamar ke profesi ini."),
    ("penguatan", "Penguatan", "Skill pilihan yang paling sering diminta."),
    ("pelengkap", "Pelengkap", "Nilai tambah yang membedakanmu dari pelamar lain."),
]


def susun(profil: ProfilPengguna, profesi_id: str, dicentang: set[str],
          kb: BasisPengetahuan, konfig: Konfigurasi = Konfigurasi(),
          kasus: list[Kasus] | None = None) -> dict:
    nama = kb.nama_skill()
    belajar = kb.belajar_skill()
    info = {sk["id"]: sk for sk in kb.skill}
    relasi = kb.skill_profesi(profesi_id)
    belum = [r for r in relasi if profil.skill.get(r["skill_id"], 0) == 0]
    pilihan = [r["bobot"] for r in belum if not r["wajib"]]
    ambang = statistics.median(pilihan) if pilihan else 0.0

    kelompok: dict[str, list[dict]] = {kode: [] for kode, _, _ in TAHAP}
    def kunci(r: dict) -> tuple:
        sk = info[r["skill_id"]]
        return (lapis(sk["kategori"], sk["tipe"]), -r["bobot"], nama[r["skill_id"]])

    for r in sorted(belum, key=kunci):
        kode = "pondasi" if r["wajib"] else "penguatan" if r["bobot"] >= ambang else "pelengkap"
        sk = info[r["skill_id"]]
        n_lapis = lapis(sk["kategori"], sk["tipe"])
        kelompok[kode].append({
            "skill_id": r["skill_id"], "nama": nama[r["skill_id"]], "wajib": r["wajib"],
            "bobot": r["bobot"], "dicentang": r["skill_id"] in dicentang,
            "belajar": belajar[r["skill_id"]],
            "kategori": sk["kategori"], "lapis": NAMA_LAPIS[n_lapis],
            "estimasi_jam": ESTIMASI_JAM.get(sk["kategori"], ESTIMASI_BAKU),
        })

    # Hanya centang yang memang bagian dari roadmap profesi ini yang dihitung.
    sah = {r["skill_id"] for r in belum} & dicentang
    # Skill berbobot 0 tidak membawa informasi kecocokan, jadi tidak ikut ke
    # vektor proyeksi (tetap dihitung sebagai kemajuan).
    berbobot = {r["skill_id"] for r in belum if r["bobot"] > 0} & sah
    awal = _posisi(profil, profesi_id, kb, konfig, kasus)
    proyeksi = _posisi(
        replace(profil, skill=profil.skill | dict.fromkeys(berbobot, TINGKAT_PROYEKSI)),
        profesi_id, kb, konfig, kasus,
    ) if berbobot else awal

    return {
        "tahap": [{"kode": kode, "nama": n, "keterangan": ket, "skill": kelompok[kode],
                   "estimasi_jam": sum(x["estimasi_jam"] for x in kelompok[kode]),
                   "sisa_jam": sum(x["estimasi_jam"] for x in kelompok[kode] if not x["dicentang"])}
                  for kode, n, ket in TAHAP if kelompok[kode]],
        "dikuasai": [{"skill_id": r["skill_id"], "nama": nama[r["skill_id"]], "wajib": r["wajib"]}
                     for r in relasi if profil.skill.get(r["skill_id"], 0) > 0],
        "progres": {"selesai": len(sah), "total": len(belum)},
        "awal": awal,
        "proyeksi": proyeksi,
    }


def _posisi(profil: ProfilPengguna, profesi_id: str, kb: BasisPengetahuan, konfig: Konfigurasi,
            kasus: list[Kasus] | None = None) -> dict | None:
    semua, _ = peringkat(profil, kb, konfig, kasus)
    b = next((b for b in semua if b["profesi_id"] == profesi_id), None)
    if b is None:
        return None
    return {"skor": b["skor"], "skor_cbf": b["cbf"]["skor"], "cakupan": b["cbf"]["cakupan"],
            "peringkat": b["peringkat"]}
