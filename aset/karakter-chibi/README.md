# Sistem Karakter 3D Chibi Skill Dewa

Dibuat 2026-12-31 atas perintah Fahri: karakter oval bersih ditolak
("Karakter ku jelek pakai karakter sebelumnya aja"), lalu Fahri mengirim
referensi 8 karakter chibi 3D peran Indonesia dan memerintahkan detail
persis keluarga gaya itu, tidak asal-asalan. Karakter orisinal; kostum
peran generik Indonesia mirip keluarga referensi sesuai permintaan Fahri,
tanpa logo/insignia asli dan tanpa klaim menyalin karya orang.

## Proporsi terukur (unit Blender, depan = -Y, tanah z=0)

- Tinggi total ±2,0; kepala tinggi 0,96 (**47%**), lebar 0,92, dalam 0,80,
  superellipsoid eksponen 0,72 (membulat persegi lembut), pusat z=1,52.
- Badan superellipsoid lebar 0,67, dalam 0,53, tinggi 0,76, pusat z=0,70.
- Lengan stubby: bahu (±0,32, 0,94), siku ±(0,44, 0,70), tangan
  ±(0,46, 0,46) pada pose down; radius lengan 0,10/0,082, tangan 0,085.
- Kaki sangat pendek (pinggul z=0,38 ke pergelangan z=0,22), sepatu oval
  0,23 x 0,35 x 0,15.
- Wajah: mata oval 0,124 x 0,17 di x=±0,175, z=1,57, highlight putih;
  blush oranye alpha 0,5 di x=±0,30, z=1,40; hidung mungil z=1,465;
  mulut senyum lebar 0,16; alis kurva bevel 0,013; telinga mungil.

## Material & cahaya

- Principled matte roughness 0,5-0,85; warna hex sRGB **wajib**
  dikonversi linear (`c**2.2`) — tanpa itu warna tercuci pucat (terbukti
  pada render uji pertama, lalu diperbaiki).
- Pola prosedural: batik checker rotasi 45°, sarung wave stripes,
  polka dot geometri; apron/masker/helm/hijab/caping/peci geometri nyata.
- Studio: sun 1,6 + area key 90 + rim 70, world 0,35, shadow catcher
  untuk bayangan kontak, Cycles CPU 24 sample + denoise (hero 32).
  Render individu 560x720 ±35-45 detik/karakter di 4 CPU tanpa GPU.

## Rig / struktur animasi

Hierarki empty pivot per karakter: `<id>_root > _hips > _torso > _head`
(kepala menoleh), `_shoulderL/R > _elbowL/R`, `_hipL/R > _kneeL/R`.
Mesh rigid diparent ke pivot terdekat. Pose lengan siap: down, wave,
wand, point, hold. Varian wajah siap: mata oval/besar/happy/closed,
mulut senyum/bicara/kaget/tertawa/sedih, alis naik/tilt, kacamata,
kumis, jenggot, tahi lalat, bulu mata. Kostum modular lewat konfigurasi
dict di `karakter_chibi.py` (headwear: short/spiky/bob/long/bun/hijab/
cap/caping/peci/helmet/wizard; apron, skirt, sarung, sash, tie, badge,
belt, cloak, wand, mask, socks, polka).

## Isi folder

- `karakter_chibi.py` — generator Blender prosedural (13 karakter +
  6 ekspresi + lingkungan sekolah sihir hero). Jalankan:
  `blender -b --python karakter_chibi.py -- all`
  (`ONLY=id1,id2` untuk subset; `ONLY=skip` hero+ekspor saja).
- `komposit_sheet.py` — contact sheet kartu gelap + label (PIL).
- `karakter-chibi-skill-dewa.blend` — 13 karakter grid + sekolah sihir.
- `karakter-chibi-skill-dewa.glb` — 13 karakter untuk Three.js r188.
- `aksa-chibi-3d.glb` — Aksa saja.
- `renders/` — render individu transparan, multi-sudut, ekspresi.

Bukti gambar final di `~/workspace/your_files/`:
contact-sheet-karakter-3d-chibi-skill-dewa.png (8 peran),
cast-anti-sihir-aksa-chibi-3d.png (5 cast),
hero-cast-anti-sihir-aksa-chibi-3d.png (1080x1920),
multi-sudut-aksa-chibi-3d.png, ekspresi-aksa-chibi-3d.png.

## Perbedaan jujur dari referensi

- Keluarga gaya, proporsi, wajah, dan kostum peran sangat dekat, tetapi
  bukan salinan 1:1: geometri prosedural primitif terdeformasi, bukan
  sculpt organik; tidak ada lipatan kain, helai rambut, atau tekstur
  kulit. Poni rambut pendek terbaca sebagai tiga gundukan lembut.
- Kepala kami sedikit lebih persegi dan badan sedikit lebih ramping dari
  referensi; blush kami lebih tegas; batik kami checker miring, bukan
  motif kawung persis; jenggot kakek lebih membulat.
- Lingkungan hero adalah set sekolah sihir Blender baru bergaya sama
  (menara, banner, jendela menyala, lingkaran anti-sihir), bukan set
  Three.js Episode 1; integrasi ke set 360° Episode 1 dilakukan pada
  revisi lewat GLB.

## Rencana revisi Episode 1 (belum dirender ulang pada tahap ini)

1. Muat `karakter-chibi-skill-dewa.glb` di pipeline Three.js r188
   Episode 1, ganti cast oval dengan Aksa/Liora/Darian/Sinta/Guru
   Mahesa chibi; skala karakter terhadap set disamakan bukti hero.
2. Animasi pivot GLB: head-turn ke lawan bicara, lengan wand/point/wave,
   walk cycle hip/knee + bob, mulut/ekspresi diganti per baris narasi
   (varian siap di generator; untuk Three.js ekspor varian mulut sebagai
   node terpisah dan toggle visible).
3. Pertahankan trek ElevenLabs, timing, caption lower-third, backsound/
   SFX 50%, lingkungan 360°, anti-flicker, audit narasi-visual 25/25;
   render 120,000 detik 1080x1920 30 fps 3.600 frame sebagai file
   revisi baru, file Episode 1 lama tidak ditimpa/dihapus.
4. QC: contact sheet, motion sequence, multi-sudut, ffprobe, loudness.
