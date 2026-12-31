---
name: skill-3d-muse
description: Skill 3D Muse — paket lengkap pembuatan video animasi 3D chibi profesional Fahri (standar Wawancara Macet v3, 2026-12-31). Gunakan untuk setiap video animasi 3D Fahri di akun Muse mana pun agar hasil render sama persis standarnya.
---

# Skill 3D Muse

Paket portabel standar video 3D Fahri, dikonsolidasikan 2026-12-31 setelah
Fahri menilai "Wawancara Macet — Presenter Rara & Bang Ojol revisi v3"
hampir sempurna. Skill ini adalah pintu masuknya; skill pendukung ada di
folder `custom-skills/` paket ini dan WAJIB dibaca sesuai kebutuhan:
skill-dewa (sutradara/QC), skill-dewa-turbo (kecepatan/checkpoint),
cartoon-audio-short + references/standar-fahri.md, blender-karakter-chibi-3d,
akting-animasi-energik, kameramen-sinematik, material-tekstur-pro,
lighting-color-sinematik, shader-vfx-energik, sound-design-ambience,
threejs-aaa-vfx-builder, threejs-cinematic-scenes,
scenario-blender-animation/expert/previs-storyboard, blender-skills.
Aset kunci di `aset/karakter-chibi/` (GLB cast + 8 peran + .blend + README),
contoh produksi acuan di `contoh/wawancara-macet-v3/`.
Bila ada konflik antar-skill, standar di dokumen ini yang menang.

## Format dan alur wajib

1. Format: 1080x1920, 30 fps, durasi tepat sesuai perintah (standar 60.000
   detik/1.800 frame; seri 120 detik; uji 30 detik bila diminta). Tanpa
   cover/thumbnail. Upload manual oleh Fahri; jangan jadwalkan harian dan
   jangan unggah otomatis tanpa perintah eksplisit.
2. Alur: cerita orisinal (cek story-log, jangan mengulang) -> naskah dialog
   Indonesia energik realistis (kirim segera bila Fahri meminta naskah) ->
   suara (trek ElevenLabs Fahri dipakai penuh: rapikan jeda dulu, lalu tempo
   pitch-preserved; atau TTS lokal beda gender/usia, tidak robotik/melamun)
   -> previs shot list -> bangun set 360 + cast -> animasi per baris dialog
   (action sheet: pose, ekspresi, kamera, SFX per baris) -> render chunk
   checkpoint/resume (Turbo) -> edit audio/caption -> QC gerbang -> kirim
   MP4 + caption siap salin (hook + pertanyaan komentar + 3-5 hashtag).
3. Tema mengikuti event tanggal kalender Indonesia, bukan musim; cuaca
   berotasi, hujan bukan bawaan. Hook 2 detik pertama, eskalasi, twist,
   pertanyaan komentar, loop atau cliffhanger episode.

## Karakter chibi 3D (standar utama)

- Volumetrik chibi detail seperti referensi Fahri 2026-12-31: kepala
  superellipsoid ~47% tinggi total, pipi blush oranye, mata oval besar
  ber-highlight, alis, hidung/mulut/telinga kecil, badan bulat kecil,
  lengan pendek stubby, kaki sangat pendek, sepatu oval, kostum detail
  terbaca per peran. Karakter/cerita/aset tetap orisinal.
- KUALITAS TIDAK DITURUNKAN: cast utama memakai GLB asli kualitas penuh,
  DILARANG simplify/decimate cast utama (ratio 0,04 pernah membuat hasil
  kaku dan ditolak Fahri). NPC latar boleh simplify ringan hanya bila A/B
  still membuktikan bedanya tidak terlihat. Render minimal 720x1280 lalu
  upscale lanczos ke 1080x1920 (caption full-res); jangan render 360x640.
  Kualitas mengalahkan kecepatan/token pada produksi yang Fahri minta.
- Rig pivot hierarkis root>pinggul>torso>kepala, bahu>siku, pinggul>lutut.
  Lengan proporsional chibi: JANGAN diperbesar/dipanjangkan (pernah terlihat
  seperti gorila); gestur terbaca lewat pose bahu/siku/badan.
- Alis: sedih "/ \" (ujung dalam naik, luar turun), marah "\ /" (ujung dalam
  turun, luar naik). Dilarang miring sejajar "/ /" atau "\ \".
- Mulut: viseme bervariasi mengikuti ekspresi, emosi, dan intonasi, jangan
  disamakan semua (A lebar, O bulat, U kecil, E/I melebar bergigi, F/V gigi
  atas, M/B/P tertutup; marah menyeringai gigi, teriak besar, kaget O kecil,
  tertawa lebar, terengah). Amplitudo mengikuti envelope suara. Mulut
  TERBUKA terlihat saat berbicara, hanya pembicara yang mulutnya bergerak,
  dan mulut TIDAK boleh melewati hidung.
- Mimik + gerak tubuh mengekspresikan isi bicara: kesal/marah wajah sedikit
  memerah, alis \ /, gerakan tangan mengikuti cara bicara (menunjuk,
  mengusap wajah, menghentak) sesuai situasi.
- Idle realistis: napas, bob halus, kedip fase berbeda, ekspresi wajah
  sesuai suasana, pandangan ke lawan bicara termotivasi. DILARANG
  memutar-mutar kepala; karakter tidak berbicara tidak boleh seperti patung,
  termasuk NPC latar.
- Akting energik responsif tidak lamban: anticipation, squash-stretch,
  overshoot, follow-through, snap 2-6 frame pada kata kunci, hold ekspresi
  8-16 frame, reaksi <=4 frame setelah kata kunci, rantai mata>kepala>
  torso>lengan, NPC bereaksi berjenjang. Kepala menoleh ke lawan bicara.
