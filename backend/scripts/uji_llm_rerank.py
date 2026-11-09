"""Uji coba: LLM sebagai penyusun ulang (re-ranker) hasil hybrid.

Pertanyaan yang dijawab: kalau 10 kandidat teratas dari mesin hybrid disusun
ulang oleh LLM, apakah profesi yang benar naik ke posisi lebih atas?
Rancangan mengikuti Hou dkk. (ECIR 2024), "Large Language Models are
Zero-Shot Rankers for Recommender Systems":

  * kandidat berasal dari mesin yang ada (cascade hybrid), LLM hanya
    mengurutkan ulang dan tidak boleh menambah profesi baru;
  * urutan kandidat diacak sebelum diberikan ke LLM, karena LLM cenderung
    memilih kandidat yang muncul lebih dulu (bias posisi);
  * LLM hanya melihat data profesi dari basis pengetahuan, bukan judul
    lowongan, jadi jawaban benarnya tidak bocor.

Kasus uji: lowongan LinkedIn yang sama dengan bagian C (app/lowongan.py),
diambil berstrata per profesi. Skill yang disebut lowongan menjadi profil,
judul lowongan menjadi jawaban benar. Karena lowongan tidak memuat minat,
mesin pembandingnya CBF saja (alpha 0), sama seperti bagian C.

Tiga peringkat dibandingkan pada kasus yang sama:
  hybrid      peringkat mesin apa adanya
  llm         10 teratas diurutkan ulang LLM, posisi 11+ tetap
  fusi        reciprocal rank fusion hybrid + LLM (Cormack dkk., 2009)

LLM dipanggil lewat Groq (tingkat gratis). Kunci API dibaca dari
GROQ_API_KEY atau berkas .env di akar repo (sudah di .gitignore). Jawaban LLM
disimpan di cache supaya menjalankan ulang tidak memakai kuota lagi; batas
token per menit tingkat gratis ditangani dengan coba ulang otomatis.

Jalankan:  python scripts/uji_llm_rerank.py [--n-per-profesi 20] [--model openai/gpt-oss-120b]
"""

from __future__ import annotations

import argparse
import json
import os
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import groq  # noqa: E402

from app.evaluasi import metrik_ci, uji_berpasangan  # noqa: E402
from app.hibrida import Konfigurasi, peringkat  # noqa: E402
from app.kb import AKAR, RIASEC, muat_kb  # noqa: E402
from app.kbf import ProfilPengguna  # noqa: E402
from app.lowongan import baca_lowongan  # noqa: E402

BERKAS_LOWONGAN = Path.home() / "Downloads" / "jobs.xlsx"
CACHE = AKAR / "data" / "uji_llm_cache.json"
KELUARAN = AKAR / "docs" / "hasil-uji-llm.md"
N_KANDIDAT = 10
RRF_K = 60

SISTEM = """Kamu adalah konselor karier bidang teknologi informasi di Indonesia.
Tugasmu mengurutkan daftar kandidat profesi dari yang PALING cocok sampai yang paling tidak cocok untuk seseorang, berdasarkan keahlian yang ia kuasai.

Aturan:
- Urutkan SEMUA kandidat, masing-masing tepat satu kali, memakai id-nya.
- Jangan menambah profesi di luar daftar.
- Nilai dari keseluruhan kombinasi keahlian, bukan dari jumlah skill yang sama saja: perhatikan skill yang menjadi ciri khas sebuah profesi.
- Tulis alasan singkat (1-2 kalimat, bahasa Indonesia) untuk profesi di urutan pertama.

Jawab HANYA dengan JSON: {"urutan": ["<id>", ...], "alasan": "<teks>"}"""

def muat_env() -> None:
    berkas = AKAR / ".env"
    if "GROQ_API_KEY" in os.environ or not berkas.exists():
        return
    for baris in berkas.read_text(encoding="utf-8").splitlines():
        if baris.strip().startswith("GROQ_API_KEY="):
            os.environ["GROQ_API_KEY"] = baris.split("=", 1)[1].strip().strip("\"'")


def ambil_sampel(data: list[dict], n_per_profesi: int, seed: int) -> list[dict]:
    acak = random.Random(seed)
    per = defaultdict(list)
    for d in data:
        per[d["profesi_id"]].append(d)
    sampel = []
    for pid in sorted(per):
        sampel += acak.sample(per[pid], min(n_per_profesi, len(per[pid])))
    return sampel


