"""Kasus berlabel untuk kNN dari dataset lowongan publik.

Tiga dataset lowongan dari Hugging Face, diunduh sebagai parquet tanpa login
(data mentah disimpan di luar repositori, ~300 MB):

  djinni            lang-uk/recruitment-dataset-job-descriptions-english
                    141.897 lowongan IT dari Djinni, 2020 - 2023, lisensi MIT
                    (Drushchak & Romanyshyn, UNLP 2024)
  linkedin2023      xanderios/linkedin-job-postings
                    33.246 lowongan LinkedIn lintas industri, Agustus - November
                    2023, lisensi MIT
  jobstreet_my2025  seemarn/jobstreet
                    9.566 lowongan Jobstreet Malaysia, Maret - Mei 2025

Judul lowongan dipetakan ke 35 profesi (app.lowongan.profesi_dari_judul_lengkap),
skill diekstrak dari judul + deskripsi dengan pola nama dan alias skill basis
pengetahuan (app.lowongan.pola_skill). Lowongan yang menyebut kurang dari tiga
skill dibuang, begitu pula duplikat (judul dan himpunan skill yang sama).

Keluaran:
  data/kb/kasus_lowongan.json
      kasus kNN di aplikasi: Djinni + LinkedIn 2023, paling banyak --per-profesi
      lowongan per profesi (acak, seed tetap) supaya profesi yang lowongannya
      melimpah (Backend, QA) tidak mendominasi suara tetangga
  data/validasi_lowongan/jobstreet_my2025.json
      uji eksternal: semua lowongan Jobstreet Malaysia yang terpetakan. Tidak
      pernah menjadi kasus kNN, jadi menguji data dari negara dan tahun lain.
  <sumber>/terpetakan.json
      seluruh lowongan Djinni + LinkedIn 2023 yang terpetakan, untuk melatih
      model di ml/ (di luar repositori)

Jalankan:  python scripts/olah_lowongan_publik.py [--sumber ~/Downloads/dataset_lowongan_publik]
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pyarrow.parquet as pq  # noqa: E402

from app.kb import AKAR, muat_kb  # noqa: E402
from app.lowongan import pola_skill, profesi_dari_judul_lengkap, skill_dari_teks  # noqa: E402

SUMBER_BAWAAN = Path.home() / "Downloads" / "dataset_lowongan_publik"
KELUARAN_KASUS = AKAR / "data" / "kb" / "kasus_lowongan.json"
KELUARAN_UJI = AKAR / "data" / "validasi_lowongan" / "jobstreet_my2025.json"

# berkas, kolom (id, judul, teks..., tanggal), apakah lintas industri
DATASET = {
    "djinni": ("djinni.parquet", ("id", "Position", ("Long Description",), "Published"), False),
    "linkedin2023": ("linkedin.parquet", ("job_id", "title", ("description", "skills_desc"), "listed_time"), True),
    "jobstreet_my2025": ("jobstreet.parquet", ("job_id", "job_title", ("descriptions",), "listingDate"), True),
}
RUJUKAN = {
    "djinni": "https://huggingface.co/datasets/lang-uk/recruitment-dataset-job-descriptions-english",
    "linkedin2023": "https://huggingface.co/datasets/xanderios/linkedin-job-postings",
    "jobstreet_my2025": "https://huggingface.co/datasets/seemarn/jobstreet",
}


def baca(folder: Path, nama: str, pola) -> list[dict]:
    berkas, (kol_id, kol_judul, kol_teks, kol_tgl), lintas = DATASET[nama]
    tabel = pq.read_table(folder / berkas, columns=[kol_id, kol_judul, *kol_teks, kol_tgl]).to_pylist()
    hasil, terlihat = [], set()
    for r in tabel:
        judul = str(r[kol_judul] or "").strip()
        pid = profesi_dari_judul_lengkap(judul, lintas)
        if not pid:
            continue
        teks = "\n".join(str(r[k] or "") for k in kol_teks)
        skill = sorted(skill_dari_teks(f"{judul}\n{teks}", pola))
        if len(skill) < 3:
            continue
        kunci = (judul.lower(), tuple(skill))
        if kunci in terlihat:
            continue
        terlihat.add(kunci)
        hasil.append({"profesi_id": pid, "skill": skill, "sumber": nama, "judul": judul[:120]})
    return hasil


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--sumber", default=str(SUMBER_BAWAAN), help="folder berkas parquet mentah")
    ap.add_argument("--per-profesi", type=int, default=200)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()

    kb = muat_kb()
    pola = pola_skill(kb)
    folder = Path(a.sumber).expanduser()
    data = {nama: baca(folder, nama, pola) for nama in DATASET}
    for nama, d in data.items():
        print(f"{nama}: {len(d)} lowongan terpetakan")

    per = defaultdict(list)
    for x in data["djinni"] + data["linkedin2023"]:
        per[x["profesi_id"]].append(x)
    acak = random.Random(a.seed)
    kasus = []
    for p in kb.profesi:
        semua = per[p["id"]]
        kasus += acak.sample(semua, min(a.per_profesi, len(semua)))

    meta = {
        "dibuat": date.today().isoformat(),
        "per_profesi_maks": a.per_profesi,
        "seed": a.seed,
        "minimal_skill": 3,
        "sumber": {n: RUJUKAN[n] for n in ("djinni", "linkedin2023")},
        "terpetakan": {n: len(data[n]) for n in ("djinni", "linkedin2023")},
        "terpetakan_per_profesi": dict(sorted(Counter(x["profesi_id"] for x in data["djinni"] + data["linkedin2023"]).items())),
        "kasus_per_profesi": dict(sorted(Counter(x["profesi_id"] for x in kasus).items())),
    }
    # Judul tidak dipakai mesin; disimpan supaya kasus bisa diperiksa manual.
    KELUARAN_KASUS.write_text(json.dumps({"meta": meta, "kasus": kasus}, ensure_ascii=False, separators=(",", ":")),
                              encoding="utf-8")
    # Dataset Jobstreet tidak mencantumkan lisensi, jadi yang disimpan hanya hasil
    # olahan (profesi dan id skill), tanpa teks lowongannya.
    uji = [{"profesi_id": x["profesi_id"], "skill": x["skill"]} for x in data["jobstreet_my2025"]]
    KELUARAN_UJI.write_text(json.dumps({"meta": {"dibuat": meta["dibuat"], "sumber": RUJUKAN["jobstreet_my2025"]},
                                        "kasus": uji}, ensure_ascii=False, separators=(",", ":")),
                            encoding="utf-8")
    # Seluruh lowongan terpetakan (tanpa batas per profesi) untuk melatih model di ml/.
    # Ukurannya puluhan MB, jadi disimpan di samping data mentah, di luar repositori.
    semua = data["djinni"] + data["linkedin2023"]
    (folder / "terpetakan.json").write_text(json.dumps(semua, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"-> {folder / 'terpetakan.json'}: {len(semua)} lowongan untuk pelatihan")
    print(f"-> {KELUARAN_KASUS.relative_to(AKAR)}: {len(kasus)} kasus, {len(meta['kasus_per_profesi'])} profesi")
    print(f"-> {KELUARAN_UJI.relative_to(AKAR)}: {len(data['jobstreet_my2025'])} kasus uji")


if __name__ == "__main__":
    main()
