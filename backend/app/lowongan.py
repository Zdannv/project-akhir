"""Lowongan nyata sebagai kasus uji di luar simulasi.

Persona simulasi dibangkitkan dari basis pengetahuan, sehingga mesin diuji
dengan data yang ia sendiri hasilkan. Di sini kasus ujinya adalah lowongan
LinkedIn mentah (April–Juli 2026): keahlian yang disebut di deskripsi lowongan
menjadi profil keahlian, dan profesi yang dimaksud judul lowongan menjadi
jawaban benar.

Keterbatasan yang dilaporkan bersama hasilnya: sebagian relasi keahlian
profesi data di basis pengetahuan diringkas dari lowongan yang sama, jadi uji
ini belum sepenuhnya lepas. Yang diuji adalah apakah profil keahlian tiap
profesi cukup membedakan satu lowongan dari lowongan profesi lain, pada teks
lowongan apa adanya.
"""

from __future__ import annotations

import re
from pathlib import Path

from .kb import BasisPengetahuan

# Urutan penting: pola yang lebih khusus diperiksa lebih dulu, dan judul yang
# tidak cocok dengan pola mana pun tidak dipakai (misalnya "data architect").
PETA_JUDUL = (
    ("C013", r"computer vision"),
    ("C014", r"\bnlp\b|natural language"),
    ("C008", r"business intelligence|\bbi\b|power ?bi|tableau developer"),
    ("C011", r"machine learning|\bml\b|\bmlops\b"),
    ("C012", r"\bai\b|artificial intelligence|\bllm\b|generative|agentic"),
    ("C010", r"data scien"),
    ("C009", r"data engineer|big data|\betl\b|data pipeline|analytics engineer"),
    ("C007", r"data analy|\banalytics\b|\banalyst\b"),
)


def profesi_dari_judul(judul: str) -> str | None:
    t = judul.lower()
    return next((pid for pid, pola in PETA_JUDUL if re.search(pola, t)), None)


# Alias yang di teks lowongan lebih sering bermakna lain: "make" sebagai kata
# kerja, "Apache" pada Apache Spark/Airflow, "query" dan "troubleshooting"
# sebagai kata umum, dan "C" pada "C-level" atau "Series C".
ALIAS_UMUM = {"make", "apache", "query", "c", "troubleshooting"}


def pola_skill(kb: BasisPengetahuan) -> list[tuple[str, re.Pattern]]:
    """Satu pola per keahlian dari nama dan aliasnya. Nama satu atau dua huruf
    (R, Go) dicocokkan peka huruf besar supaya tidak tertukar dengan kata biasa."""
    hasil = []
    for s in kb.skill:
        bagian = []
        for nama in [s["nama"], *s.get("alias", [])]:
            nama = nama.strip()
            if not nama or nama.lower() in ALIAS_UMUM:
                continue
            inti = re.escape(nama)
            bagian.append(f"(?-i:{inti})" if len(nama) <= 2 else inti)
        if bagian:
            pola = r"(?<![\w&/+#.])(?:" + "|".join(bagian) + r")(?![\w&+#])"
            hasil.append((s["id"], re.compile(pola, re.I)))
    return hasil


def skill_dari_teks(teks: str, pola: list[tuple[str, re.Pattern]]) -> set[str]:
    return {sid for sid, p in pola if p.search(teks)}


def baca_lowongan(berkas: Path, kb: BasisPengetahuan, minimal_skill: int = 3) -> list[dict]:
    """Lowongan unik (per tautan) yang judulnya terpetakan ke profesi dan
    deskripsinya menyebut paling sedikit `minimal_skill` keahlian."""
    import openpyxl

    ws = openpyxl.load_workbook(berkas, read_only=True).worksheets[0]
    kepala = [str(c) for c in next(ws.iter_rows(max_row=1, values_only=True))]
    pola = pola_skill(kb)
    terlihat, hasil = set(), []
    for baris in ws.iter_rows(min_row=2, values_only=True):
        r = dict(zip(kepala, baris))
        tautan = str(r.get("link") or "").split("?")[0]
        if not tautan or tautan in terlihat or r.get("status_ekstraksi") != "completed":
            continue
        terlihat.add(tautan)
        pid = profesi_dari_judul(str(r.get("job_title") or ""))
        if not pid:
            continue
        skill = skill_dari_teks(f"{r.get('job_title') or ''}\n{r.get('job_description') or ''}", pola)
        if len(skill) < minimal_skill:
            continue
        hasil.append({"profesi_id": pid, "judul": str(r["job_title"]).strip(), "tautan": tautan,
                      "diunggah": str(r.get("posted_date") or "")[:10], "skill": sorted(skill)})
    return hasil


