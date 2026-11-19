"""Bandingkan model transformer hasil latih_transformer.py dengan CBF dan kNN.

Memakai probabilitas yang disimpan latih_transformer.py (prob_uji.json) dan
kode mesin backend untuk CBF dan kNN, pada tiga data uji yang sama:
  dalam             lipatan pertama kasus kNN; tetangga kNN = lipatan lainnya
  jobstreet_my2025  tetangga kNN = seluruh kasus
  linkedin_id2026   tetangga kNN = seluruh kasus
Skor transformer dinormalkan ke profesi teratas (prob / prob maksimum), sama
seperti skor kNN, lalu digabung dengan bobot tetap (tidak disetel pada data uji).
Uji McNemar Hit@1 dan Wilcoxon reciprocal rank terhadap konfigurasi aplikasi
sekarang (CBF + kNN, beta 0,5).

Jalankan:  python ml/banding.py ml/keluaran/<nama>
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR / "backend"))

from app.evaluasi import metrik_ci, uji_berpasangan  # noqa: E402
from app.hibrida import Konfigurasi, peringkat  # noqa: E402
from app.kb import RIASEC, muat_kb  # noqa: E402
from app.kbf import ProfilPengguna  # noqa: E402
from app.knn import IndeksKasus, kasus_dari_berkas  # noqa: E402

from latih_transformer import KASUS, lipatan  # noqa: E402

ACUAN = "CBF + kNN (aplikasi sekarang)"


def main() -> None:
    folder = Path(sys.argv[1])
    prob = json.loads((folder / "prob_uji.json").read_text(encoding="utf-8"))
    label = prob["label"]
    kb = muat_kb()
    data = json.loads(KASUS.read_text(encoding="utf-8"))
    kasus = kasus_dari_berkas(data)
    lip = lipatan([k.profesi_id for k in kasus], 5, 42)
    indeks = {"dalam": IndeksKasus([k for k, f in zip(kasus, lip) if f != 0]), "luar": IndeksKasus(kasus)}
    k_tetangga = Konfigurasi().k_lowongan

    def cbf(skill: list[str]) -> dict[str, float]:
        pr = ProfilPengguna(riasec={t: 0.5 for t in RIASEC}, rank_pendidikan=6, domisili="Jakarta",
                            bersedia_relokasi=True, ekspektasi_gaji=0, punya_tanggungan=False,
                            skill={s: 2 for s in skill})
        return {b["profesi_id"]: b["cbf"]["skor"]
                for b in peringkat(pr, kb, Konfigurasi(alpha=0.0, beta_lowongan=0.0), lowongan=None)[0]}

    def pos(target: str, skor: dict[str, float], cadangan: dict[str, float]) -> int:
        urut = sorted(label, key=lambda p: (-skor.get(p, 0.0), -cadangan.get(p, 0.0), p))
        return urut.index(target) + 1

    laporan = {}
    for nama, daftar in prob.items():
        if nama == "label":
            continue
        ix = indeks["dalam" if nama == "dalam" else "luar"]
        hasil = {n: [] for n in ("CBF saja", "kNN saja", "Transformer saja", ACUAN,
                                 "CBF + Transformer", "CBF + kNN + Transformer")}
        for x in daftar:
            c = cbf(x["skill"])
            kn = {p: v["skor"] for p, v in ix.skor({s: 2 for s in x["skill"]}, k_tetangga).items()}
            puncak = max(x["prob"])
            tf = {p: v / puncak for p, v in zip(label, x["prob"])}
            gab = lambda bobot: {p: sum(w * s.get(p, 0.0) for w, s in bobot) for p in label}  # noqa: E731
            t = x["profesi_id"]
            hasil["CBF saja"].append(pos(t, c, c))
            hasil["kNN saja"].append(pos(t, kn, c))
            hasil["Transformer saja"].append(pos(t, tf, c))
            hasil[ACUAN].append(pos(t, gab([(0.5, c), (0.5, kn)]), c))
            hasil["CBF + Transformer"].append(pos(t, gab([(0.5, c), (0.5, tf)]), c))
            hasil["CBF + kNN + Transformer"].append(pos(t, gab([(1 / 3, c), (1 / 3, kn), (1 / 3, tf)]), c))
        ringkas = {}
        for n, p in hasil.items():
            m = metrik_ci(p)
            if n != ACUAN:
                m["uji"] = uji_berpasangan(hasil[ACUAN], p, 1)
            ringkas[n] = m
        laporan[nama] = ringkas
        print(f"\n## {nama} ({len(daftar)} lowongan)")
        print("| Konfigurasi | Hit@1 | Hit@3 | Hit@5 | MRR | p McNemar Hit@1 | p Wilcoxon |")
        print("|---|---:|---:|---:|---:|---:|---:|")
        for n, m in ringkas.items():
            u = m.get("uji")
            print(f"| {n} | {m['hit@1']:.3f} | {m['hit@3']:.3f} | {m['hit@5']:.3f} | {m['mrr']:.3f} | "
                  + (f"{u['mcnemar']['p']:.4f} | {u['wilcoxon']['p']:.4f} |" if u else "acuan | acuan |"))
    (folder / "banding.json").write_text(json.dumps(laporan, ensure_ascii=False, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
