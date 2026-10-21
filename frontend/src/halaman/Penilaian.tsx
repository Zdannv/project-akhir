/** Penilaian sistem: System Usability Scale (10 butir) dan evaluasi penjelasan (4 butir), skala 1 - 5. */
import { ArrowRight, Loader2, Map } from 'lucide-react'
import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { ambilKuesioner, kirimSus } from '../api'
import { AppBottomNav, AppTopNav, KepalaLayar } from '../komponen/AppNav'
import { Galat, Memuat } from '../komponen/umum'
import { useData } from '../komponen/useData'
import { SimpanHasil } from '../komponen/simpanHasil'
import { Langkah } from './Nilai'

export default function Penilaian() {
  const { id = '' } = useParams()
  const { data, galat, muat } = useData(ambilKuesioner, 'kuesioner')
  const [jawaban, setJawaban] = useState<Record<number, number>>({})
  const [jelas, setJelas] = useState<Record<number, number>>({})
  const [kirim, setKirim] = useState(false)
  const [gagal, setGagal] = useState<string | null>(null)
  const [selesai, setSelesai] = useState(false)
  const terisi = data ? data.sus.filter((_, i) => jawaban[i]).length + data.penjelasan.filter((_, i) => jelas[i]).length : 0
  const total = data ? data.sus.length + data.penjelasan.length : 0

  async function simpan() {
    if (!data) return
    setKirim(true)
    setGagal(null)
    try {
      await kirimSus(id, data.sus.map((_, i) => jawaban[i]), data.penjelasan.map((_, i) => jelas[i]))
      setSelesai(true)
      window.scrollTo({ top: 0 })
    } catch (e) {
      setGagal((e as Error).message)
      setKirim(false)
    }
  }

  return (
    <div className="flex min-h-screen flex-col bg-white">
      <AppTopNav id={id} />
      <KepalaLayar ke={`/explore/${id}`} judul="Penilaian Sistem" subjudul="Langkah 2 dari 2 · bantu penelitian" />
      {selesai ? (
        <main className="mx-auto w-full max-w-xl flex-1 px-4 py-10 text-center sm:px-6">
          <img src="/ilustrasi/selesai.webp" alt="" className="mx-auto h-auto w-[200px]" aria-hidden />
          <h1 className="mt-4 text-[22px] font-bold tracking-tight text-slate-900">Terima kasih banyak! 🎉</h1>
          <p className="mx-auto mt-2 max-w-md text-[14px] leading-relaxed text-slate-600">
            Penilaianmu sangat membantu penelitian ini. Hasil dan roadmap-mu tetap bisa dibuka kapan saja.
          </p>
          <div className="mt-6"><SimpanHasil id={id} /></div>
          <div className="mt-6 grid gap-3 sm:grid-cols-2">
            <Link to={`/explore/${id}/roadmap`} className="inline-flex items-center justify-center gap-2 rounded-full bg-slate-100 px-5 py-3 text-[14px] font-semibold text-slate-800 transition-colors hover:bg-slate-200">
              <Map className="size-4" aria-hidden /> Susun roadmap
            </Link>
            <Link to={`/explore/${id}`} className="inline-flex items-center justify-center gap-2 rounded-full bg-violet-600 px-5 py-3 text-[14px] font-semibold text-white transition-colors hover:bg-violet-700">
              Kembali ke rekomendasi <ArrowRight className="size-4" aria-hidden />
            </Link>
          </div>
        </main>
      ) : muat ? <Memuat /> : galat || !data ? (
        <div className="mx-auto w-full max-w-2xl flex-1 p-6"><Galat pesan={galat ?? 'Gagal memuat.'} /></div>
      ) : (
        <>
          <main className="mx-auto w-full max-w-2xl flex-1 px-4 pb-8 pt-6 sm:px-6">
            <div className="mb-5"><Langkah aktif={2} /></div>
            <h1 className="text-[17px] font-bold tracking-tight text-slate-900">Seberapa mudah sistem ini digunakan?</h1>
            <p className="mt-1 text-[14px] leading-relaxed text-slate-500">1 = sangat tidak setuju, 5 = sangat setuju.</p>
            <p className="mt-2 inline-flex rounded-md bg-violet-50 px-2 py-1 text-[12px] font-semibold text-violet-700">{terisi} dari {total} terjawab</p>
            <DaftarButir butir={data.sus} nilai={jawaban} ubah={setJawaban} />
            <h2 className="mt-8 text-[17px] font-bold tracking-tight text-slate-900">Seberapa jelas penjelasan rekomendasinya?</h2>
            <p className="mt-1 text-[14px] leading-relaxed text-slate-500">Tentang rincian poin, alasan, dan daftar skill di setiap profesi. 1 = sangat tidak setuju, 5 = sangat setuju.</p>
            <DaftarButir butir={data.penjelasan} nilai={jelas} ubah={setJelas} mulai={data.sus.length} />
            {gagal && <div className="mt-4"><Galat pesan={gagal} /></div>}
          </main>
          <div className="sticky bottom-[57px] z-20 border-t border-violet-100 bg-[#EDEBFA] px-4 py-3 sm:px-6 lg:bottom-0">
            <div className="mx-auto max-w-2xl">
              <button type="button" disabled={terisi < total || kirim} onClick={simpan}
                className="flex w-full items-center justify-center gap-2 rounded-full bg-violet-600 px-6 py-3.5 text-[15px] font-semibold text-white transition-colors hover:bg-violet-700 disabled:cursor-not-allowed disabled:bg-violet-300">
                {kirim ? <Loader2 className="size-4 animate-spin" aria-hidden /> : null} Simpan Penilaian {!kirim && <ArrowRight className="size-4" aria-hidden />}
              </button>
            </div>
          </div>
        </>
      )}
      <AppBottomNav id={id} />
    </div>
  )
}

function DaftarButir({ butir, nilai, ubah, mulai = 0 }: {
  butir: string[]; nilai: Record<number, number>
  ubah: (f: (lama: Record<number, number>) => Record<number, number>) => void; mulai?: number
}) {
  return (
    <ol className="mt-4 flex flex-col gap-2.5">
      {butir.map((teks, i) => (
        <li key={teks} className={`rounded-xl border px-4 py-3.5 transition-colors ${nilai[i] ? 'border-violet-200 bg-violet-50/40' : 'border-slate-200 bg-white'}`}>
          <p className="text-[14.5px] font-semibold leading-snug text-slate-900">{mulai + i + 1}. {teks}</p>
          <div className="mt-3 flex items-center justify-between gap-1.5 sm:justify-center sm:gap-3" role="radiogroup" aria-label={teks}>
            {[1, 2, 3, 4, 5].map((n) => (
              <button key={n} type="button" role="radio" aria-checked={nilai[i] === n}
                onClick={() => ubah((lama) => ({ ...lama, [i]: n }))}
                className={`grid size-10 place-items-center rounded-full border text-[14.5px] font-semibold transition-colors ${nilai[i] === n ? 'border-violet-600 bg-violet-600 text-white' : 'border-slate-300 bg-white text-slate-600 hover:border-violet-400'}`}>
                {n}
              </button>
            ))}
          </div>
          <div className="mt-1.5 flex justify-between text-[12px] text-slate-400 sm:mx-auto sm:max-w-[232px]" aria-hidden>
            <span>Sangat tidak setuju</span><span>Sangat setuju</span>
          </div>
        </li>
      ))}
    </ol>
  )
}
