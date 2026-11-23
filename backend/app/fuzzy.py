"""Tahap 2a — Knowledge-Based Filtering dengan fuzzy query model Tahani.

Basis pengetahuan diperlakukan sebagai basis data profesi biasa (crisp): tiap
profesi punya gaji, syarat pengalaman, indeks stabilitas, profil minat RIASEC,
dan bobot bidang kerja. Jawaban pengguna TIDAK dicocokkan secara tegas
("gaji >= 8 juta", "pengalaman = 0") karena batas tegas membuat profesi yang
hampir memenuhi dibuang sama sekali. Sebagai gantinya jawaban diterjemahkan
menjadi kueri berbahasa (linguistik), misalnya

    kecocokan minat TINGGI  AND  minat bidang TINGGI
    AND  gaji (SEDANG OR TINGGI)  AND  syarat pengalaman PEMULA
    AND  stabilitas (SEDANG OR TINGGI)            <- hanya bila ada tanggungan

lalu dijawab dengan model Tahani (Tahani, 1977; Kusumadewi & Purnomo, 2010):

  1. Fuzzifikasi. Tiap atribut dipetakan ke himpunan fuzzy RENDAH / SEDANG /
     TINGGI dengan fungsi keanggotaan bahu kiri, segitiga, dan bahu kanan.
  2. Derajat keanggotaan tiap predikat untuk tiap profesi. OR = maksimum.
  3. Fire strength = AND seluruh predikat = minimum (t-norm Zadeh).
  4. Profesi diurutkan menurut fire strength; inilah skor KBF (0 - 1) yang
     kemudian digabung dengan CBF dan kNN di hibrida.py.

Predikat yang datanya tidak ada (isian lama tanpa minat bidang, ekspektasi gaji
tidak diisi, tidak menanggung keluarga) tidak ikut kueri. Penyaring mutlak
pendidikan tetap tegas (kbf.saring): syarat ijazah memang aturan, bukan
preferensi.

Batas himpunan fuzzy disusun dari sebaran data di basis pengetahuan (lihat
komentar tiap variabel) dan dicatat lengkap di docs/keputusan-desain.md.
"""

from __future__ import annotations

from dataclasses import dataclass

RENDAH, SEDANG, TINGGI = "RENDAH", "SEDANG", "TINGGI"
TINGKAT = (RENDAH, SEDANG, TINGGI)


# ── Fungsi keanggotaan ──────────────────────────────────────────────────────
def bahu_kiri(x: float, a: float, b: float) -> float:
    """1 sampai a, turun linear, 0 mulai b."""
    if x <= a:
        return 1.0
    if x >= b:
        return 0.0
    return (b - x) / (b - a)


def bahu_kanan(x: float, a: float, b: float) -> float:
    """0 sampai a, naik linear, 1 mulai b."""
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    return (x - a) / (b - a)


def segitiga(x: float, a: float, b: float, c: float) -> float:
    """0 di a, puncak 1 di b, 0 lagi di c."""
    if x <= a or x >= c:
        return 0.0
    return (x - a) / (b - a) if x <= b else (c - x) / (c - b)


@dataclass(frozen=True)
class Variabel:
    """Variabel linguistik tiga himpunan: RENDAH (bahu kiri), SEDANG (segitiga),
    TINGGI (bahu kanan), dengan tiga titik a < b < c.

        RENDAH  1 sampai a, 0 di b
        SEDANG  0 di a, 1 di b, 0 di c
        TINGGI  0 di b, 1 mulai c
    """

    nama: str
    satuan: str
    a: float
    b: float
    c: float
    label: tuple[str, str, str] = TINGKAT

    def derajat(self, x: float) -> dict[str, float]:
        return {
            RENDAH: bahu_kiri(x, self.a, self.b),
            SEDANG: segitiga(x, self.a, self.b, self.c),
            TINGGI: bahu_kanan(x, self.b, self.c),
        }

    def tingkat(self, x: float) -> str:
        """Himpunan dengan derajat terbesar (untuk menerjemahkan jawaban pengguna)."""
        d = self.derajat(x)
        return max(TINGKAT, key=lambda t: (d[t], -TINGKAT.index(t)))

    def nama_tingkat(self, t: str) -> str:
        return self.label[TINGKAT.index(t)]


# Kecocokan minat = korelasi profil RIASEC dipetakan ke 0 - 1 (kbf.kongruensi_korelasi):
# 0,5 = tak berkorelasi, 0,6 = korelasi +0,2, 0,8 = +0,6, 1 = sama persis.
# Hampir semua profesi TI berkode mirip (I dan C dominan), jadi korelasinya
# berkumpul di atas 0,8. TINGGI baru penuh di korelasi sempurna supaya derajatnya
# tetap membedakan profesi-profesi itu; batas yang lebih rendah membuat banyak
# profesi sama-sama berderajat 1 (uji kepekaan di docs/hasil-evaluasi.md A.10).
MINAT = Variabel("Kecocokan minat (RIASEC)", "0 - 1", 0.6, 0.8, 1.0)
# Minat bidang dari skala Likert 1 - 5 yang dinormalkan ke 0 - 1:
# 0,25 = "kurang tertarik", 0,5 = "biasa", 0,75 = "tertarik".
BIDANG = Variabel("Minat bidang kerja", "0 - 1", 0.25, 0.5, 0.75)
# Gaji tengah profesi (juta rupiah per bulan). 35 profesi berkisar 4,5 - 25 juta;
# kuartil bawah 9, median 10,5, kuartil atas 17,5 juta.
GAJI = Variabel("Gaji", "juta rupiah/bulan", 8.0, 12.0, 18.0)
# Syarat pengalaman minimum profesi dan pengalaman pengguna (tahun).
PENGALAMAN = Variabel("Pengalaman", "tahun", 0.0, 1.5, 3.0, ("PEMULA", "MENENGAH", "SENIOR"))
# Indeks stabilitas profesi (0,49 - 1,0; lihat bangun_kb.py).
STABILITAS = Variabel("Stabilitas kerja", "0 - 1", 0.6, 0.75, 0.9)

