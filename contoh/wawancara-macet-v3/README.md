# Wawancara Macet — Revisi v3 (koreksi Fahri 2026-12-31 19:35 WITA)

File revisi v3: `~/workspace/your_files/wawancara-macet-presenter-rara-bang-ojol-revisi-v3.mp4`
30.000 detik, 1080x1920, 30 fps, 900 frame, 54.107.832 byte, tanpa cover, upload manual.
File asli + revisi pertama dipertahankan, tidak ditimpa/dihapus.

## Skala dunia terukur
Karakter 4,04 unit = 1,65 m → 1 m = 2,45 unit.
- Mobil 4,4x1,85x1,55 m; angkot/van 4,8x2,0x2,1 m; motor 2,0 m (jok 0,8 m, stang 1,1 m);
  bus 10,5x2,5x3,1 m.
- Jalan raya dua arah diperlebar: lebar 23,5 unit (~9,6 m), lajur +X z=6,2 & -1,2,
  median markah kuning z=-4,6, lajur berlawanan -X z=-9,2, motor menyelinap z=2,6/-12,2.
- Tiang lampu ~6 m, pohon ~6 m, gedung toko 2-3 lantai (lantai ~3 m, lebar ~10 m),
  halte 6x2,8 m, lampu lalu lintas ~5,5 m, cone 0,75 m.

## Delapan koreksi
1. Mulut tidak melewati hidung: skala viseme dibatasi (sy maks 1,02) dan posisi
   diturunkan; crop marah/kaget/tertawa di qc/.
2. Ukuran kendaraan proporsional terhadap karakter (skala di atas).
3. Pengendara motor duduk di jok, tangan memegang stang swept-back, kaki di
   pijakan besi, stang/fork berbelok halus, roda berputar sesuai kecepatan.
4. Pengemudi mobil duduk di kabin terlihat lewat kaca transparan, kepala di
   bawah atap (tidak tembus), tangan ke arah setir, jok terlihat.
5. Tekstur kendaraan: ban karet beralur (canvas tread + bump), body cat
   clearcoat dengan kilauan specular, kaca transparan reflektif + streak cahaya,
   besi/logam velg-gril-trim-knalpot-pijakan (PBR logam), plastik bumper/spion,
   lampu depan kuning + lampu belakang merah menyala dengan glow lembut
   anti-silau di semua kendaraan (mobil/angkot/motor/bus).
6. Bentuk kendaraan tidak lancip: body/kabin/atap/bumper rounded-box bevel.
7. Jalan dua arah lebar dengan markah lajur/median/zebra jelas.
8. Tiang lampu, pohon, gedung, rumah, halte disesuaikan skala karakter.

## Dipertahankan
Cerita/dialog/caption sama, mic dipegang, lengan proporsional, viseme
emosi/intonasi, tekstur lingkungan PBR, marah pipi merah alis \ /, idle
realistis tanpa putar kepala, kamera shake teriak/cut kaget/whip/tracking,
lari berpindah nyata yaw=arah (jarak lari diperpanjang sesuai skala),
bed tepat 50% suara, -14,16 LUFS TP -0,98 dBTP.

## QC
ffprobe 30.000000 dtk 1080x1920 900 frame; flicker 0 kandidat/900
(max delta luminansi 11,66); blackdetect/freezedetect bersih; audit
narasi-visual 9/9 baris sama timeline. Bukti qc/contact-sheet-v3.jpg,
qc/qc-skala-kendaraan-v3.jpg (skala jalan dua arah, motor duduk pegang stang,
kepala di mobil, lampu depan, bus), qc/crop-mulut-*.jpg, qc/flicker.json.
Render diulang 3x karena QC still menemukan pengemudi tenggelam (idle
menimpa Y) dan tangan belum memegang stang; frame lama frames/frames2
dipertahankan, final dari frames3.

## Batas jujur
Render 720x1280 SwiftShader CPU upscale lanczos 1080x1920, caption full-res;
cast utama GLB chibi penuh tanpa simplify, NPC simplify ringan; shadow map
mati contact blob; kendaraan prosedural rounded low-poly (bukan model pabrikan);
kaca refleksi streak prosedural, bukan ray-traced; suara TTS lokal;
mulut ojol di atas masker agar sinkron terbaca; viseme dari pemetaan
teks+envelope, bukan forced-alignment fonem per milidetik; pengendara latar
kecil di frame utama, bukti duduk/pegang stang di still QC khusus.
