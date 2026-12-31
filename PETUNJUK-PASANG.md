# Petunjuk Pasang Skill 3D Muse di Akun Muse Lain

Paket ini dibuat 2026-12-31 agar akun Muse lain Fahri menghasilkan video
3D dengan standar yang sama persis seperti "Wawancara Macet revisi v3".

## Cara pasang (untuk Fahri)

1. Unduh file `Skill-3D-Muse.zip` dari chat ini ke HP/komputer.
2. Di akun Muse yang lain, unggah file ZIP itu ke chat, lalu ucapkan
   persis perintah ini:

   > Ini file Skill-3D-Muse.zip. Tolong ekstrak, pasang semua folder di
   > dalamnya ke ~/workspace/custom-skills/ (SKILL.md utama Skill 3D Muse
   > jadikan skill bernama skill-3d-muse, folder custom-skills/* salin apa
   > adanya, folder aset/ dan contoh/ simpan di workspace), baca SKILL.md
   > utamanya, lalu laporkan hasil pemasangan dan Doctor/QC-nya. Jangan
   > hapus atau timpa apa pun tanpa persetujuanku; bila ada folder yang
   > sudah ada, tanyakan dulu. Setelah terpasang, setiap video animasi 3D
   > yang kuminta wajib memakai Skill 3D Muse.

3. Tunggu Muse lain melaporkan pemasangan selesai, lalu minta video
   seperti biasa, misalnya: "Buatkan video animasi 3D 30 detik pakai
   Skill 3D Muse, cerita ..." — sebut "pakai Skill 3D Muse" pada
   permintaan pertama agar standarnya langsung dipakai.

## Isi paket

- `SKILL.md` — Skill 3D Muse utama (standar terkonsolidasi terbaru).
- `custom-skills/` — 16 skill pendukung: skill-dewa, skill-dewa-turbo,
  cartoon-audio-short, blender-karakter-chibi-3d, akting-animasi-energik,
  kameramen-sinematik, material-tekstur-pro, lighting-color-sinematik,
  shader-vfx-energik, sound-design-ambience, threejs-aaa-vfx-builder,
  threejs-cinematic-scenes, scenario-blender-animation,
  scenario-blender-expert, scenario-blender-previs-storyboard,
  blender-skills (router). Vendor Three.js r188 ada di
  custom-skills/skill-dewa/vendor/.
- `aset/karakter-chibi/` — GLB cast + 8 peran kualitas penuh, GLB Aksa,
  file .blend, skrip pembangun, README karakter.
- `contoh/wawancara-macet-v3/` — kode/template produksi acuan (index.html,
  edit.py, render-range.mjs, timeline, caption, tekstur, QC README) tanpa
  frame render besar; GLB karakternya sama dengan aset/karakter-chibi.
- `README.md` — lisensi pihak ketiga. `MANIFEST.txt` — daftar isi +
  ukuran + SHA256 tiap file.

## Dependensi di komputer Muse lain

- Node.js (v24 teruji) + npm, Python 3.12 (numpy, Pillow, scipy),
  FFmpeg (libx264/AAC). Render Three.js headless memakai Chromium/
  SwiftShader CPU; tidak perlu GPU.
- Blender 5.2 LTS opsional untuk membuat/mengubah aset GLB (Eevee headless
  butuh libEGL; rute teruji Cycles CPU / ekspor GLB ke Three.js r188).
- Tidak ada API berbayar, login, kredit, atau cloud yang dibutuhkan.
  Suara: trek ElevenLabs Fahri atau TTS lokal.

## Batas jujur

Hasil "sama persis" berarti standar, aset, dan QC yang sama; kecepatan
render bergantung CPU akun tersebut (acuan: 4 CPU/7,8 GiB RAM tanpa GPU,
render 720x1280 upscale lanczos ke 1080x1920). Bukan fotorealistik,
bukan path tracing, bukan simulasi fluida fisik penuh. Paket ini tidak
berisi kredensial, token, data pribadi, atau katalog warung.