def kartu_profesi(kb, pid: str) -> str:
    p = kb.cari_profesi(pid)
    nama = kb.nama_skill()
    skill = sorted(kb.skill_profesi(pid), key=lambda s: (not s["wajib"], -s["bobot"]))[:15]
    daftar = ", ".join(nama[s["skill_id"]] + (" (wajib)" if s["wajib"] else "") for s in skill)
    return f"id: {pid}\nnama: {p['nama']}\ndeskripsi: {p['deskripsi']}\nskill utama: {daftar}"


def tanya_llm(klien, model: str, skill: list[str], kandidat: list[str], kb) -> dict:
    teks = ("Keahlian orang ini:\n- " + "\n- ".join(skill) + "\n\nKandidat profesi:\n\n"
            + "\n\n".join(kartu_profesi(kb, pid) for pid in kandidat))
    resp = klien.chat.completions.create(
        model=model,
        temperature=0,
        seed=42,
        max_completion_tokens=4000,
        reasoning_effort="medium",
        response_format={"type": "json_object"},
        messages=[{"role": "system", "content": SISTEM}, {"role": "user", "content": teks}],
    )
    hasil = json.loads(resp.choices[0].message.content)
    hasil["urutan"] = [str(x).strip() for x in hasil.get("urutan", [])]
    hasil["token"] = {"masuk": resp.usage.prompt_tokens, "keluar": resp.usage.completion_tokens}
    return hasil


def posisi_baru(urut_hybrid: list[str], urut_llm: list[str], target: str) -> int:
    """Posisi target setelah 10 teratas diganti urutan LLM. Urutan LLM yang tidak
    valid (bukan permutasi kandidat) dianggap gagal dan peringkat hybrid dipakai."""
    atas = urut_hybrid[:N_KANDIDAT]
    if sorted(urut_llm) != sorted(atas):
        urut_llm = atas
    return (urut_llm + urut_hybrid[N_KANDIDAT:]).index(target) + 1


