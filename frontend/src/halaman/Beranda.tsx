import { ArrowRight, Briefcase, CheckCircle2, ChevronDown, GraduationCap, KeyRound, ListChecks, Loader2, ScanSearch, ShieldCheck, Sparkles, Target } from 'lucide-react'
import { useState, type FormEvent } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { bukaKode } from '../api'
import { Lambang } from '../komponen/umum'
import { hasilTerakhir, ingatHasil } from '../sesi'

const TAHAP = [
  { ikon: ListChecks, nama: 'Ceritakan dirimu', isi: 'Isi latar belakang, minat, bidang TI yang menarik buatmu, dan skill yang sudah kamu kuasai.' },
  { ikon: ScanSearch, nama: 'Dicocokkan', isi: 'Profilmu dibandingkan dengan 35 profesi TI dari dua sisi: kecocokan minat dan kondisimu, serta kecocokan skill-mu.' },
  { ikon: Target, nama: 'Dapat arah', isi: 'Lihat lima profesi teratas, alasan di balik skornya, skill yang masih perlu dikejar, dan roadmap belajarnya.' },
]

const FAQ = [
  {
    t: 'Siapa yang sebaiknya mengisi?',
    j: 'Mahasiswa atau lulusan yang sedang mencari arah karier di bidang TI, dan profesional TI yang sudah bekerja. Jawaban profesional dipakai untuk menguji apakah sistem bisa menebak profesi yang memang mereka jalani.',
  },
  {
    t: 'Bagaimana skor kecocokan dihitung?',
    j: 'Setengah dari kecocokan profil: minat (RIASEC), minat pada bidang TI, kesiapan pengalaman, dan kondisi seperti ekspektasi gaji. Setengah lagi dari kecocokan skill: seberapa searah dan seberapa lengkap skill-mu dibanding kebutuhan profesi itu. Begitu cukup banyak profesional TI mengisi, ada bagian ketiga: profesi orang-orang yang profilnya paling mirip denganmu. Rinciannya bisa dilihat di setiap profesi.',
  },
  {
    t: 'Apakah perlu membuat akun?',
    j: 'Tidak. Setelah selesai, kamu mendapat kode hasil. Simpan kodenya untuk membuka hasilmu lagi dari perangkat lain.',
  },
  {
    t: 'Apakah jawabanku aman?',
    j: 'Jawaban hanya dilaporkan sebagai rangkuman tanpa nama, dan boleh memakai nama panggilan. Kamu bisa menghapus semua jawabanmu kapan saja dari halaman Profil.',
  },
  {
    t: 'Kalau hasilnya terasa kurang pas?',
    j: 'Itu justru informasi penting untuk penelitian ini. Tandai rekomendasi yang kurang cocok di langkah penilaian, atau ubah jawabanmu dari halaman Profil.',
  },
]

