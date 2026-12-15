/* Contoh: showreel 16:9, 16 dtk, 120 BPM (32 ketukan). Konsep: "satu titik oranye membawa mata dari adegan ke adegan".
   Shot tanda tangan: dasbor yang miring ke 3D lalu titik grafiknya ditembus kamera (b16, drop musik).
   Peta ketukan:
   b0–4   hook: "Satu ide | per _layar_" naik dari masker, titik oranye menggelinding masuk di bawahnya
   b4–10  banjir oranye dari titik → composer AI berpendar, perintah diketik, kursor menekan kirim (b9)
   b10–16 banjir dari tombol kirim → kartu dasbor: angka menghitung, grafik menggambar diri, kartu miring ke 3D
   b16–22 zoom menembus kepala grafik (drop) → satu bentuk lewat 4 keadaan: titik → pil → bintang → kotak
   b22–28 iris dari bentuk → diagram Ide → Gerak → Bunyi, titik mengalir
   b28–32 larut → judul akhir "Motion _Desain_" (poster) */
const KONFIG = {
  judul: 'Contoh Showreel Motion Desain', rasio: '16:9', fps: 30, gaya: 'terang', bpm: 120,
  warna: { aksen: '#ff5a1f', aksen2: '#2f6bff' },
  durasiTarget: [15.5, 16.5], dataContoh: true,
  adegan: [
    { id: 'A1', mulai: 'b0', kamera: 'dorong', lapis: [
      { jenis: 'teks', teks: 'Satu ide|per _layar_', ukuran: 150, y: .44, stagger: .07, keluar: 'turun' },
      { jenis: 'garis', titik: [[.18, .74], [.5, .74]], tebal: 3, warna: 'garis', masuk: { jenis: 'tulis', lama: .6 } },
      { jenis: 'bentuk', id: 'titik1', bentuk: 'lingkaran', lebar: 34, x: .5, y: .74, masuk: 'tidak',
        kf: { x: [[0, .18], [1.1, .5, 'outExpo']], putar: [[0, -360], [1.1, 0, 'outExpo']] } }
    ] },
    { id: 'A2', mulai: 'b4', masuk: 'banjir', opsiMasuk: { dari: 'titik1', ke: [.726, .486] }, kamera: { gerak: 'dorong', kuat: .08 }, lapis: [
      { jenis: 'isian', id: 'komposer', y: .46, lebar: 980, tinggi: 150, ukuran: 38, pendar: true, placeholder: 'Ceritakan videomu…',
        teks: 'Buat video peluncuran 15 detik', ketik: { tunda: .5, cps: 17 }, kirim: 2.45 },
      { jenis: 'kursor', jalur: [[0, .86, .9], [2.0, 'komposer', .44, .22]], klik: [2.45] }
    ] },
    { id: 'A3', mulai: 'b10', masuk: 'banjir', opsiMasuk: { dari: [.726, .486], ke: [.5, .5] }, kamera: 'diam', lapis: [
      { jenis: 'kartu', id: 'dasbor', x: .5, y: .5, lebar: 980, tinggi: 600, radius: 34, pisah: 0,
        ubah: [[1.6, { miring: { x: 14, y: -22 } }, 'halus']], isi: [
          { jenis: 'teks', teks: 'Penonton minggu ini', ukuran: 34, rata: 'kiri', x: 56, y: 70, warna: 'redup', masuk: { jenis: 'naik', tunda: .1 } },
          { jenis: 'angka', ke: 48210, ukuran: 110, huruf: 'mono', x: .3, y: .3, masuk: { jenis: 'naik', tunda: .2 }, lama: 1.3 },
          { jenis: 'grafik', id: 'grafik', data: [12, 18, 15, 24, 22, 31, 29, 40], x: .5, y: .7, lebar: 860, tinggi: 260, tunda: .35, lama: 1.4, labelAkhir: '+22%' }
        ] }
    ] },
    { id: 'A4', mulai: 'b16', masuk: 'zoom', opsiMasuk: { dari: [.79, .52] }, kamera: 'tarik', lapis: [
      { jenis: 'bentuk', bentuk: 'lingkaran', lebar: 120, x: .5, y: .45, masuk: 'pegas',
        ubah: [[.6, { lebar: 420, tinggi: 150, radius: 75 }], [1.3, { bentuk: 'bintang', lebar: 300, tinggi: 300 }], [2.0, { bentuk: 'kotak', radius: 48, lebar: 260, tinggi: 260, warna: '#0e0e10' }]] },
      { jenis: 'teks', teks: 'satu bentuk, banyak _keadaan_', ukuran: 64, y: .8, masuk: { jenis: 'naik', tunda: .3 } }
    ] },
    { id: 'A5', mulai: 'b22', masuk: 'iris', opsiMasuk: { dari: [.5, .45], bentuk: 'kotak' }, kamera: { gerak: 'geser-kanan', kuat: .05 }, lapis: [
      { jenis: 'alur', x: .5, y: .5, lebar: 1400, tinggi: 520, ukuran: 40, simpul: [
        { id: 'a', teks: 'Ide', x: .12, y: .5, ikon: 'kilau', t: .1 }, { id: 'b', teks: 'Gerak', x: .5, y: .5, ikon: 'naik', t: .6 }, { id: 'c', teks: 'Bunyi', x: .88, y: .5, ikon: 'mikrofon', sorot: true, t: 1.1 }],
        sambung: [{ dari: 'a', ke: 'b', lengkung: .12 }, { dari: 'b', ke: 'c', lengkung: -.12 }] }
    ] },
    { id: 'A6', mulai: 'b28', akhir: 16, masuk: 'larut', kamera: { gerak: 'dorong', kuat: .025 }, lapis: [
      { jenis: 'teks', teks: 'Motion _Desain_', ukuran: 190, y: .45 },
      { jenis: 'teks', teks: 'satu ide per layar', huruf: 'mono', ukuran: 36, y: .62, warna: 'redup', masuk: { jenis: 'ketik', tunda: .45, cps: 24 }, caret: false }
    ] }
  ],
  musik: { sintesis: 'denyut', vol: .5, drop: 'b16' },
  thumbnail: { t: 'b14' }
};
