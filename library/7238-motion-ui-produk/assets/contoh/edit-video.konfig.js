/* Contoh mode edit: video mentah bicara ke kamera (16:9) → Shorts 9:16. Langkah:
   1) jalankan.py potong _kerja/klip/mentah.mp4 _kerja/audio/klip            (jeda/ehm dibuang, cetak segmen bernomor)
   2) jalankan.py rakit _kerja/konfig.js _kerja/film.html --klip utama=_kerja/audio/klip/potong.mp4
        --naskah _kerja/audio/klip/naskah.txt --narasi _kerja/audio/klip/narasi.mp3 --kata _kerja/audio/klip/kata.json
        --potong _kerja/audio/klip/segmen.json --rapatkan 0 --mulai 0
   Baris naskah hasil potong = satu baris per segmen (L01, L02, …), jadi grafis bisa ditempel ke 'L02', 'L04.w3'. */
const KONFIG = {
  judul: 'Contoh edit video mentah', rasio: '9:16', fps: 30, gaya: 'gelap', kameraBawaan: 'tidak',
  caption: { gaya: 'kata', maks: 2 },
  adegan: [
    { id: 'A1', mulai: 0, lama: 1, lapis: [
      { jenis: 'klip', sumber: 'utama', lebar: 1, tinggi: 1, ikutNarasi: true, fokus: [.5, .5] },
      { jenis: 'teks', teks: '3 kesalahan|bikin _sepi_', ukuran: 96, y: .2, latar: true, sampai: 'L01.akhir', keluar: 'naik' },
      { jenis: 'pil', teks: 'Pertama', y: .2, dari: 'L02', sampai: 'L03.akhir', warna: 'aksen', keluar: 'kecil' },
      { jenis: 'pil', teks: 'Kedua', y: .2, dari: 'L04', warna: 'aksen' }
    ] }
  ]
};