export default function Beranda() {
  const terakhir = hasilTerakhir()
  const terhapus = (useLocation().state as { terhapus?: boolean } | null)?.terhapus
  return (
    <div className="min-h-screen w-full bg-white text-slate-900">
      <header className="border-b border-slate-200 bg-white/95">
        <div className="mx-auto flex h-16 max-w-7xl items-center gap-3 px-4 sm:px-6 lg:px-8">
          <Lambang className="size-8 shrink-0" />
          <span className="h-6 w-px bg-slate-200" aria-hidden />
          <span className="leading-tight">
            <span className="block text-[14px] font-semibold text-slate-900">Rekomendasi Profesi TI</span>
            <span className="block text-[12px] text-slate-400">Proyek Akhir</span>
          </span>
          {terakhir && (
            <Link to={`/explore/${terakhir}`} className="ml-auto rounded-full border border-violet-300 px-4 py-2 text-[14.5px] font-semibold text-violet-700 hover:bg-violet-50">
              Buka hasil terakhir
            </Link>
          )}
        </div>
      </header>

      {terhapus && (
        <p className="mx-auto mt-4 flex max-w-7xl items-center gap-2 px-4 text-[14px] text-emerald-700 sm:px-6 lg:px-8" role="status">
          <CheckCircle2 className="size-4" aria-hidden /> Jawabanmu sudah dihapus permanen.
        </p>
      )}

      <section className="relative overflow-hidden bg-gradient-to-b from-indigo-50 via-purple-50/60 to-white">
        <div className="pointer-events-none absolute right-0 top-0 h-[36rem] w-[36rem] -translate-y-1/4 translate-x-1/4 rounded-full bg-gradient-to-br from-purple-300/50 via-indigo-300/40 to-transparent blur-3xl" />
        <div className="relative mx-auto grid max-w-7xl items-center gap-12 px-4 py-14 sm:px-6 sm:py-20 lg:grid-cols-2 lg:px-8">
          <div className="text-center lg:text-left">
            <div className="inline-flex items-center gap-1.5 rounded-full border border-indigo-100 bg-white px-3 py-1 text-[13.5px] font-bold text-indigo-600 shadow-sm">
              <Sparkles className="size-3.5" aria-hidden />
              Sistem Rekomendasi Profesi Bidang TI
            </div>
            <h1 className="mt-5 text-3xl font-bold leading-tight tracking-tight text-slate-900 sm:text-4xl lg:text-5xl">
              Temukan profesi TI yang paling <span className="text-violet-600">cocok</span> untukmu
            </h1>
            <p className="mx-auto mt-4 max-w-xl text-[16px] leading-relaxed text-slate-600 lg:mx-0">
              Minat dan kondisimu dipertimbangkan bersama skill yang sudah kamu miliki. Hasilnya lima profesi
              teratas, lengkap dengan alasan dan roadmap belajarnya.
            </p>
            <div className="mx-auto mt-7 grid max-w-xl gap-3 sm:grid-cols-2 lg:mx-0">
              <Link to="/mulai" className="group flex items-center gap-3 rounded-2xl bg-violet-600 px-5 py-4 text-left text-white transition-colors hover:bg-violet-700">
                <GraduationCap className="size-6 shrink-0" aria-hidden />
                <span className="flex-1">
                  <span className="block text-[15px] font-semibold">Saya mahasiswa</span>
                  <span className="block text-[13.5px] text-violet-200">atau baru lulus, mencari arah</span>
                </span>
                <ArrowRight className="size-4 transition-transform group-hover:translate-x-0.5" aria-hidden />
              </Link>
              <Link to="/mulai?jenis=profesional" className="group flex items-center gap-3 rounded-2xl bg-white px-5 py-4 text-left text-slate-900 ring-1 ring-violet-200 transition-colors hover:bg-violet-50">
                <Briefcase className="size-6 shrink-0 text-violet-600" aria-hidden />
                <span className="flex-1">
                  <span className="block text-[15px] font-semibold">Saya profesional TI</span>
                  <span className="block text-[13.5px] text-slate-500">sudah bekerja di bidang TI</span>
                </span>
                <ArrowRight className="size-4 text-violet-600 transition-transform group-hover:translate-x-0.5" aria-hidden />
              </Link>
            </div>
            <p className="mt-3 text-[14.5px] text-slate-500">±6 menit · tanpa perlu akun</p>
            <BukaKode />
          </div>
          <img src="/ilustrasi/hero.webp" alt="" width={997} height={1240} className="mx-auto h-auto w-full max-w-[420px]" aria-hidden />
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 pb-16 pt-4 sm:px-6 lg:px-8">
        <h2 className="text-center text-2xl font-bold tracking-tight text-slate-900">Cara kerjanya</h2>
        <ol className="mt-8 grid gap-4 md:grid-cols-3">
          {TAHAP.map(({ ikon: Ikon, nama, isi }, i) => (
            <li key={nama} className="rounded-2xl border border-slate-200 bg-white p-6">
              <span className="grid size-11 place-items-center rounded-xl bg-violet-50 text-violet-600">
                <Ikon className="size-5" aria-hidden />
              </span>
              <p className="mt-4 text-[13.5px] font-bold text-violet-600">TAHAP {i + 1}</p>
              <h3 className="mt-0.5 text-[17px] font-bold text-slate-900">{nama}</h3>
              <p className="mt-2 text-[14.5px] leading-relaxed text-slate-600">{isi}</p>
            </li>
          ))}
        </ol>
      </section>

      <section className="bg-slate-50">
        <div className="mx-auto grid max-w-7xl gap-10 px-4 py-16 sm:px-6 lg:grid-cols-[1fr_1.2fr] lg:px-8">
          <div>
            <p className="text-[14px] font-bold uppercase tracking-wide text-violet-600">Tentang penelitian ini</p>
            <h2 className="mt-2 text-2xl font-bold tracking-tight text-slate-900">Kenapa jawabanmu penting</h2>
            <p className="mt-3 text-[15px] leading-relaxed text-slate-600">
              Aplikasi ini bagian dari proyek akhir tentang sistem rekomendasi profesi TI yang menggabungkan
              pertimbangan minat dan kondisi dengan kecocokan skill. Jawaban dan penilaianmu dipakai untuk menguji
              seberapa tepat dan seberapa mudah dipahami rekomendasinya.
            </p>
            <ul className="mt-5 flex flex-col gap-3 text-[14.5px] text-slate-700">
              {[
                'Dilaporkan sebagai rangkuman, tanpa nama.',
                'Boleh memakai nama panggilan; tidak ada email atau nomor HP.',
                'Bisa dihapus kapan saja dari halaman Profil.',
              ].map((t) => (
                <li key={t} className="flex items-start gap-2.5"><ShieldCheck className="mt-0.5 size-4 shrink-0 text-emerald-600" aria-hidden />{t}</li>
              ))}
            </ul>
          </div>
          <div>
            <h2 className="text-[17px] font-bold text-slate-900">Pertanyaan yang sering muncul</h2>
            <div className="mt-4 divide-y divide-slate-200 overflow-hidden rounded-2xl bg-white ring-1 ring-slate-200">
              {FAQ.map(({ t, j }) => (
                <details key={t} className="group">
                  <summary className="flex cursor-pointer list-none items-center justify-between gap-4 px-5 py-4 text-[14.5px] font-semibold text-slate-900 hover:bg-slate-50 [&::-webkit-details-marker]:hidden">
                    {t}
                    <ChevronDown className="size-4 shrink-0 text-slate-400 transition-transform group-open:rotate-180" aria-hidden />
                  </summary>
                  <p className="px-5 pb-5 text-[14px] leading-relaxed text-slate-600">{j}</p>
                </details>
              ))}
            </div>
          </div>
        </div>
      </section>

      <footer className="border-t border-slate-200 py-6 text-center text-[13.5px] text-slate-400">
        Rekomendasi Profesi TI · Proyek Akhir 2026
      </footer>
    </div>
  )
}

