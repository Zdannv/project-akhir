"""Komponen collaborative filtering berbasis tetangga (app/knn.py)."""

import pytest

from app.hibrida import Konfigurasi, peringkat, rekomendasi
from app.kb import muat_kb
from app.kbf import ProfilPengguna
from app.knn import IndeksKasus, Kasus, bobot_campur, idf, kemiripan, skor_knn, tetangga

RIASEC = "RIASEC"


def profil(skill, riasec=None):
    return ProfilPengguna(riasec=riasec or {t: 0.5 for t in RIASEC}, rank_pendidikan=6, domisili="Jakarta",
                          bersedia_relokasi=True, ekspektasi_gaji=0, punya_tanggungan=False, skill=skill)


KASUS_LOWONGAN = [
    Kasus("C001", {"SK002": 2, "SK016": 2, "SK020": 2}),
    Kasus("C001", {"SK002": 2, "SK003": 2, "SK016": 2}),
    Kasus("C002", {"SK001": 2, "SK015": 2, "SK038": 2}),
    Kasus("C009", {"SK001": 2, "SK015": 2, "SK059": 2}),
    Kasus("C022", {"SK002": 2, "SK015": 2}),
]


@pytest.fixture(scope="module")
def kb():
    return muat_kb()


def test_idf_menurunkan_skill_umum():
    kasus = [Kasus("A", {"git": 2, "x": 2}), Kasus("B", {"git": 2, "y": 2}), Kasus("C", {"git": 2})]
    b = idf(kasus)
    assert b["git"] < b["x"] == b["y"]


def test_kemiripan_skill_identik_satu():
    kasus = [Kasus("A", {"x": 2, "y": 3}), Kasus("B", {"z": 1})]
    assert kemiripan(profil({"x": 2, "y": 3}), kasus[0], idf(kasus)) == pytest.approx(1.0)
    assert kemiripan(profil({"x": 2, "y": 3}), kasus[1], idf(kasus)) == 0.0


def test_kemiripan_memakai_minat_kalau_ada():
    riasec = {"R": 0.1, "I": 0.9, "A": 0.2, "S": 0.3, "E": 0.2, "C": 0.6}
    sama = Kasus("A", {"x": 2}, riasec=riasec)
    lawan = Kasus("A", {"x": 2}, riasec={t: 1 - v for t, v in riasec.items()})
    b = idf([sama, lawan])
    p = profil({"x": 2}, riasec)
    assert kemiripan(p, sama, b) == pytest.approx(1.0)
    assert kemiripan(p, lawan, b) == pytest.approx(0.5)     # skill sama, minat berlawanan


def test_skor_knn_suara_tetangga():
    kasus = [Kasus("A", {"x": 3, "y": 2}), Kasus("A", {"x": 3}), Kasus("B", {"y": 3, "z": 3}), Kasus("C", {"q": 2})]
    s = skor_knn(profil({"x": 3, "y": 1}), kasus, k=3)
    assert s["A"]["skor"] == 1.0 and s["A"]["n_tetangga"] == 2
    assert 0 < s["B"]["skor"] < 1 and "C" not in s
    assert skor_knn(profil({}), kasus) == {}


def test_bobot_campur_menyusut():
    assert bobot_campur(0) == 0.0
    assert bobot_campur(10, 0.3, 30) < bobot_campur(100, 0.3, 30) < 0.3
    assert bobot_campur(5, 0.4, 0) == 0.4


def test_tanpa_kasus_sama_dengan_hybrid(kb):
    p = profil({"SK001": 3, "SK015": 2})
    a, _ = peringkat(p, kb, Konfigurasi())
    b, _ = peringkat(p, kb, Konfigurasi(), kasus=[])
    assert [x["skor"] for x in a] == [x["skor"] for x in b] and "knn" not in a[0]


def test_kasus_menggeser_peringkat_ke_profesi_tetangga(kb):
    p = profil({"SK001": 3, "SK015": 2})
    awal, _ = peringkat(p, kb, Konfigurasi())
    target = awal[-1]["profesi_id"]                      # profesi peringkat terakhir
    kasus = [Kasus(target, {"SK001": 3, "SK015": 2})] * 20
    akhir, _ = peringkat(p, kb, Konfigurasi(gamma_knn=0.9, kappa_knn=0), kasus=kasus)
    pos = next(b for b in akhir if b["profesi_id"] == target)
    assert pos["peringkat"] < awal[-1]["peringkat"]
    assert pos["knn"]["n_tetangga"] == 10 and pos["knn"]["bobot"] == 0.9


def test_indeks_kasus_sama_dengan_tetangga_biasa():
    p = profil({"SK001": 3, "SK015": 2, "SK002": 1})
    cepat = IndeksKasus(KASUS_LOWONGAN).tetangga(p.skill, 4)
    biasa = tetangga(p, KASUS_LOWONGAN, 4)
    assert [(round(s, 9), c) for s, c in cepat] == [(round(s, 9), c) for s, c in biasa]


def test_indeks_kasus_tanpa_skill_bersama_kosong():
    assert IndeksKasus(KASUS_LOWONGAN).skor({"SK300": 3}, 5) == {}


def test_beta_nol_sama_dengan_tanpa_lowongan(kb):
    p = profil({"SK001": 3, "SK015": 2})
    indeks = IndeksKasus(KASUS_LOWONGAN)
    a, _ = peringkat(p, kb, Konfigurasi(beta_lowongan=0.0), lowongan=indeks)
    b, _ = peringkat(p, kb, Konfigurasi(), lowongan=None)
    assert [x["skor"] for x in a] == [x["skor"] for x in b] and "knn_lowongan" not in a[0]


def test_lowongan_menggeser_sisi_skill(kb):
    p = profil({"SK001": 3, "SK015": 2, "SK059": 2})
    indeks = IndeksKasus([Kasus("C035", {"SK001": 2, "SK015": 2, "SK059": 2})] * 20)
    awal, _ = peringkat(p, kb, Konfigurasi(), lowongan=None)
    akhir, _ = peringkat(p, kb, Konfigurasi(beta_lowongan=0.8), lowongan=indeks)
    pos = lambda daftar: next(b for b in daftar if b["profesi_id"] == "C035")  # noqa: E731
    assert pos(akhir)["peringkat"] < pos(awal)["peringkat"]
    assert pos(akhir)["knn_lowongan"]["skor"] == 1.0 and pos(akhir)["knn_lowongan"]["n_tetangga"] == 20
    b = pos(akhir)
    assert b["skor_skill"] == round(0.2 * b["cbf"]["skor"] + 0.8, 4)


def test_alasan_menyebut_lowongan(kb):
    p = profil({"SK001": 3, "SK015": 2, "SK059": 2})
    indeks = IndeksKasus([Kasus("C009", {"SK001": 2, "SK015": 2, "SK059": 2})] * 20)
    h = rekomendasi(p, kb, Konfigurasi(beta_lowongan=0.9), lowongan=indeks)
    de = next(r for r in h["rekomendasi"] if r["profesi_id"] == "C009")
    assert any("lowongan nyata" in a["teks"] for a in de["alasan"])
