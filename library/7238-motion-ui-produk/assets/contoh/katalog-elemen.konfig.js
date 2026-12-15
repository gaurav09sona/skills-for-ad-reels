/* Katalog elemen: hampir semua jenis elemen + perpindahan dalam satu film uji (16:9, 23 dtk). Rujukan cepat cara menulis
   tiap elemen; bukan contoh gaya (terlalu banyak teknik dalam satu film). */
const KONFIG = {
  judul: 'Katalog elemen motion desain', rasio: '16:9', fps: 30, gaya: 'terang', bpm: 120, dataContoh: true,
  adegan: [
    { id: 'A1', lama: 2.5, kamera: 'dorong', lapis: [
      { jenis: 'teks', teks: 'Satu ide per _layar_', ukuran: 120, y: .45 },
      { jenis: 'teks', teks: 'ketik ini pelan-pelan', huruf: 'mono', ukuran: 34, y: .62, masuk: { jenis: 'ketik', tunda: .5 } }
    ] },
    { id: 'A2', lama: 3, masuk: 'banjir', opsiMasuk: { dari: [.5, .5] }, lapis: [
      { jenis: 'isian', id: 'isi1', y: .4, teks: 'Buatkan rencana makan seminggu', placeholder: 'Tanya apa saja…', pendar: true, kirim: 2.2, ketik: { tunda: .3 } },
      { jenis: 'papanKetik', ikut: 'isi1', y: .78, lebar: 700, tinggi: 260 },
      { jenis: 'kursor', jalur: [[0, .9, .9], [1.9, 'isi1', .42, .2]], klik: [2.2] }
    ] },
    { id: 'A3', lama: 3, masuk: 'sapu', lapis: [
      { jenis: 'kartu', x: .3, y: .5, lebar: 520, tinggi: 520, miring: { y: 18, x: 8 }, pisah: 40, isi: [
        { jenis: 'teks', teks: 'Pendapatan', ukuran: 30, rata: 'kiri', x: 40, y: 60, warna: 'redup' },
        { jenis: 'angka', ke: 128400, awalan: 'Rp', ukuran: 72, x: .5, y: .35, huruf: 'mono' },
        { jenis: 'grafik', data: [3, 5, 4, 7, 6, 9, 12], x: .5, y: .72, lebar: 440, tinggi: 200, labelAkhir: '+22%' }
      ] },
      { jenis: 'batang', x: .72, y: .5, data: [{ label: 'Sen', nilai: 3 }, { label: 'Sel', nilai: 6 }, { label: 'Rab', nilai: 4 }, { label: 'Kam', nilai: 8 }], sorot: 3, lebar: 600, tinggi: 420 }
    ] },
    { id: 'A4', lama: 3, masuk: 'dorong', lapis: [
      { jenis: 'hp', x: .3, y: .5, lebar: 380, isi: [
        { jenis: 'chat', x: .5, y: .55, lebar: .9, tinggi: .7, pesan: [{ dari: 'saya', teks: 'Halo, bisa bantu?', t: .3 }, { dari: 'dia', teks: 'Tentu, mau mulai dari mana?', t: 1.1 }, { dari: 'saya', teks: 'Dari yang paling murah', t: 2 }] }
      ] },
      { jenis: 'notif', x: .7, y: .25, app: 'Bank', judul: 'Transfer masuk', teks: 'Rp250.000 dari Budi', dari: .6 },
      { jenis: 'toggle', x: .62, y: .5, nyala: [[1, true], [2.2, false]] },
      { jenis: 'slider', x: .75, y: .65, lebar: 420, nilai: [[.8, 72]] },
      { jenis: 'tab', x: .72, y: .82, item: ['Ringkas', 'Grafik', 'Data'], aktif: [[1.2, 1], [2.2, 2]] },
      { jenis: 'pemuat', x: .85, y: .5, selesai: 1.8 }
    ] },
    { id: 'A5', lama: 3, masuk: 'zoom', lapis: [
      { jenis: 'alur', x: .5, y: .5, lebar: 1400, tinggi: 600, simpul: [{ id: 'a', teks: 'Masukan', x: .1, y: .5, ikon: 'file' }, { id: 'b', teks: 'Proses', x: .5, y: .2, ikon: 'pengaturan' }, { id: 'c', teks: 'Hasil', x: .9, y: .5, sorot: true }], sambung: [{ dari: 'a', ke: 'b' }, { dari: 'b', ke: 'c' }] },
      { jenis: 'waktu', x: .5, y: .85, lebar: 1300, item: [{ label: '2019', teks: 'Mulai' }, { label: '2021', teks: 'Tumbuh' }, { label: '2024', teks: 'Besar' }] }
    ] },
    { id: 'A6', lama: 3, masuk: 'iris', lapis: [
      { jenis: 'bentuk', bentuk: 'lingkaran', lebar: 220, x: .25, y: .5, ubah: [[.6, { lebar: 300, tinggi: 160, radius: 30 }], [1.4, { bentuk: 'bintang', warna: '#111111' }]] },
      { jenis: 'garis', titik: [[.4, .3], [.5, .6], [.6, .3]], panah: true },
      { jenis: 'maskot', x: .78, y: .5, ekspresi: [[0, 'senang'], [1.5, 'kaget']], lompat: [1] },
      { jenis: 'partikel', x: .5, y: .82, teks: 'HALO', ukuran: 160, lebar: 900, tinggi: 260, alasan: 'membentuk kata' },
      { jenis: 'ikon', nama: 'petir', x: .5, y: .15, latar: true, ukuran: 60 }
    ] },
    { id: 'A7', lama: 3, masuk: 'larut', lapis: [
      { jenis: 'kode', x: .3, y: .5, teks: 'const hasil = await tanya("halo")\n// tampilkan\nprint(hasil)', judul: 'app.js', ketik: { tunda: .2 } },
      { jenis: 'terminal', x: .72, y: .5, lebar: 700, tinggi: 400, baris: [{ teks: 'npm run build', t: .2 }, { teks: 'selesai dalam 1.2 dtk', jenis: 'sukses', t: 1.4 }] }
    ] },
    { id: 'A8', lama: 2.5, masuk: 'kilat', lapis: [
      { jenis: 'jendela', x: .5, y: .5, lebar: 1100, tinggi: 640, judul: 'Dasbor', isi: [
        { jenis: 'donat', x: .25, y: .5, data: [{ nilai: 60 }, { nilai: 25 }, { nilai: 15 }], tengah: '60%', ukuran: 300 },
        { jenis: 'daftar', x: .68, y: .5, lebar: 520, item: ['Rencana', 'Belanja', { teks: 'Masak', sub: 'tiap pagi' }], centang: true },
        { jenis: 'putar', x: .68, y: .15, lebar: 400, item: ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat'], berhenti: 2, ukuran: 30 }
      ] }
    ] }
  ],
  lapis: [
    { jenis: 'pil', teks: 'Mulai sekarang', x: .5, y: .9, dari: 'A8', tekan: [.6], ubah: [[1.2, { lebar: 1920, tinggi: 1080, radius: 0, y: .5 }]] }
  ],
  musik: { sintesis: 'denyut', vol: .45, drop: 'A3' }
};