/** Membuka hasil dari perangkat lain lewat kode hasil (XXXXX-XXXXX). */
function BukaKode() {
  const navigate = useNavigate()
  const [buka, setBuka] = useState(false)
  const [kode, setKode] = useState('')
  const [proses, setProses] = useState(false)
  const [gagal, setGagal] = useState<string | null>(null)

  async function kirim(e: FormEvent) {
    e.preventDefault()
    setProses(true)
    setGagal(null)
    try {
      const { id } = await bukaKode(kode)
      ingatHasil(id)
      navigate(`/explore/${id}`)
    } catch (err) {
      setGagal((err as Error).message)
      setProses(false)
    }
  }

  if (!buka) {
    return (
      <button type="button" onClick={() => setBuka(true)}
        className="mt-4 inline-flex items-center gap-1.5 text-[14px] font-semibold text-violet-700 hover:text-violet-800">
        <KeyRound className="size-4" aria-hidden /> Sudah pernah mengisi? Buka dengan kode hasil
      </button>
    )
  }
  return (
    <form onSubmit={kirim} className="mx-auto mt-4 max-w-sm text-left lg:mx-0">
      <label htmlFor="kode" className="text-[14.5px] font-semibold text-slate-700">Kode hasil</label>
      <div className="mt-1.5 flex gap-2">
        <input id="kode" value={kode} onChange={(e) => setKode(e.target.value.toUpperCase())} placeholder="XXXXX-XXXXX" autoFocus
          maxLength={11} autoComplete="off" spellCheck={false}
          className="min-w-0 flex-1 rounded-full border border-slate-300 bg-white px-4 py-2.5 font-mono text-[15px] tracking-[0.12em] outline-none focus:border-violet-500" />
        <button type="submit" disabled={proses || kode.replace('-', '').length !== 10}
          className="inline-flex items-center gap-2 rounded-full bg-violet-600 px-5 text-[14px] font-semibold text-white hover:bg-violet-700 disabled:bg-violet-300">
          {proses && <Loader2 className="size-4 animate-spin" aria-hidden />} Buka
        </button>
      </div>
      {gagal && <p className="mt-2 text-[14px] text-rose-700">{gagal}</p>}
    </form>
  )
}