# ── Pemetaan judul untuk 35 profesi (dataset lowongan publik) ──────────────
# PETA_JUDUL di atas hanya untuk lowongan LinkedIn Indonesia (8 profesi data/AI)
# dan dibiarkan apa adanya supaya hasil bagian C tetap bisa diulang. Peta di
# bawah ini dipakai scripts/olah_lowongan_publik.py. Urutannya penting: pola
# yang lebih khusus diperiksa lebih dulu ("DevOps" sebelum "security",
# "Data Engineer" sebelum "AI Engineer").
PETA_JUDUL_LENGKAP = tuple((pid, re.compile(pola, re.I)) for pid, pola in (
    ("C013", r"computer vision"),
    ("C014", r"\bnlp\b|natural language"),
    ("C019", r"penetration|pentest|ethical hack|red team|offensive security"),
    ("C017", r"\bsre\b|site reliability"),
    ("C028", r"scrum master|agile coach"),
    ("C033", r"blockchain|block-chain|web3|smart contract|solidity"),
    ("C034", r"\biot\b|internet of things|embedded"),
    ("C030", r"game (developer|programmer|engineer)|unity (developer|engineer)|unreal|gameplay"),
    ("C032", r"\berp\b|\bsap\b|odoo|dynamics 365|netsuite|oracle (ebs|fusion)"),
    ("C035", r"technical writ|documentation (engineer|writer|specialist)"),
    ("C029", r"digital marketing|performance marketing|\bseo\b|\bsem\b|marketing analyst|growth (analyst|marketer)"),
    ("C008", r"business intelligence|\bbi (developer|engineer|analyst)|power ?bi|tableau developer"),
    ("C011", r"machine learning|\bml\b|\bmlops\b"),
    ("C010", r"data scien"),
    ("C009", r"data engineer|big data|\betl\b|data pipeline|analytics engineer"),
    ("C012", r"\bai (engineer|developer|specialist|architect)|\b(llm|genai|generative ai|prompt) (engineer|developer)"
             r"|artificial intelligence (engineer|developer)|\bai/ml (engineer|developer)"),
    ("C027", r"database admin|\bdba\b|database engineer"),
    ("C007", r"data analy"),
    ("C015", r"devops|platform engineer|devsecops|build (and|&) release"),
    ("C018", r"security (analyst|engineer|officer|specialist|consultant|architect)|cyber ?security"
             r"|\bsoc (analyst|engineer|specialist)|information security|infosec"),
    ("C016", r"cloud (engineer|architect|administrator)|aws engineer|azure engineer|gcp engineer"),
    ("C026", r"network (engineer|administrator|specialist)|\bnoc\b|ccna"),
    ("C025", r"system ?s? admin|sysadmin|systems engineer|linux admin|windows admin"),
    ("C024", r"it support|help ?desk|service desk|desktop support|technical support|it technician|support engineer"),
    ("C022", r"\bqa\b|quality assurance|tester|\btest (engineer|automation)|\bsdet\b|automation test"),
    ("C020", r"ui ?/ ?ux|\bux\b|\bui\b designer|product designer|ui designer|interaction designer"),
    ("C021", r"product (manager|owner)"),
    ("C023", r"(it |technical |software |delivery )?project manager|program manager|project lead"),
    ("C031", r"business analyst|system analyst|systems analyst|functional analyst"),
    ("C006", r"flutter|react native|cross[- ]platform|xamarin"),
    ("C005", r"\bios\b|swift"),
    ("C004", r"android|kotlin"),
    ("C003", r"full[- ]?stack"),
    ("C001", r"front[- ]?end|react(\.js|js)? (developer|engineer)|angular|vue|ui developer|web developer"),
    ("C002", r"back[- ]?end|\b(java|python|golang|go|php|node(\.js)?|\.net|c#|ruby|laravel|django|scala|rust) "
             r"(developer|engineer)|software engineer|api developer"),
))
# Judul yang jelas bukan peran TI walau memuat kata di atas.
_BUKAN_TI = re.compile(r"\b(sales|recruit|hr\b|account manager|teacher|intern(ship)?|lecturer)", re.I)
# Keterangan dalam kurung dan klausa "for/with/at ..." biasanya menjelaskan produk
# atau proyek, bukan peran: "Data Engineer (Industrial AI)", "DevOps for Seeking Alpha".
_KETERANGAN = re.compile(r"\(.*?\)|\[.*?\]|\s(for|with|at|in|to)\s.*$", re.I)
_PENANDA_TI = re.compile(r"\b(it|software|technical|technology|digital|data|systems?|erp|sap|saas|web|app"
                         r"|platform|product|agile|scrum|crm|ict)\b", re.I)
# Peran yang juga ada di industri lain (proyek konstruksi, analis bisnis
# perbankan, desainer produk fisik): di sumber lintas industri hanya dipakai
# kalau judulnya memuat penanda TI.
_PERAN_LINTAS_INDUSTRI = {"C020", "C021", "C023", "C031"}


def profesi_dari_judul_lengkap(judul: str, lintas_industri: bool = False) -> str | None:
    if not judul or _BUKAN_TI.search(judul):
        return None
    inti = _KETERANGAN.sub("", judul).strip() or judul
    pid = next((pid for pid, pola in PETA_JUDUL_LENGKAP if pola.search(inti)), None)
    if pid in _PERAN_LINTAS_INDUSTRI and lintas_industri and not _PENANDA_TI.search(judul):
        return None
    return pid
