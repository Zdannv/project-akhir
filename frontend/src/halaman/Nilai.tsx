/**
 * Langkah 1 dari 2 bantuan penelitian: menilai kelima rekomendasi di satu
 * layar.
 *
 * Sebelumnya penilaian relevan/tidak hanya ada di layar detail tiap profesi,
 * jadi responden harus membuka kelimanya satu per satu, dan kebanyakan hanya
 * menilai satu atau dua. Hit Rate@K dan Precision@K butuh kelimanya.
 */
import { ArrowRight, ChevronRight, Loader2, ThumbsDown, ThumbsUp } from 'lucide-react'
import { useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ambilHasil, kirimUmpanBalik } from '../api'
import { AppBottomNav, AppTopNav, KepalaLayar } from '../komponen/AppNav'
import { LencanaPita } from '../komponen/profesi'
import { Galat, Memuat } from '../komponen/umum'
import { useData } from '../komponen/useData'

export default function Nilai() {
  const { id = '' } = useParams()
  const navigate = useNavigate()
  const { data, galat, muat } = useData(() => ambilHasil(id), id)
  const [ubahan, setUbahan] = useState<Record<string, boolean>>({})
  const [kirim, setKirim] = useState(false)
  const [gagal, setGagal] = useState<string | null>(null)

  const rek = data?.hasil.rekomendasi ?? []
  const nilai = { ...(data?.umpan_balik ?? {}), ...ubahan }
  const terisi = rek.filter((r) => nilai[r.profesi_id] !== undefined).length

  async function lanjut() {
    setKirim(true)
    setGagal(null)
    try {
      const baru = Object.fromEntries(rek.filter((r) => r.profesi_id in ubahan).map((r) => [r.profesi_id, ubahan[r.profesi_id]]))
      if (Object.keys(baru).length) await kirimUmpanBalik(id, baru)
      navigate(`/explore/${id}/penilaian`)
    } catch (e) {
      setGagal((e as Error).message)
      setKirim(false)
    }
  }

  return (
    <div className="flex min-h-screen flex-col bg-white">
      <AppTopNav id={id} />
      <KepalaLayar ke={`/explore/${id}`} judul="Nilai Rekomendasimu" subjudul="Langkah 1 dari 2 · bantu penelitian" />
      {muat ? <Memuat /> : galat || !data ? (
        <div className="mx-auto w-full max-w-2xl flex-1 p-6"><Galat pesan={galat ?? 'Hasil tidak ditemukan.'} /></div>
      ) : (
        <>
          <main className="mx-auto w-full max-w-2xl flex-1 px-4 pb-8 pt-6 sm:px-6">
            <Langkah aktif={1} />
            <h1 className="mt-5 text-[19px] font-bold tracking-tight text-slate-900">Apakah profesi ini cocok untukmu?</h1>
            <p className="mt-1 text-[14px] leading-relaxed text-slate-600">
              Jawab menurut penilaianmu sendiri, bukan menurut skornya. Tidak ada jawaban benar atau salah.
              Buka detailnya kalau perlu melihat alasan dan skill-nya.
            </p>
            <p className="mt-3 inline-flex rounded-md bg-violet-50 px-2 py-1 text-[12px] font-semibold text-violet-700">{terisi} dari {rek.length} dinilai</p>

            <ol className="mt-4 flex flex-col gap-3">
              {rek.map((r) => {
                const v = nilai[r.profesi_id]
                return (
                  <li key={r.profesi_id} className={`rounded-2xl border p-4 transition-colors ${v === undefined ? 'border-slate-200' : v ? 'border-emerald-200 bg-emerald-50/40' : 'border-slate-300 bg-slate-50'}`}>
                    <div className="flex items-start justify-between gap-3">
                      <div className="min-w-0">
                        <p className="text-[12px] font-semibold text-violet-600">#{r.peringkat} · {r.sektor}</p>
                        <p className="mt-0.5 text-[16px] font-semibold leading-snug text-slate-900">{r.nama}</p>
                      </div>
                      <LencanaPita skor={r.skor} />
                    </div>
                    {r.alasan[0] && <p className="mt-2 text-[14.5px] leading-relaxed text-slate-600">{r.alasan[0].teks}</p>}
                    <Link to={`/explore/${id}/profesi/${r.profesi_id}`} className="mt-2 inline-flex items-center gap-1 text-[14px] font-semibold text-violet-700 hover:text-violet-800">
                      Lihat detail <ChevronRight className="size-3.5" aria-hidden />
                    </Link>
                    <div className="mt-3 grid grid-cols-2 gap-2" role="group" aria-label={`Penilaian ${r.nama}`}>
                      <button type="button" aria-pressed={v === false} onClick={() => setUbahan((u) => ({ ...u, [r.profesi_id]: false }))}
                        className={`inline-flex items-center justify-center gap-2 rounded-full py-2.5 text-[14px] font-semibold transition-colors ${v === false ? 'bg-slate-900 text-white' : 'bg-white text-slate-700 ring-1 ring-slate-200 hover:bg-slate-50'}`}>
                        <ThumbsDown className="size-4" aria-hidden /> Kurang cocok
                      </button>
                      <button type="button" aria-pressed={v === true} onClick={() => setUbahan((u) => ({ ...u, [r.profesi_id]: true }))}
                        className={`inline-flex items-center justify-center gap-2 rounded-full py-2.5 text-[14px] font-semibold transition-colors ${v === true ? 'bg-emerald-600 text-white' : 'bg-white text-slate-700 ring-1 ring-slate-200 hover:bg-slate-50'}`}>
                        <ThumbsUp className="size-4" aria-hidden /> Cocok
                      </button>
                    </div>
                  </li>
                )
              })}
            </ol>
            {gagal && <div className="mt-4"><Galat pesan={gagal} /></div>}
          </main>
          <div className="sticky bottom-[57px] z-20 border-t border-violet-100 bg-[#EDEBFA] px-4 py-3 sm:px-6 lg:bottom-0">
            <div className="mx-auto max-w-2xl">
              <button type="button" disabled={terisi < rek.length || kirim} onClick={lanjut}
                className="flex w-full items-center justify-center gap-2 rounded-full bg-violet-600 px-6 py-3.5 text-[15px] font-semibold text-white transition-colors hover:bg-violet-700 disabled:cursor-not-allowed disabled:bg-violet-300">
                {kirim && <Loader2 className="size-4 animate-spin" aria-hidden />}
                {terisi < rek.length ? `Nilai ${rek.length - terisi} lagi` : 'Lanjut ke Penilaian Sistem'}
                {!kirim && terisi === rek.length && <ArrowRight className="size-4" aria-hidden />}
              </button>
            </div>
          </div>
        </>
      )}
      <AppBottomNav id={id} />
    </div>
  )
}

/** Penanda dua langkah bantuan penelitian, dipakai juga di halaman Penilaian. */
export function Langkah({ aktif }: { aktif: 1 | 2 }) {
  const daftar = ['Nilai 5 rekomendasi', 'Penilaian sistem']
  return (
    <ol className="flex items-center gap-2" aria-label={`Langkah ${aktif} dari 2`}>
      {daftar.map((nama, i) => {
        const n = i + 1
        const selesai = n < aktif
        const kini = n === aktif
        return (
          <li key={nama} className="flex flex-1 items-center gap-2">
            <span className={`grid size-6 shrink-0 place-items-center rounded-full text-[12px] font-bold ${selesai ? 'bg-emerald-500 text-white' : kini ? 'bg-violet-600 text-white' : 'bg-slate-100 text-slate-500'}`}>
              {selesai ? '✓' : n}
            </span>
            <span className={`text-[14px] ${kini ? 'font-semibold text-slate-900' : 'text-slate-500'}`}>{nama}</span>
            {n < daftar.length && <span className="h-px flex-1 bg-slate-200" aria-hidden />}
          </li>
        )
      })}
    </ol>
  )
}
