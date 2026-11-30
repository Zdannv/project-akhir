// Bentuk data dan pemanggil API. Nama kolom mengikuti keluaran backend apa adanya.

export type Butir = { kode: string; teks: string }
export type Skill = { id: string; nama: string; kategori: string; tipe: string; alias: string[] }

export type Kuesioner = {
  riasec: { skala: string[]; butir: Butir[] }
  bidang: { skala: string[]; butir: (Butir & { nama: string })[] }
  pengalaman: { nilai: number; label: string }[]
  sus: string[]
  penjelasan: string[]
  jenjang: { kode: string; nama: string; rank: number }[]
  kota: string[]
  prodi: { id: string; nama: string }[]
  skill: Skill[]
  tingkat_skill: Record<string, string>
  profesi: { id: string; nama: string }[]
}

export type Masukan = {
  nama: string
  jenis_responden: 'mahasiswa' | 'profesional'
  profesi_aktual: string | null
  kecocokan_profesi: number | null
  jenjang: string
  prodi_id: string | null
  domisili: string
  bersedia_relokasi: boolean
  ekspektasi_gaji: number
  punya_tanggungan: boolean
  riasec: Record<string, number>
  skill: Record<string, number>
  skill_lain: string[]
  bidang: Record<string, number>
  pengalaman_tahun: number | null
  induk?: string | null
}

export type Sumber = {
  judul: string; penyedia: string; url: string; durasi?: string
  jenis: 'dokumentasi' | 'kursus' | 'latihan' | 'panduan' | 'video'
}
export type Proyek = { tingkat: string; judul: string; deskripsi: string }

export type SkillProfesi = {
  skill_id: string
  nama: string
  wajib: boolean
  bobot: number
  catatan: string | null
  tingkat?: number
  label_tingkat?: string
  belajar?: Sumber[]
}

export type Kesenjangan = {
  dimiliki: SkillProfesi[]
  belum: SkillProfesi[]
  wajib_terpenuhi: number
  wajib_total: number
}

export type Alasan = { nada: 'cocok' | 'perhatian'; teks: string }

/** Komponen KBF. `bidang` dan `kesiapan` tidak ada pada isian lama yang belum menjawabnya. */
export type Komponen = { riasec: number; finansial: number; stabilitas: number; bidang?: number; kesiapan?: number }

/** Kueri fuzzy Tahani: derajat keanggotaan tiap predikat; skor = derajat terkecil (AND = minimum). */
export type FuzzyKbf = {
  skor: number
  penentu: string | null
  derajat: Record<string, number>
  nilai: Record<string, number>
  syarat: Record<string, string>
  kueri: string[]
}

export type Rekomendasi = {
  peringkat: number
  profesi_id: string
  nama: string
  sektor: string
  skor: number
  /** metode "fuzzy" (fuzzy query Tahani, bawaan) tanpa bobot; hasil lama memakai pembobotan dan tidak punya `metode`. */
  kbf: { metode?: 'fuzzy' | 'bobot'; skor: number; komponen: Komponen; bobot?: Komponen; fuzzy?: FuzzyKbf }
  /** `kosinus` tidak ada pada hasil yang dihitung sebelum ukuran gabungan dipakai. */
  cbf: { skor: number; cakupan: number; kosinus?: number }
  /** Collaborative filtering berbasis tetangga; hanya ada kalau sudah ada profesional berlabel. */
  knn?: { skor: number; porsi: number; n_tetangga: number; bobot: number; n_kasus: number; k: number }
  /** kNN pada lowongan nyata di sisi skill; tidak ada pada hasil yang dihitung sebelum komponen ini dipakai. */
  knn_lowongan?: { skor: number; porsi: number; n_tetangga: number; bobot: number; n_kasus: number; k: number }
  /** (1 - bobot) x CBF + bobot x kNN lowongan; sama dengan cbf.skor kalau tanpa kNN lowongan. */
  skor_skill?: number
  kode_holland: string
  gaji_min: number
  gaji_maks: number
  pola_kerja: string[]
  kesenjangan: Kesenjangan
  alasan: Alasan[]
}

export type Ringkas = {
  peringkat: number
  profesi_id: string
  nama: string
  sektor: string
  skor: number
  skor_kbf: number
  skor_cbf: number
  skor_skill?: number
  skor_knn_lowongan?: number
  skor_knn?: number
  gaji_min: number
  gaji_maks: number
  pola_kerja: string[]
  kode_holland: string
  deskripsi: string
  senioritas: string
  pengalaman_min_tahun: number
}

