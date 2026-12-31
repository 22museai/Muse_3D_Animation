"""Komposit contact sheet kartu gelap + label seperti referensi Fahri."""
import os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.expanduser('~/workspace/projects/tiktok-otomatis/karakter-3d-chibi-skill-dewa')
R = os.path.join(BASE, 'renders')
OUT = os.path.expanduser('~/workspace/your_files')
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def sheet(items, cols, card_w, card_h, path, label_h=64):
    rows = (len(items) + cols - 1) // cols
    pad = 18
    W = cols * card_w + (cols + 1) * pad
    H = rows * (card_h + label_h) + (rows + 1) * pad
    img = Image.new('RGB', (W, H), (23, 21, 18))
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(FONT, 34)
    for i, (file, label) in enumerate(items):
        cx = pad + (i % cols) * (card_w + pad)
        cy = pad + (i // cols) * (card_h + label_h + pad)
        d.rounded_rectangle([cx, cy, cx + card_w, cy + card_h + label_h], 36, fill=(53, 48, 42))
        char = Image.open(os.path.join(R, file)).convert('RGBA')
        bbox = char.split()[3].getbbox()
        if bbox: char = char.crop(bbox)
        char.thumbnail((card_w - 36, card_h - 24), Image.LANCZOS)
        img.paste(char, (cx + (card_w - char.width) // 2, cy + card_h - char.height - 4), char)
        tw = d.textlength(label, font=font)
        d.text((cx + (card_w - tw) / 2, cy + card_h + 10), label, font=font, fill=(245, 242, 238))
    img.save(path)
    print(path, img.size)

sheet([('tukang_bakso.png', 'Tukang bakso'), ('bu_guru.png', 'Bu guru'),
       ('kakek_petani.png', 'Kakek petani'), ('anak_sd.png', 'Anak SD'),
       ('hijab_pink.png', 'Hijab pink'), ('pria_peci.png', 'Pria peci'),
       ('perempuan_apron.png', 'Perempuan apron'), ('ojol.png', 'Ojol')],
      4, 460, 560, os.path.join(OUT, 'contact-sheet-karakter-3d-chibi-skill-dewa.png'))

sheet([('aksa.png', 'Aksa'), ('liora.png', 'Liora'), ('darian.png', 'Darian'),
       ('sinta.png', 'Sinta'), ('guru_mahesa.png', 'Guru Mahesa')],
      5, 380, 500, os.path.join(OUT, 'cast-anti-sihir-aksa-chibi-3d.png'))

sheet([('aksa_sudut_depan.png', 'Depan'), ('aksa_sudut_tiga_perempat.png', '3/4'),
       ('aksa_sudut_samping.png', 'Samping'), ('aksa_sudut_belakang.png', 'Belakang')],
      4, 460, 560, os.path.join(OUT, 'multi-sudut-aksa-chibi-3d.png'))

sheet([('expr_senyum.png', 'Senyum'), ('expr_bicara.png', 'Bicara'),
       ('expr_kaget.png', 'Kaget'), ('expr_tertawa.png', 'Tertawa'),
       ('expr_sedih.png', 'Sedih'), ('expr_marah.png', 'Marah')],
      3, 460, 460, os.path.join(OUT, 'ekspresi-aksa-chibi-3d.png'))
