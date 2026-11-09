/**
 * Ringkasan hasil yang rapi dicetak atau disimpan sebagai PDF lewat dialog
 * cetak peramban. Tanpa pustaka PDF: dialog cetak sudah bisa "Simpan sebagai
 * PDF" di semua peramban modern, dan hasilnya teks asli yang bisa dicari.
 */
import { ArrowLeft, Printer } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { ambilHasil, gaji, kodeHasil, NAMA_RIASEC, persen, pita } from '../api'
import { Galat, Lambang, Memuat } from '../komponen/umum'
import { useData } from '../komponen/useData'

export default function Cetak() {
  const { id = '' } = useParams()
  const { data, galat, muat } = useData(() => ambilHasil(id), id)
  if (muat) return <Memuat />
  if (galat || !data) return <div className="mx-auto max-w-2xl p-6"><Galat pesan={galat ?? 'Hasil tidak ditemukan.'} /></div>

  const h = data.hasil
  const tanggal = new Date(data.dibuat).toLocaleDateString('id-ID', { day: 'numeric', month: 'long', year: 'numeric' })

  return (
    <div className="min-h-screen bg-slate-100 py-6 print:bg-white print:py-0">
      <div className="mx-auto mb-4 flex max-w-[800px] items-center justify-between gap-3 px-4 print:hidden">
        <Link to={`/explore/${id}`} className="inline-flex items-center gap-1.5 text-[14px] font-medium text-slate-600 hover:text-slate-900">
          <ArrowLeft className="size-4" aria-hidden /> Kembali
        </Link>
        <button type="button" onClick={() => window.print()}
          className="inline-flex items-center gap-2 rounded-full bg-violet-600 px-5 py-2.5 text-[14px] font-semibold text-white hover:bg-violet-700">
          <Printer className="size-4" aria-hidden /> Cetak / Simpan PDF
        </button>
      </div>

      <article className="mx-auto max-w-[800px] bg-white px-8 py-10 text-slate-900 shadow-sm print:max-w-none print:px-0 print:py-0 print:shadow-none">
        <header className="flex items-start justify-between gap-6 border-b border-slate-200 pb-5">
          <div className="flex items-center gap-3">
            <Lambang className="size-10" />
            <div>
              <p className="text-[12px] font-semibold uppercase tracking-wide text-violet-700">Hasil Rekomendasi Profesi TI</p>
              <h1 className="text-[22px] font-bold">{data.nama}</h1>
              <p className="text-[14px] text-slate-500">{data.data_diri.jenjang}{data.data_diri.prodi ? ` · ${data.data_diri.prodi}` : ''} · {tanggal}</p>
            </div>
          </div>
          <div className="text-right">
            <p className="text-[12px] text-slate-500">Kode hasil</p>
            <p className="font-mono text-[15px] font-bold tracking-[0.12em]">{kodeHasil(id)}</p>
          </div>
        </header>

        <section className="mt-6">
          <h2 className="text-[15px] font-bold">Profil minat</h2>
          <p className="mt-1 text-[14.5px] text-slate-700">
            Kode Holland <strong className="tracking-[0.1em]">{h.kode_holland}</strong>: {[...h.kode_holland].map((c) => NAMA_RIASEC[c]).join(', ')}.
          </p>
        </section>

        <section className="mt-6">
          <h2 className="text-[15px] font-bold">Lima profesi paling cocok</h2>
          <table className="mt-3 w-full border-collapse text-left text-[14px]">
            <thead>
              <tr className="border-b border-slate-300 text-[12px] text-slate-500">
                <th className="py-2 pr-2 font-semibold">#</th>
                <th className="py-2 pr-2 font-semibold">Profesi</th>
                <th className="py-2 pr-2 font-semibold">Kecocokan</th>
                <th className="py-2 pr-2 font-semibold">Profil</th>
                <th className="py-2 pr-2 font-semibold">Skill</th>
                <th className="py-2 font-semibold">Gaji / bulan</th>
              </tr>
            </thead>
            <tbody>
              {h.rekomendasi.map((r) => (
                <tr key={r.profesi_id} className="border-b border-slate-200 align-top">
                  <td className="py-2.5 pr-2">{r.peringkat}</td>
                  <td className="py-2.5 pr-2"><span className="font-semibold">{r.nama}</span><br /><span className="text-[12px] text-slate-500">{r.sektor}</span></td>
                  <td className="py-2.5 pr-2"><span className="font-semibold">{persen(r.skor)}</span><br /><span className="text-[12px] text-slate-500">{pita(r.skor).label}</span></td>
                  <td className="py-2.5 pr-2">{persen(r.kbf.skor)}</td>
                  <td className="py-2.5 pr-2">{persen(r.skor_skill ?? r.cbf.skor)}</td>
                  <td className="py-2.5">{gaji(r.gaji_min, r.gaji_maks)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <p className="mt-2 text-[12px] leading-relaxed text-slate-500">
            Kecocokan = gabungan kecocokan profil (minat, bidang, kesiapan, kondisi) dan kecocokan skill{h.rekomendasi[0]?.knn_lowongan ? ' (kebutuhan skill profesi dan kemiripan dengan lowongan IT nyata)' : ''}, masing-masing berbobot sama
            {h.rekomendasi[0]?.knn ? ', ditambah kemiripan dengan profesional TI yang profilnya paling mirip' : ''}.
          </p>
        </section>

        {h.rekomendasi.map((r) => (
          <section key={r.profesi_id} className="mt-6 break-inside-avoid">
            <h3 className="text-[14px] font-bold">{r.peringkat}. {r.nama}</h3>
            <ul className="mt-1.5 list-disc pl-5 text-[14px] leading-relaxed text-slate-700">
              {r.alasan.map((a) => <li key={a.teks}>{a.teks}</li>)}
            </ul>
            {r.kesenjangan.belum.length > 0 && (
              <p className="mt-1.5 text-[14px] text-slate-700">
                <span className="font-semibold">Skill yang perlu dikembangkan:</span>{' '}
                {r.kesenjangan.belum.slice(0, 8).map((s) => s.nama).join(', ')}
                {r.kesenjangan.belum.length > 8 && `, dan ${r.kesenjangan.belum.length - 8} lainnya`}.
              </p>
            )}
          </section>
        ))}

        <footer className="mt-8 border-t border-slate-200 pt-4 text-[12px] leading-relaxed text-slate-500">
          Rekomendasi ini bahan pertimbangan, bukan keputusan. Buka lagi hasil lengkap dan roadmap-mu di{' '}
          {window.location.origin} dengan kode di atas.
        </footer>
      </article>
    </div>
  )
}
