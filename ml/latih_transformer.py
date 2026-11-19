"""Fine-tuning encoder transformer: kumpulan skill -> profesi (35 kelas).

Model encoder multibahasa pra-latih (bawaan paraphrase-multilingual-MiniLM-L12-v2)
diberi kepala klasifikasi dan dilatih ulang seluruh bobotnya dengan lowongan
publik berlabel (backend/scripts/olah_lowongan_publik.py, berkas terpetakan.json).

Masukan model adalah TEKS, bukan id skill: "Keahlian: Python, SQL, Apache Spark".
Jadi model yang sama bisa membaca skill dari daftar pilihan, skill yang diketik
bebas, maupun cerita pengguna. Selama pelatihan urutan skill diacak dan sebagian
dibuang (minimal tiga tersisa), supaya model tahan terhadap pengguna yang hanya
memilih sedikit skill.

Pembagian data supaya perbandingan dengan kNN adil:
  uji dalam   lipatan pertama dari 5 lipatan berstrata data/kb/kasus_lowongan.json
              (lipatan yang sama dengan validasi silang kNN, seed 42). Lowongan
              dengan judul dan himpunan skill yang sama dibuang dari data latih.
  uji luar    Jobstreet Malaysia 2025 dan LinkedIn Indonesia 2026, tidak pernah
              dilatih.
Validasi (memilih epoch terbaik) diambil 5% dari data latih.

Perangkat dipilih otomatis: CUDA (GPU lab), MPS (Mac Apple Silicon), atau CPU.

Jalankan:  python ml/latih_transformer.py [--model ...] [--epoch 3] [--batch 32]
Keluaran:  ml/keluaran/<nama>/ (bobot, tokenizer, label) dan hasil.json
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import torch
from torch import nn
from transformers import AutoModel, AutoTokenizer

AKAR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AKAR / "backend"))

from app.kb import muat_kb  # noqa: E402

DATA_BAWAAN = Path.home() / "Downloads" / "dataset_lowongan_publik" / "terpetakan.json"
KASUS = AKAR / "data" / "kb" / "kasus_lowongan.json"
UJI_JOBSTREET = AKAR / "data" / "validasi_lowongan" / "jobstreet_my2025.json"
LINKEDIN_ID = Path.home() / "Downloads" / "jobs.xlsx"


def perangkat() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def teks_skill(skill: list[str], nama: dict[str, str]) -> str:
    return "Keahlian: " + ", ".join(nama[s] for s in skill)


def lipatan(label: list[str], n: int, seed: int) -> list[int]:
    """Sama persis dengan scripts/evaluasi.py::_lipatan."""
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


class Pengklasifikasi(nn.Module):
    def __init__(self, nama_model: str, n_kelas: int):
        super().__init__()
        self.encoder = AutoModel.from_pretrained(nama_model)
        self.dropout = nn.Dropout(0.1)
        self.kepala = nn.Linear(self.encoder.config.hidden_size, n_kelas)

    def forward(self, input_ids, attention_mask):
        h = self.encoder(input_ids=input_ids, attention_mask=attention_mask).last_hidden_state
        m = attention_mask.unsqueeze(-1).float()
        rata = (h * m).sum(1) / m.sum(1).clamp(min=1e-9)  # mean pooling
        return self.kepala(self.dropout(rata))


def prediksi(model, tok, teks: list[str], dev, max_len: int, batch: int = 128) -> np.ndarray:
    model.eval()
    keluar = []
    with torch.no_grad():
        for i in range(0, len(teks), batch):
            t = tok(teks[i:i + batch], padding=True, truncation=True, max_length=max_len, return_tensors="pt").to(dev)
            keluar.append(torch.softmax(model(t["input_ids"], t["attention_mask"]), -1).float().cpu().numpy())
    return np.concatenate(keluar)


def posisi(skor: np.ndarray, target: int) -> int:
    # Seri diputus dengan indeks kelas, seperti peringkat di mesin.
    return 1 + int(np.sum((skor > skor[target]) | ((skor == skor[target]) & (np.arange(len(skor)) < target))))


def metrik(pos: list[int]) -> dict:
    n = len(pos)
    return {"hit@1": sum(p == 1 for p in pos) / n, "hit@3": sum(p <= 3 for p in pos) / n,
            "hit@5": sum(p <= 5 for p in pos) / n, "mrr": sum(1 / p for p in pos) / n, "n": n}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", default=str(DATA_BAWAAN))
    ap.add_argument("--model", default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    ap.add_argument("--per-profesi", type=int, default=1500, help="batas lowongan latih per profesi")
    ap.add_argument("--epoch", type=int, default=3)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=3e-5)
    ap.add_argument("--max-len", type=int, default=128)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--nama", default=None, help="nama folder keluaran")
    a = ap.parse_args()

    random.seed(a.seed)
    np.random.seed(a.seed)
    torch.manual_seed(a.seed)
    dev = perangkat()
    kb = muat_kb()
    nama_skill = kb.nama_skill()
    label_ids = [p["id"] for p in kb.profesi]
    kelas = {pid: i for i, pid in enumerate(label_ids)}

    # Uji dalam: lipatan pertama kasus kNN.
    kasus = json.loads(KASUS.read_text(encoding="utf-8"))["kasus"]
    lip = lipatan([x["profesi_id"] for x in kasus], 5, a.seed)
    uji_dalam = [x for x, f in zip(kasus, lip) if f == 0]
    terlarang = {(x["judul"].lower(), tuple(x["skill"])) for x in uji_dalam}

    semua = [x for x in json.loads(Path(a.data).expanduser().read_text(encoding="utf-8"))
             if (x["judul"].lower(), tuple(x["skill"])) not in terlarang]
    per = defaultdict(list)
    for x in semua:
        per[x["profesi_id"]].append(x)
    acak = random.Random(a.seed)
    latih = []
    for pid in label_ids:
        latih += acak.sample(per[pid], min(a.per_profesi, len(per[pid])))
    acak.shuffle(latih)
    n_val = max(len(latih) // 20, 1)
    val, latih = latih[:n_val], latih[n_val:]
    frek = Counter(x["profesi_id"] for x in latih)
    print(f"perangkat {dev}; latih {len(latih)}, validasi {len(val)}, uji dalam {len(uji_dalam)}", flush=True)

    tok = AutoTokenizer.from_pretrained(a.model)
    model = Pengklasifikasi(a.model, len(label_ids)).to(dev)
    # Bobot kelas akar-terbalik frekuensi: profesi yang lowongannya sedikit
    # (AI Engineer 44) tetap terdengar tanpa menenggelamkan yang besar.
    bobot = torch.tensor([1 / math.sqrt(frek.get(pid, 1)) for pid in label_ids])
    bobot = (bobot / bobot.mean()).to(dev)
    rugi = nn.CrossEntropyLoss(weight=bobot, label_smoothing=0.1)
    opt = torch.optim.AdamW(model.parameters(), lr=a.lr, weight_decay=0.01)
    langkah_total = a.epoch * math.ceil(len(latih) / a.batch)
    jadwal = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, s / max(1, 0.06 * langkah_total)) * max(0.0, (langkah_total - s) / langkah_total))

    def augmentasi(skill: list[str]) -> list[str]:
        s = list(skill)
        acak.shuffle(s)
        if len(s) > 3 and acak.random() < 0.5:
            s = s[:acak.randint(3, len(s))]
        return s

    keluaran = AKAR / "ml" / "keluaran" / (a.nama or a.model.split("/")[-1])
    keluaran.mkdir(parents=True, exist_ok=True)
    teks_val = [teks_skill(x["skill"], nama_skill) for x in val]
    y_val = [kelas[x["profesi_id"]] for x in val]
    terbaik, riwayat = -1.0, []
    mulai = time.time()
    for ep in range(a.epoch):
        model.train()
        acak.shuffle(latih)
        for b in range(0, len(latih), a.batch):
            potong = latih[b:b + a.batch]
            t = tok([teks_skill(augmentasi(x["skill"]), nama_skill) for x in potong], padding=True,
                    truncation=True, max_length=a.max_len, return_tensors="pt").to(dev)
            y = torch.tensor([kelas[x["profesi_id"]] for x in potong], device=dev)
            loss = rugi(model(t["input_ids"], t["attention_mask"]), y)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            jadwal.step()
            langkah = b // a.batch
            if langkah % 100 == 0:
                print(f"epoch {ep + 1} langkah {langkah}/{math.ceil(len(latih) / a.batch)} loss {loss.item():.3f} "
                      f"({time.time() - mulai:.0f} dtk)", flush=True)
        p = prediksi(model, tok, teks_val, dev, a.max_len)
        mv = metrik([posisi(p[i], y_val[i]) for i in range(len(y_val))])
        riwayat.append({"epoch": ep + 1, **mv})
        print(f"epoch {ep + 1}: validasi {mv}", flush=True)
        if mv["mrr"] > terbaik:
            terbaik = mv["mrr"]
            torch.save(model.state_dict(), keluaran / "model.pt")

    model.load_state_dict(torch.load(keluaran / "model.pt", map_location=dev))
    tok.save_pretrained(keluaran)
    (keluaran / "label.json").write_text(json.dumps({"label": label_ids, "model_dasar": a.model,
                                                       "max_len": a.max_len}, ensure_ascii=False), encoding="utf-8")

    # Probabilitas pada ketiga data uji, disimpan supaya penggabungan dengan
    # CBF dan kNN dihitung di backend (scripts/evaluasi.py) dengan kode mesin yang sama.
    set_uji = {"dalam": [(x["profesi_id"], x["skill"]) for x in uji_dalam]}
    if UJI_JOBSTREET.exists():
        set_uji["jobstreet_my2025"] = [(x["profesi_id"], x["skill"])
                                       for x in json.loads(UJI_JOBSTREET.read_text(encoding="utf-8"))["kasus"]]
    if LINKEDIN_ID.exists():
        from app.lowongan import baca_lowongan
        set_uji["linkedin_id2026"] = [(x["profesi_id"], x["skill"]) for x in baca_lowongan(LINKEDIN_ID, kb)]
    hasil = {"argumen": vars(a), "perangkat": str(dev), "n_latih": len(latih), "riwayat": riwayat,
             "detik": round(time.time() - mulai), "uji": {}}
    prob = {}
    for nama, daftar in set_uji.items():
        p = prediksi(model, tok, [teks_skill(s, nama_skill) for _, s in daftar], dev, a.max_len)
        hasil["uji"][nama] = metrik([posisi(p[i], kelas[t]) for i, (t, _) in enumerate(daftar)])
        prob[nama] = [{"profesi_id": t, "skill": s, "prob": [round(float(v), 5) for v in p[i]]}
                      for i, (t, s) in enumerate(daftar)]
        print(f"uji {nama}: {hasil['uji'][nama]}", flush=True)
    (keluaran / "hasil.json").write_text(json.dumps(hasil, ensure_ascii=False, indent=1), encoding="utf-8")
    (keluaran / "prob_uji.json").write_text(json.dumps({"label": label_ids, **prob}), encoding="utf-8")
    print(f"-> {keluaran}")


if __name__ == "__main__":
    main()