VARIABEL = {"minat": MINAT, "bidang": BIDANG, "gaji": GAJI, "pengalaman": PENGALAMAN, "stabilitas": STABILITAS}


# ── Kueri ───────────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Predikat:
    """Satu syarat kueri: <variabel> IS (t1 OR t2 ...)."""

    kunci: str                # kunci VARIABEL sekaligus kunci komponen di keluaran
    tingkat: tuple[str, ...]

    def syarat(self) -> str:
        v = VARIABEL[self.kunci]
        return " OR ".join(v.nama_tingkat(t) for t in self.tingkat)

    def teks(self) -> str:
        isi = self.syarat()
        return f"{VARIABEL[self.kunci].nama} {isi if len(self.tingkat) == 1 else '(' + isi + ')'}"

    def derajat(self, x: float) -> float:
        d = VARIABEL[self.kunci].derajat(x)
        return max(d[t] for t in self.tingkat)


# Nama komponen KBF lama -> predikat fuzzy yang setara (untuk ablasi "tanpa_<komponen>").
SETARA = {"riasec": "minat", "bidang": "bidang", "kesiapan": "pengalaman", "finansial": "gaji",
          "stabilitas": "stabilitas"}


def susun_kueri(profil, tanpa: tuple[str, ...] = ()) -> list[Predikat]:
    """Menerjemahkan jawaban pengguna menjadi kueri fuzzy (gabungan AND).

    * Minat dan minat bidang: selalu TINGGI; yang dicari profesi yang paling
      sesuai minat.
    * Gaji: tingkat ekspektasi pengguna atau lebih tinggi. Ekspektasi 10 juta
      (SEDANG) -> gaji SEDANG OR TINGGI. Tidak diisi -> tidak ikut kueri.
    * Pengalaman: syarat profesi pada tingkat pengalaman pengguna atau di
      bawahnya. Mahasiswa (0 tahun, PEMULA) -> syarat PEMULA.
    * Stabilitas: hanya bagi yang menanggung keluarga, SEDANG OR TINGGI.
    """
    kueri = [Predikat("minat", (TINGGI,))]
    if profil.bidang:
        kueri.append(Predikat("bidang", (TINGGI,)))
    if profil.ekspektasi_gaji > 0:
        t = GAJI.tingkat(profil.ekspektasi_gaji / 1e6)
        kueri.append(Predikat("gaji", TINGKAT[TINGKAT.index(t):]))
    if profil.pengalaman is not None:
        t = PENGALAMAN.tingkat(profil.pengalaman)
        kueri.append(Predikat("pengalaman", TINGKAT[: TINGKAT.index(t) + 1]))
    if profil.punya_tanggungan:
        kueri.append(Predikat("stabilitas", (SEDANG, TINGGI)))
    # Ablasi (evaluasi saja): buang predikat tertentu dari kueri.
    return [p for p in kueri if p.kunci not in tanpa]


def atribut(profil, profesi: dict, minat: float, bidang: float | None) -> dict[str, float | None]:
    """Nilai crisp tiap variabel untuk pasangan (pengguna, profesi)."""
    return {
        "minat": minat,
        "bidang": bidang,
        "gaji": profesi["gaji_median"] / 1e6,
        "pengalaman": profesi["pengalaman_min_tahun"],
        "stabilitas": profesi["stabilitas"],
    }


def fire_strength(kueri: list[Predikat], nilai: dict[str, float | None], tegas: bool = False) -> dict:
    """Derajat tiap predikat dan fire strength (AND = minimum).

    tegas=True adalah pembanding "kueri biasa" (SQL WHERE): tiap predikat hanya
    terpenuhi (1) atau tidak (0), dengan potongan alfa 0,5. Profesi yang hampir
    memenuhi diperlakukan sama dengan yang sama sekali tidak memenuhi.
    """
    derajat = {p.kunci: p.derajat(nilai[p.kunci]) for p in kueri if nilai.get(p.kunci) is not None}
    if tegas:
        derajat = {k: 1.0 if v >= 0.5 else 0.0 for k, v in derajat.items()}
    return {
        "skor": round(min(derajat.values()), 4) if derajat else 0.0,
        # Predikat dengan derajat terkecil: yang paling menahan skor profesi ini.
        "penentu": min(derajat, key=derajat.get) if derajat else None,
        "derajat": {k: round(v, 4) for k, v in derajat.items()},
        "nilai": {k: round(nilai[k], 4) for k in derajat},
        "syarat": {p.kunci: p.syarat() for p in kueri if p.kunci in derajat},
        "kueri": [p.teks() for p in kueri if p.kunci in derajat],
    }