def posisi_fusi(urut_hybrid: list[str], urut_llm: list[str], target: str) -> int:
    atas = urut_hybrid[:N_KANDIDAT]
    if sorted(urut_llm) != sorted(atas):
        urut_llm = atas
    skor = {pid: 1 / (RRF_K + i + 1) + 1 / (RRF_K + urut_llm.index(pid) + 1) for i, pid in enumerate(atas)}
    gabung = sorted(atas, key=lambda pid: (-skor[pid], urut_hybrid.index(pid)))
    return (gabung + urut_hybrid[N_KANDIDAT:]).index(target) + 1


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--n-per-profesi", type=int, default=20)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--model", default="openai/gpt-oss-120b")
    ap.add_argument("--lowongan", default=str(BERKAS_LOWONGAN))
    ap.add_argument("--hanya-cache", action="store_true",
                    help="tidak memanggil LLM; nilai hanya kasus yang jawabannya sudah tersimpan")
    a = ap.parse_args()

    muat_env()
    kb = muat_kb()
    nama = kb.nama_skill()
    sampel = ambil_sampel(baca_lowongan(Path(a.lowongan).expanduser(), kb), a.n_per_profesi, a.seed)
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    # Tingkat gratis membatasi token per menit; SDK menunggu sesuai retry-after lalu mencoba lagi.
    klien = groq.Groq(max_retries=10)

    pos = {"hybrid": [], "llm": [], "fusi": []}
    dinilai = []
    gagal, token_masuk, token_keluar = 0, 0, 0
    for i, d in enumerate(sampel, 1):
        profil = ProfilPengguna(riasec={t: 0.5 for t in RIASEC}, rank_pendidikan=6, domisili="Jakarta",
                                bersedia_relokasi=True, ekspektasi_gaji=0, punya_tanggungan=False,
                                skill={s: 2 for s in d["skill"]})
        urut = [b["profesi_id"] for b in peringkat(profil, kb, Konfigurasi(alpha=0.0))[0]]
        kandidat = urut[:N_KANDIDAT]
        acak = random.Random(f"{a.seed}-{d['tautan']}")
        kandidat_acak = acak.sample(kandidat, len(kandidat))

        kunci = f"{a.model}|{d['tautan']}"
        if kunci not in cache and not a.hanya_cache:
            try:
                cache[kunci] = tanya_llm(klien, a.model, [nama[s] for s in d["skill"]], kandidat_acak, kb)
                CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
            except (groq.APIStatusError, groq.APIConnectionError, json.JSONDecodeError) as e:
                # Galat tidak disimpan di cache, jadi kasus ini dicoba lagi saat dijalankan ulang.
                print(f"[{i}] galat: {e}")
        j = cache.get(kunci, {"urutan": [], "alasan": ""})
        # Kasus tanpa jawaban valid (galat, kuota habis, bukan permutasi kandidat)
        # tidak ikut dinilai, supaya angka LLM tidak bercampur dengan peringkat hybrid.
        if sorted(j["urutan"]) != sorted(kandidat):
            gagal += 1
            continue
        dinilai.append(d)
        token_masuk += j.get("token", {}).get("masuk", 0)
        token_keluar += j.get("token", {}).get("keluar", 0)

        t = d["profesi_id"]
        pos["hybrid"].append(urut.index(t) + 1)
        pos["llm"].append(posisi_baru(urut, j["urutan"], t))
        pos["fusi"].append(posisi_fusi(urut, j["urutan"], t))
        print(f"[{i}/{len(sampel)}] {kb.cari_profesi(t)['nama']}: hybrid {pos['hybrid'][-1]}, "
              f"llm {pos['llm'][-1]}, fusi {pos['fusi'][-1]}")

    hasil = {k: metrik_ci(v) for k, v in pos.items()}
    uji = {k: {kk: uji_berpasangan(pos["hybrid"], pos[k], kk) for kk in (1, 3)} for k in ("llm", "fusi")}
    dalam_10 = sum(1 for p in pos["hybrid"] if p <= N_KANDIDAT)

    def pct(x: float) -> str:
        return f"{x * 100:.1f}%".replace(".", ",")

    def p_teks(p: float) -> str:
        return "< 0,001" if p < 0.001 else f"{p:.3f}".replace(".", ",")

    L = ["# Uji coba LLM sebagai re-ranker", "",
         f"Model `{a.model}`, sampel {len(sampel)} lowongan LinkedIn (maks. {a.n_per_profesi} per profesi, "
         f"seed {a.seed}); {len(dinilai)} dinilai, {gagal} tanpa jawaban LLM yang valid. "
         f"Profesi benar ada di {N_KANDIDAT} kandidat teratas pada {dalam_10} lowongan yang dinilai "
         f"({pct(dalam_10 / len(dinilai))}); itu batas atas yang bisa diperbaiki LLM. Token: {token_masuk:,} masuk, {token_keluar:,} keluar.", "",
         "| Peringkat | Hit@1 (95% CI) | Hit@3 | Hit@5 | MRR (95% CI) | p McNemar Hit@1 | p McNemar Hit@3 | p Wilcoxon RR |",
         "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for k, m in hasil.items():
        u1, u3 = (uji[k][1], uji[k][3]) if k in uji else (None, None)
        L.append(f"| {k} | {pct(m['hit@1'])} ({pct(m['ci_hit@1'][0])}–{pct(m['ci_hit@1'][1])}) | "
                 f"{pct(m['hit@3'])} | {pct(m['hit@5'])} | "
                 f"{m['mrr']:.3f} ({m['ci_mrr'][0]:.3f}–{m['ci_mrr'][1]:.3f}) | ".replace(".", ",")
                 + (f"{p_teks(u1['mcnemar']['p'])} | {p_teks(u3['mcnemar']['p'])} | {p_teks(u1['wilcoxon']['p'])} |"
                    if u1 else "acuan | acuan | acuan |"))
    per = defaultdict(lambda: defaultdict(list))
    for d, h, l_ in zip(dinilai, pos["hybrid"], pos["llm"]):
        per[d["profesi_id"]]["hybrid"].append(h)
        per[d["profesi_id"]]["llm"].append(l_)
    L += ["", "| Profesi | n | Hit@1 hybrid | Hit@1 LLM |", "|---|---:|---:|---:|"]
    for pid, v in sorted(per.items()):
        n = len(v["hybrid"])
        L.append(f"| {kb.cari_profesi(pid)['nama']} | {n} | {pct(sum(p == 1 for p in v['hybrid']) / n)} | "
                 f"{pct(sum(p == 1 for p in v['llm']) / n)} |")
    KELUARAN.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))
    print(f"\n-> {KELUARAN.relative_to(AKAR)}")


if __name__ == "__main__":
    main()