- Jalan/lari: yaw badan = arah gerak (tidak menyamping/sliding), kaki
  bergantian lutut menekuk, lengan berayun berlawanan kaki. Lari berpindah
  posisi nyata dengan kecepatan/stride sesuai tanah, bukan lari di tempat.
- Prop benar-benar dipegang: mikrofon menempel di tangan presenter setiap
  frame, diarahkan ke mulut sendiri/lawan bicara sesuai giliran, tetap
  dipegang saat berlari. Berlaku untuk semua prop (tongkat, gelas, alat).

## Lingkungan, skala dunia, kendaraan

- Set 3D utuh 360 derajat semirealistis rapi: bangunan/prop selesai
  depan/samping/belakang/atas, tanah/jalan/rumput/langit berlanjut
  mengelilingi set, kamera bebas segala arah tanpa backdrop kosong.
  Buktikan dengan contact sheet multi-sudut dari geometri yang sama.
- Tekstur PBR di mana-mana (material-tekstur-pro): aspal, trotoar batu,
  dinding bata, atap genteng, kayu, kain/batik, rumput; basecolor+normal+
  roughness+AO, tileable, anisotropy anti-shimmer. Bangunan tidak polos.
  Pohon berbatang-beranting-berdaun, bukan bola blob. Lighting preset
  (pagi/siang/golden hour/senja/malam biru/interior/sekolah sihir), langit
  konsisten, glow lampu lembut tanpa garis vektor dan tidak silau.
- Skala dunia terukur konsisten (acuan v3: karakter 4,04 unit = 1,65 m,
  1 m = 2,45 unit): mobil ~4,4x1,85x1,55 m, angkot ~4,8 m, motor ~2,0 m
  (jok 0,8 m, stang 1,1 m), bus ~10,5x2,5x3,1 m, jalan dua arah ~9,6 m,
  tiang lampu ~6 m, pohon ~6 m, lantai gedung/rumah ~3 m. Sesuaikan semua
  terhadap karakter sebelum render.
- Kendaraan: tekstur ban karet beralur, body cat berkilau specular, kaca
  transparan reflektif, besi/logam velg-gril-trim-knalpot, lampu depan dan
  belakang menyala glow lembut, sudut membulat (rounded-box bevel) tidak
  lancip. Roda berputar sesuai kecepatan, arah kendaraan selaras lajur dan
  arah gerak (tidak berjalan mundur), stang belok saat berbelok.
- Kontak fungsional: naik motor benar-benar duduk di jok, tangan memegang
  stang, kaki di pijakan; naik mobil kepala tidak tembus atap, pengemudi
  terlihat lewat kaca dengan jok dan setir. Aset lain berfungsi saat
  digerakkan (pintu, timbangan, pisau, gerobak, lampu).
- Tempat ramai tidak pernah sepi: jalan/pasar penuh aktivitas alami,
  orang latar berwajah berekspresi bereaksi, tidak menutupi aksi/caption.
- VFX berlapis volumetrik-look (api/aura/cahaya/rune/portal/petir): shader
  noise + partikel deterministik + point light nyata, terbaca multi-sudut,
  anti-flicker (pulse sine/envelope, bukan random per frame), anti-silau.
  Bukan sprite datar tunggal; jangan klaim simulasi fluida fisik penuh.

## Kamera

- Kamera mengikuti suasana dan tidak lambat membosankan: previs shot list,
  push-in/pull-back, orbit, crane, tracking, whip-pan, dolly-zoom, POV,
  cut cepat termotivasi. Saat karakter marah berteriak kamera bergetar
  terkendali; saat karakter kaget kamera langsung menyorot reaksinya.
- Zona aman vertikal: mata y 0,30-0,45, caption y>=0,78, UI TikTok x>0,86.
  Aturan 180 derajat, eyeline, screen direction konsisten. QC kamera:
  framing, jerk, wajah tidak masuk zona caption/UI.

## Audio dan caption

- Backsound orisinal tidak monoton + SFX + ambience tempat (hutan, pasar,
  kota, sekolah, warung, hujan, pantai, sekolah sihir) + foley sinkron
  gerakan/partikel; total bed TEPAT 50% suara (gated RMS -6,02 dB), ducking
  saat dialog, loudness sekitar -14 LUFS, true peak aman (<= -0,9 dBTP).
- Caption lower-third 1-3 kata berlabel pembicara, putih outline hitam,
  sinkron per baris; visual sesuai SELURUH isi narasi, tidak ada yang
  terlewat (audit baris per baris).

## QC gerbang sebelum kirim (wajib bukti, bukan janji)

- ffprobe: durasi tepat, 1080x1920, 30 fps, jumlah frame tepat.
- Flicker 0 kandidat di semua frame; blackdetect/freezedetect bersih.
- Contact sheet + urutan gerak (jalan/lari/mantra/reaksi) + multi-sudut 360
  + crop wajah (mulut terbuka di bawah hidung, alis sedih/marah, pipi merah
  saat marah) + still prop dipegang + still skala kendaraan/kontak duduk.
- Audit narasi-visual semua baris; audio 50%/LUFS/peak terukur.
- Laporkan batas jujur: resolusi render sebenarnya, simplify NPC bila ada,
  shadow map/contact blob, TTS lokal vs ElevenLabs, bukan fotorealistik/
  path tracing/simulasi fluida penuh. Jangan hapus/menimpa file lama tanpa
  persetujuan Fahri; revisi selalu file baru.
