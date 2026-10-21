/**
 * Kode dan tautan hasil, supaya hasil bisa dibuka lagi di perangkat lain.
 *
 * Tanpa akun, satu-satunya pengingat hasil adalah localStorage peramban.
 * Responden yang pindah HP atau membersihkan peramban akan kehilangan
 * hasilnya dan cenderung mengisi ulang, yang membuat data penelitian ganda.
 */
import { Check, Copy, Printer } from 'lucide-react'
import { useState } from 'react'
import { Link } from 'react-router-dom'
import { kodeHasil } from '../api'

export function SimpanHasil({ id, ringkas = false }: { id: string; ringkas?: boolean }) {
  const [tersalin, setTersalin] = useState<'kode' | 'tautan' | null>(null)
  const kode = kodeHasil(id)
  const tautan = `${window.location.origin}/explore/${id}`

  async function salin(teks: string, apa: 'kode' | 'tautan') {
    try {
      await navigator.clipboard.writeText(teks)
    } catch {
      // Clipboard diblokir (mis. bukan HTTPS): pilih teksnya lewat prompt.
      window.prompt('Salin manual:', teks)
    }
    setTersalin(apa)
    setTimeout(() => setTersalin(null), 2000)
  }

  return (
    <section className="rounded-2xl border border-violet-200 bg-violet-50/50 p-4 text-left">
      <p className="text-[14px] font-semibold text-slate-900">Simpan hasilmu</p>
      {!ringkas && (
        <p className="mt-1 text-[14.5px] leading-relaxed text-slate-600">
          Catat kode ini atau simpan tautannya. Dengan kode, hasilmu bisa dibuka lagi dari perangkat mana pun
          lewat halaman utama, tanpa mengisi ulang.
        </p>
      )}
      <div className="mt-3 flex items-center justify-between gap-3 rounded-xl bg-white px-4 py-3 ring-1 ring-violet-200">
        <span>
          <span className="block text-[12px] text-slate-500">Kode hasil</span>
          <span className="block font-mono text-[18px] font-bold tracking-[0.15em] text-slate-900">{kode}</span>
        </span>
        <button type="button" onClick={() => salin(kode, 'kode')} aria-label="Salin kode"
          className="grid size-10 place-items-center rounded-full text-violet-700 transition-colors hover:bg-violet-50">
          {tersalin === 'kode' ? <Check className="size-4" aria-hidden /> : <Copy className="size-4" aria-hidden />}
        </button>
      </div>
      <div className="mt-3 grid gap-2 sm:grid-cols-2">
        <button type="button" onClick={() => salin(tautan, 'tautan')}
          className="inline-flex items-center justify-center gap-2 rounded-full bg-white px-4 py-2.5 text-[14.5px] font-semibold text-slate-800 ring-1 ring-slate-200 transition-colors hover:bg-slate-50">
          {tersalin === 'tautan' ? <Check className="size-4 text-emerald-600" aria-hidden /> : <Copy className="size-4" aria-hidden />}
          {tersalin === 'tautan' ? 'Tautan tersalin' : 'Salin tautan'}
        </button>
        <Link to={`/explore/${id}/cetak`}
          className="inline-flex items-center justify-center gap-2 rounded-full bg-white px-4 py-2.5 text-[14.5px] font-semibold text-slate-800 ring-1 ring-slate-200 transition-colors hover:bg-slate-50">
          <Printer className="size-4" aria-hidden /> Simpan sebagai PDF
        </Link>
      </div>
    </section>
  )
}