export type DataDiri = {
  pengalaman_tahun: number | null
  bidang: Record<string, number> | null
  jenjang: string
  prodi: string | null
  domisili: string
  bersedia_relokasi: boolean
  ekspektasi_gaji: number
  punya_tanggungan: boolean
  skill: { nama: string; tingkat: string }[]
  skill_lain: string[]
}

export type Posisi = { skor: number; skor_cbf: number; cakupan: number; peringkat: number }

export type RingkasTarget = {
  profesi_id: string
  nama: string
  progres: { selesai: number; total: number }
  awal: Posisi | null
  proyeksi: Posisi | null
}

export type SkillRoadmap = {
  skill_id: string; nama: string; wajib: boolean; bobot: number; dicentang: boolean; belajar: Sumber[]
  /** Urutan belajar per kategori (Dasar, Inti, Framework & alat, Soft skill) dan perkiraan jam. */
  kategori: string; lapis: string; estimasi_jam: number
}

export type Roadmap =
  | { target: null }
  | {
      target: {
        profesi_id: string; nama: string; sektor: string; skill_sumber: string
        peta_belajar: { judul: string; url: string } | null; proyek: Proyek[]
      }
      tahap: { kode: string; nama: string; keterangan: string; skill: SkillRoadmap[]; estimasi_jam: number; sisa_jam: number }[]
      dikuasai: { skill_id: string; nama: string; wajib: boolean }[]
      progres: { selesai: number; total: number }
      awal: Posisi | null
      proyeksi: Posisi | null
    }

export type Peneliti = {
  n: number
  n_pakar?: number
  pakar?: Record<string, { 'hit@1': number; 'hit@3': number; 'hit@5': number; mrr: number }>
  presisi?: Record<string, [number, number] | null>
  sus?: [number, number] | null
  penjelasan?: { n: number; butir: [string, number][]; rata: number; ci: [number, number]; setuju: number } | null
  reliabilitas?: Record<string, number | null>
  skill_lain?: [string, number][]
  n_skill?: number
  responden?: {
    id: string; dibuat: string; nama: string; jenis: string; profesi_aktual: string | null
    kode_holland: string; teratas: string | null; posisi_aktual: number | null
    n_dinilai: number; skor_sus: number | null
  }[]
}

export type Tersaring = { profesi_id: string; nama: string; alasan: { kode: string; pesan: string }[] }

export type Hasil = {
  id: string
  nama: string
  dibuat: string
  jenis: string
  hasil: {
    konfigurasi: { alpha: number; metode_riasec: string; top_n: number }
    kode_holland: string
    n_lolos: number
    n_tersaring: number
    profil: { riasec: Record<string, number> }
    rekomendasi: Rekomendasi[]
    peringkat_lengkap: Ringkas[]
    tersaring: Tersaring[]
  }
  umpan_balik: Record<string, boolean>
  skor_sus: number | null
  data_diri: DataDiri
  target: RingkasTarget | null
}

export type Profesi = {
  id: string
  nama: string
  nama_en: string
  sektor: string
  senioritas: string
  pendidikan_min_label: string
  pengalaman_min_tahun: number
  gaji_min: number
  gaji_maks: number
  gaji_median: number
  pola_kerja: string[]
  lokasi: string[]
  semua_kota: boolean
  deskripsi: string
  tanggung_jawab: string[]
  jenjang_karier: string
  soc_code: string
  soc_judul: string
  soc_keyakinan: string
  soc_catatan: string
  riasec: Record<string, number>
  kode_holland: string
  stabilitas: number
  skill_sumber: string
  peta_belajar: { judul: string; url: string } | null
  proyek: Proyek[]
}

export type Detail = {
  profesi: Profesi
  profil: { riasec: Record<string, number> }
  kode_holland_pengguna: string
  penilaian: Rekomendasi | null
  ringkas: Ringkas | null
  tersaring: Tersaring | null
  relevan: boolean | null
  jadi_target: boolean
  catatan_lokasi: string | null
  alpha: number
  kesenjangan: Kesenjangan
  prodi_terkait: string[]
}

