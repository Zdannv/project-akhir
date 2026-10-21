/**
 * Bandingkan dua sampai tiga profesi berdampingan: skor dan rinciannya, skill
 * yang masih kurang, serta syarat dan gaji. Isinya diambil dari endpoint
 * detail yang sama dengan layar detail profesi, jadi angkanya pasti sama.
 */
import { CheckCircle2, Plus, X } from 'lucide-react'
import { useEffect, useState, type ReactNode } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import { ambilDetail, ambilHasil, gaji, persen, type Detail } from '../api'
import { AppBottomNav, AppTopNav, KepalaLayar } from '../komponen/AppNav'
import { LencanaPita } from '../komponen/profesi'
import { Batang, Galat, Memuat } from '../komponen/umum'
import { useData } from '../komponen/useData'

const MAKS = 3

export default function Bandingkan() {
  const { id = '' } = useParams()
  const [param, setParam] = useSearchParams()
  const { data, galat, muat } = useData(() => ambilHasil(id), id)
  const daftar = data?.hasil.peringkat_lengkap ?? []
  // Kurang dari dua (mis. datang dari layar detail dengan satu profesi):
  // dilengkapi dengan profesi teratas yang belum dipilih.
  const dariUrl = (param.get('p')?.split(',').filter(Boolean) ?? []).slice(0, MAKS)
  const dipilih = [...dariUrl, ...daftar.map((p) => p.profesi_id).filter((x) => !dariUrl.includes(x))].slice(0, Math.max(2, dariUrl.length))

  const [detail, setDetail] = useState<Record<string, Detail>>({})
  const [gagal, setGagal] = useState<string | null>(null)
  useEffect(() => {
    const kurang = dipilih.filter((pid) => !detail[pid])
    if (!kurang.length) return
    let hidup = true
    Promise.all(kurang.map((pid) => ambilDetail(id, pid)))
      .then((hasil) => hidup && setDetail((d) => ({ ...d, ...Object.fromEntries(hasil.map((x) => [x.profesi.id, x])) })))
      .catch((e) => hidup && setGagal((e as Error).message))
    return () => { hidup = false }
  }, [id, dipilih.join(','), detail]) // eslint-disable-line react-hooks/exhaustive-deps

  const atur = (baru: string[]) => setParam({ p: baru.join(',') }, { replace: true })
  const kolom = dipilih.map((pid) => detail[pid]).filter(Boolean) as Detail[]

  return (
    <div className="flex min-h-screen flex-col bg-white">
      <AppTopNav id={id} />
      <KepalaLayar ke={`/explore/${id}`} judul="Bandingkan Profesi" subjudul="Lihat dua atau tiga profesi berdampingan" />
      {muat ? <Memuat /> : galat || !data ? (
        <div className="mx-auto w-full max-w-2xl flex-1 p-6"><Galat pesan={galat ?? 'Hasil tidak ditemukan.'} /></div>
      ) : (
        <main className="mx-auto w-full max-w-5xl flex-1 px-4 pb-12 pt-6 sm:px-6">
          <div className="flex flex-wrap items-center gap-2">
            {dipilih.map((pid) => (
              <span key={pid} className="inline-flex items-center gap-1.5 rounded-full bg-violet-50 py-1.5 pl-3 pr-1.5 text-[14.5px] font-medium text-violet-800 ring-1 ring-violet-200">
                {daftar.find((p) => p.profesi_id === pid)?.nama ?? pid}
                {dipilih.length > 2 && (
                  <button type="button" onClick={() => atur(dipilih.filter((x) => x !== pid))} aria-label="Hapus dari perbandingan"
                    className="grid size-6 place-items-center rounded-full hover:bg-violet-100"><X className="size-3.5" aria-hidden /></button>
                )}
              </span>
            ))}
            {dipilih.length < MAKS && (
              <label className="relative inline-flex items-center gap-1.5 rounded-full border border-dashed border-slate-300 px-3 py-1.5 text-[14.5px] text-slate-600 hover:border-violet-400">
                <Plus className="size-3.5" aria-hidden /> Tambah profesi
                <select value="" onChange={(e) => e.target.value && atur([...dipilih, e.target.value])}
                  className="absolute inset-0 cursor-pointer opacity-0" aria-label="Tambah profesi untuk dibandingkan">
                  <option value="">Pilih profesi</option>
                  {daftar.filter((p) => !dipilih.includes(p.profesi_id)).map((p) => (
                    <option key={p.profesi_id} value={p.profesi_id}>{p.peringkat}. {p.nama} ({persen(p.skor)})</option>
                  ))}
                </select>
              </label>
            )}
          </div>

          {gagal && <div className="mt-4"><Galat pesan={gagal} /></div>}
          {kolom.length < dipilih.length ? <Memuat /> : (
            <div className="mt-6 overflow-x-auto">
              <table className="w-full min-w-[560px] border-separate border-spacing-0 text-left text-[14px]">
                <thead>
                  <tr>
                    <th className="w-[26%] pb-3" />
                    {kolom.map((d) => (
                      <th key={d.profesi.id} className="px-3 pb-3 align-top">
                        <Link to={`/explore/${id}/profesi/${d.profesi.id}`} className="text-[15.5px] font-bold leading-snug text-slate-900 hover:text-violet-700">{d.profesi.nama}</Link>
                        <p className="text-[13.5px] font-normal text-slate-500">{d.profesi.sektor}</p>
                        {d.ringkas && <div className="mt-2"><LencanaPita skor={d.ringkas.skor} /></div>}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  <Kelompok judul="Kecocokan" n={kolom.length} />
                  <Baris label="Peringkat">{kolom.map((d) => d.ringkas ? `#${d.ringkas.peringkat}` : 'Tidak diikutkan')}</Baris>
                  <Baris label="Kecocokan profil" ket="minat, bidang, kesiapan, kondisi">{kolom.map((d) => d.ringkas && <Nilai x={d.ringkas.skor_kbf} />)}</Baris>
                  <Baris label="Kecocokan skill">{kolom.map((d) => d.ringkas && <Nilai x={d.ringkas.skor_cbf} />)}</Baris>
                  <Baris label="Skill wajib terpenuhi">{kolom.map((d) => `${d.kesenjangan.wajib_terpenuhi} dari ${d.kesenjangan.wajib_total}`)}</Baris>
                  <Baris label="Skill yang masih kurang">
                    {kolom.map((d) => d.kesenjangan.belum.length === 0
                      ? <span className="inline-flex items-center gap-1 text-emerald-700"><CheckCircle2 className="size-4" aria-hidden /> Semua dimiliki</span>
                      : <span className="text-slate-700">{d.kesenjangan.belum.slice(0, 5).map((s) => s.nama).join(', ')}{d.kesenjangan.belum.length > 5 && ` +${d.kesenjangan.belum.length - 5}`}</span>)}
                  </Baris>

                  <Kelompok judul="Syarat & kondisi kerja" n={kolom.length} />
                  <Baris label="Kode minat">{kolom.map((d) => <span className="font-semibold tracking-[0.1em]">{d.profesi.kode_holland}</span>)}</Baris>
                  <Baris label="Pendidikan minimal">{kolom.map((d) => d.profesi.pendidikan_min_label)}</Baris>
                  <Baris label="Pengalaman">{kolom.map((d) => d.profesi.pengalaman_min_tahun === 0 ? 'Tanpa pengalaman' : `${d.profesi.pengalaman_min_tahun}+ tahun`)}</Baris>
                  <Baris label="Senioritas">{kolom.map((d) => d.profesi.senioritas)}</Baris>
                  <Baris label="Pola kerja">{kolom.map((d) => <span className="capitalize">{d.profesi.pola_kerja.join(' / ')}</span>)}</Baris>
                  <Baris label="Kisaran gaji / bulan">{kolom.map((d) => gaji(d.profesi.gaji_min, d.profesi.gaji_maks))}</Baris>
                </tbody>
              </table>
            </div>
          )}
        </main>
      )}
      <AppBottomNav id={id} />
    </div>
  )
}

function Kelompok({ judul, n }: { judul: string; n: number }) {
  return (
    <tr>
      <td colSpan={n + 1} className="pb-2 pt-6 text-[12px] font-bold uppercase tracking-wide text-violet-600">{judul}</td>
    </tr>
  )
}

function Baris({ label, ket, children }: { label: string; ket?: string; children: ReactNode[] }) {
  return (
    <tr>
      <th scope="row" className="border-t border-slate-200 py-3 pr-3 align-top text-[14.5px] font-medium text-slate-600">
        {label}
        {ket && <span className="block text-[12px] font-normal text-slate-400">{ket}</span>}
      </th>
      {children.map((isi, i) => (
        <td key={i} className="border-t border-slate-200 px-3 py-3 align-top text-slate-900">{isi ?? '—'}</td>
      ))}
    </tr>
  )
}

function Nilai({ x }: { x: number }) {
  return (
    <div className="max-w-[160px]">
      <span className="font-semibold tabular-nums">{persen(x)}</span>
      <div className="mt-1"><Batang nilai={x} /></div>
    </div>
  )
}
