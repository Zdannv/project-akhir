"""Uji fuzzy query Tahani (app/fuzzy.py) dan pemakaiannya sebagai skor KBF."""

import pytest

from app import fuzzy
from app.hibrida import Konfigurasi, peringkat
from app.kb import muat_kb
from app.kbf import ProfilPengguna, kongruensi_korelasi, minat_bidang, skor_kbf

KB = muat_kb()


def profil(**ubah) -> ProfilPengguna:
    dasar = dict(riasec={"R": 0.3, "I": 0.9, "A": 0.4, "S": 0.3, "E": 0.3, "C": 0.8}, rank_pendidikan=4,
                 domisili="Jakarta", bersedia_relokasi=True, ekspektasi_gaji=0, punya_tanggungan=False,
                 skill={}, bidang=None, pengalaman=None)
    return ProfilPengguna(**(dasar | ubah))


def test_fungsi_keanggotaan():
    assert fuzzy.bahu_kiri(1, 2, 4) == 1 and fuzzy.bahu_kiri(3, 2, 4) == 0.5 and fuzzy.bahu_kiri(5, 2, 4) == 0
    assert fuzzy.bahu_kanan(1, 2, 4) == 0 and fuzzy.bahu_kanan(3, 2, 4) == 0.5 and fuzzy.bahu_kanan(5, 2, 4) == 1
    assert fuzzy.segitiga(2, 2, 4, 6) == 0 and fuzzy.segitiga(3, 2, 4, 6) == 0.5 and fuzzy.segitiga(4, 2, 4, 6) == 1
    # Tiga himpunan saling menutup: jumlah derajat selalu 1 di dalam rentang.
    for x in (8, 9.5, 12, 14, 18, 25):
        assert sum(fuzzy.GAJI.derajat(x).values()) == pytest.approx(1.0)
    assert fuzzy.GAJI.tingkat(5) == "RENDAH" and fuzzy.GAJI.tingkat(13) == "SEDANG" and fuzzy.GAJI.tingkat(20) == "TINGGI"


def test_susun_kueri():
    assert [p.kunci for p in fuzzy.susun_kueri(profil())] == ["minat"]
    k = fuzzy.susun_kueri(profil(bidang={"WEB": 1.0}, pengalaman=0, ekspektasi_gaji=13_000_000, punya_tanggungan=True))
    assert {p.kunci: p.tingkat for p in k} == {
        "minat": ("TINGGI",), "bidang": ("TINGGI",), "gaji": ("SEDANG", "TINGGI"),
        "pengalaman": ("RENDAH",), "stabilitas": ("SEDANG", "TINGGI")}
    assert k[2].teks() == "Gaji (SEDANG OR TINGGI)" and k[3].teks() == "Pengalaman PEMULA"
    # Pengalaman 5 tahun (SENIOR): semua syarat pengalaman diterima.
    p = next(p for p in fuzzy.susun_kueri(profil(pengalaman=5)) if p.kunci == "pengalaman")
    assert p.tingkat == ("RENDAH", "SEDANG", "TINGGI") and p.derajat(3) == 1.0


def minat_dari(p: dict) -> dict[str, float]:
    return {t: (v - 1) / 6 for t, v in p["riasec"].items()}


def test_fire_strength_adalah_minimum():
    pm = KB.cari_profesi("C023")   # IT Project Manager: minimal 3 tahun
    pr = profil(riasec=minat_dari(pm), bidang={b["kode"]: 1.0 for b in KB.bidang}, pengalaman=0,
                ekspektasi_gaji=13_000_000)
    h = skor_kbf(pr, pm)
    assert h["metode"] == "fuzzy" and "bobot" not in h
    f = h["fuzzy"]
    assert h["skor"] == min(f["derajat"].values()) == f["derajat"][f["penentu"]]
    assert f["penentu"] == "pengalaman" and h["skor"] == 0.0   # syarat SENIOR, pengguna PEMULA
    # Nilai crisp sama dengan yang dihitung komponen KBF.
    assert f["nilai"]["minat"] == pytest.approx(kongruensi_korelasi(pr.riasec, pm["riasec"]), abs=1e-4)
    assert f["nilai"]["bidang"] == pytest.approx(minat_bidang(pr.bidang, pm["bidang"]), abs=1e-4)


def test_kueri_tegas_hanya_nol_atau_satu():
    pr = profil(ekspektasi_gaji=13_000_000)
    for p in KB.profesi:
        assert set(skor_kbf(pr, p, metode="tegas")["fuzzy"]["derajat"].values()) <= {0.0, 1.0}


def test_ablasi_membuang_predikat():
    pm = KB.cari_profesi("C023")
    pr = profil(riasec=minat_dari(pm), pengalaman=0)
    assert "pengalaman" not in skor_kbf(pr, pm, skema="tanpa_kesiapan")["fuzzy"]["derajat"]
    assert skor_kbf(pr, pm, skema="tanpa_kesiapan")["skor"] > skor_kbf(pr, pm)["skor"]


def test_fuzzy_tidak_membuang_yang_hampir_memenuhi():
    """Batas tegas 'gaji >= ekspektasi' membuang profesi bergaji sedikit di bawahnya;
    fuzzy memberi derajat antara."""
    pr = profil(ekspektasi_gaji=13_000_000)   # SEDANG
    g = {p["id"]: skor_kbf(pr, p)["fuzzy"]["derajat"]["gaji"] for p in KB.profesi}
    assert 0 < g["C006"] < 1  # gaji tengah 8,5 juta: hampir SEDANG, tidak nol
    assert g["C024"] == 0     # IT Support, 5,25 juta: RENDAH penuh


def test_hibrida_memakai_fuzzy():
    pr = profil(bidang={b["kode"]: 0.25 for b in KB.bidang} | {"DATA": 1.0}, pengalaman=0,
                skill={"SK015": 3, "SK001": 2})
    semua, _ = peringkat(pr, KB, Konfigurasi())
    assert all(b["kbf"]["metode"] == "fuzzy" for b in semua)
    lama, _ = peringkat(pr, KB, Konfigurasi(metode_kbf="bobot"))
    assert all("bobot" in b["kbf"] for b in lama)
    with pytest.raises(ValueError):
        Konfigurasi(metode_kbf="acak")