async function minta<T>(jalur: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`/api${jalur}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  })
  if (!r.ok) {
    const badan = await r.json().catch(() => null)
    const detail = badan?.detail
    throw new Error(typeof detail === 'string' ? detail : 'Permintaan gagal. Coba lagi.')
  }
  return r.status === 204 ? (undefined as T) : r.json()
}

export const ambilKuesioner = () => minta<Kuesioner>('/kuesioner')
export const kirimMasukan = (m: Masukan) =>
  minta<{ id: string }>('/rekomendasi', { method: 'POST', body: JSON.stringify(m) })
export const ambilHasil = (id: string) => minta<Hasil>(`/rekomendasi/${id}`)
export const ambilDetail = (id: string, pid: string) => minta<Detail>(`/rekomendasi/${id}/profesi/${pid}`)
export const kirimUmpanBalik = (id: string, penilaian: Record<string, boolean>) =>
  minta<void>(`/rekomendasi/${id}/umpan-balik`, { method: 'POST', body: JSON.stringify({ penilaian }) })
export const bukaKode = (kode: string) => minta<{ id: string }>(`/kode/${encodeURIComponent(kode.trim())}`)
export const hapusHasil = (id: string) => minta<void>(`/rekomendasi/${id}`, { method: 'DELETE' })

/** Kode hasil: 10 karakter awal id, ditulis XXXXX-XXXXX supaya mudah dicatat. */
export function kodeHasil(id: string): string {
  const k = id.slice(0, 10).toUpperCase()
  return `${k.slice(0, 5)}-${k.slice(5)}`
}

export const ambilMasukan = (id: string) => minta<Masukan>(`/rekomendasi/${id}/masukan`)
export const pilihTarget = (id: string, profesi_id: string | null) =>
  minta<void>(`/rekomendasi/${id}/target`, { method: 'PUT', body: JSON.stringify({ profesi_id }) })
export const ambilRoadmap = (id: string) => minta<Roadmap>(`/rekomendasi/${id}/roadmap`)
export const centangRoadmap = (id: string, skill_id: string, selesai: boolean) =>
  minta<void>(`/rekomendasi/${id}/roadmap/centang`, { method: 'POST', body: JSON.stringify({ skill_id, selesai }) })
export const ambilPeneliti = (kunci: string) =>
  minta<Peneliti>('/peneliti/ringkasan', { headers: kunci ? { 'X-Kunci': kunci } : {} })
export async function unduhEkspor(kunci: string): Promise<Blob> {
  const r = await fetch('/api/peneliti/ekspor.csv', { headers: kunci ? { 'X-Kunci': kunci } : {} })
  if (!r.ok) throw new Error('Gagal mengunduh data.')
  return r.blob()
}
export const kirimSus = (id: string, jawaban: number[], penjelasan: number[]) =>
  minta<{ skor: number }>(`/rekomendasi/${id}/sus`, { method: 'POST', body: JSON.stringify({ jawaban, penjelasan }) })

/**
 * Pita kecocokan. Hanya cara menyajikan skor; tidak dipakai mesin.
 *
 * Labelnya menggambarkan tingkat kecocokan, bukan anjuran: profesi peringkat
 * satu tetap rekomendasi terbaik untuk orang itu walaupun skornya rendah,
 * jadi menyebutnya "kurang direkomendasikan" saling bertentangan.
 *
 * Ambangnya linguistic hedge Zadeh pada himpunan fuzzy COCOK, dengan titik
 * silang 0,5 (backend/app/fuzzy.py, LABEL_SKOR):
 *   Sangat Cocok  skor^2   >= 0,5  ->  skor >= 0,71
 *   Cocok         skor     >= 0,5
 *   Cukup Cocok   skor^0,5 >= 0,5  ->  skor >= 0,25
 */
export function pita(skor: number): { label: string; nada: 'hijau' | 'biru' | 'kuning' | 'abu' } {
  if (skor >= Math.SQRT1_2) return { label: 'Sangat Cocok', nada: 'hijau' }
  if (skor >= 0.5) return { label: 'Cocok', nada: 'biru' }
  if (skor >= 0.25) return { label: 'Cukup Cocok', nada: 'kuning' }
  return { label: 'Kurang Cocok', nada: 'abu' }
}

export const gaji = (min: number, maks: number) =>
  `Rp${(min / 1e6).toLocaleString('id-ID')}–${(maks / 1e6).toLocaleString('id-ID')} juta/bulan`

export const rupiah = (n: number) => `Rp${(n / 1_000_000).toLocaleString('id-ID', { maximumFractionDigits: 1 })} jt`
export const persen = (x: number) => `${Math.round(x * 100)}%`

export const NAMA_RIASEC: Record<string, string> = {
  R: 'Realistic', I: 'Investigative', A: 'Artistic', S: 'Social', E: 'Enterprising', C: 'Conventional',
}
