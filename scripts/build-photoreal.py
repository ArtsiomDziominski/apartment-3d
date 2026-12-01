"""Package selected image_gen results into a PDF and the existing GitHub Pages site.

Run after capture-realistic.cjs and generation. Raw PNG files are kept locally in
output/imagegen/palette-v2; the published JPEG copies retain the full resolution.
Dependencies: Pillow, ReportLab, Poppler.
"""
from pathlib import Path
from io import BytesIO
from html import escape
import json
import subprocess
from PIL import Image, ImageOps
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'proekt/realistic'
PDF = ROOT / 'proekt/photoreal-album.pdf'
DATA = json.loads((ASSETS / 'generation.json').read_text(encoding='utf-8'))
VIEWS = DATA['views']
W, H = landscape(A4)
INK, MUTED, ACCENT = '#292A26', '#78766F', '#A48B67'
SWATCHES = [('Дуб', '#AF9677', 'Пол, мебель и рейки'),
            ('Грейж', '#C3BBAE', 'Спокойная основа стен'),
            ('Тауп', '#8A8073', 'Фасады и текстиль'),
            ('Светлая ткань', '#DDD7CC', 'Диван и постельное бельё'),
            ('Графит', '#454540', 'Акценты и металл'),
            ('Камень', '#60706D', 'Сине-зелёные акценты ванной')]


def text(c, x, y, value, size=12, bold=False, color=INK):
    c.setFillColor(HexColor(color))
    c.setFont('Album-Bold' if bold else 'Album', size)
    c.drawString(x, y, value)


def image(c, filename, x, y, w, h, crop=False):
    source = str(filename)
    if crop:
        im = ImageOps.fit(Image.open(filename), (round(w * 3), round(h * 3)))
        data = BytesIO()
        im.save(data, format='JPEG', quality=94)
        data.seek(0)
        source = ImageReader(data)
    c.drawImage(source, x, y, width=w, height=h, preserveAspectRatio=not crop, anchor='c')


def footer(c, title, note, number, concept=True):
    c.setStrokeColor(HexColor(ACCENT))
    c.setLineWidth(.8)
    c.line(28, 67, W - 28, 67)
    text(c, 28, 42, title, 16, True)
    text(c, 28, 24, note, 9.5, color=MUTED)
    text(c, W - 220, 42, 'ИИ-визуализация' if concept else 'Основа проекта', 9, color=MUTED)
    text(c, W - 54, 24, f'{number:02d}', 11, color=MUTED)


def prepare_images():
    for view in VIEWS:
        raw = ROOT / 'output/imagegen/palette-v2' / (view['key'] + '.png')
        im = Image.open(raw).convert('RGB')
        assert im.width >= 1200 and im.height >= 700, raw
        im.save(ASSETS / view['image'], quality=95, subsampling=0)


def build_pdf():
    pdfmetrics.registerFont(TTFont('Album', 'C:/Windows/Fonts/segoeui.ttf'))
    pdfmetrics.registerFont(TTFont('Album-Bold', 'C:/Windows/Fonts/segoeuib.ttf'))
    c = canvas.Canvas(str(PDF), pagesize=(W, H), pageCompression=1)
    c.setTitle('Квартира 36,73 м². Фотореалистичные визуализации')
    c.setAuthor('apartment-3d')
    c.setSubject('Вариант отделки в палитре визуального примера. ИИ-визуализации. 01.12.2026')
    c.bookmarkPage('cover')
    c.addOutlineEntry('Обложка', 'cover')
    image(c, ASSETS / 'renders/living-entry.jpg', 0, 120, W, H - 120, crop=True)
    c.setFillColor(HexColor('#252622'))
    c.rect(0, 0, W, 120, fill=1, stroke=0)
    text(c, 30, 94, 'ФОТОРЕАЛИСТИЧНЫЕ ВИЗУАЛИЗАЦИИ', 10, color='#D5C4AB')
    text(c, 30, 55, 'Квартира 36,73 м²', 28, True, '#FFFFFF')
    text(c, 30, 26, 'Вариант отделки в палитре визуального примера', 12, color='#D9D5CC')
    text(c, W - 190, 26, '11 ракурсов · 01.12.2026', 10, color='#D5C4AB')
    c.showPage()
    c.bookmarkPage('contents')
    c.addOutlineEntry('Содержание', 'contents')
    text(c, 32, H - 55, 'Содержание', 28, True)
    rows = [('Цвета и материалы', '03', 'palette'), ('Планировка', '04', 'plan'),
            ('Гостиная', '05-06', 'living-entry'), ('Кухня', '07-08', 'kitchen-front'),
            ('Прихожая', '09', 'hall'), ('Спальня и рабочее место', '10-12', 'bedroom-window'),
            ('Ванная', '13-14', 'bath-main'), ('Вечерний свет', '15', 'living-evening')]
    for i, (title, nums, dest) in enumerate(rows):
        y = H - 105 - 39 * i
        text(c, 32, y, title, 13)
        text(c, 370, y, nums, 11, color=ACCENT)
        c.setStrokeColor(HexColor('#E5E1DA'))
        c.line(32, y - 11, 421, y - 11)
        c.linkRect('', dest, (30, y - 12, 424, y + 18), thickness=0)
    image(c, ASSETS / 'renders/bedroom-window.jpg', 453, 239, 352, 240)
    text(c, 32, 113, 'Основа изображений - скриншоты собственной 3D-модели квартиры.', 10, color=MUTED)
    text(c, 32, 95, 'Цвета и материалы - интерпретация палитры PDF-примера, без чужих логотипов.', 10, color=MUTED)
    footer(c, 'О варианте', 'ИИ может интерпретировать мелкие детали. Изображения не заменяют чертежи и обмеры.', 2)
    c.showPage()
    c.bookmarkPage('palette')
    c.addOutlineEntry('Цвета и материалы', 'palette')
    text(c, 32, H - 52, 'Цвета и материалы', 27, True)
    text(c, 32, H - 78, 'Тёплый дуб, нейтральные ткани, серо-бежевые поверхности и тёмные акценты', 12, color=MUTED)
    for i, (name, color, use) in enumerate(SWATCHES):
        col, row = i % 3, i // 3
        x, y = 32 + col * 265, 325 - row * 180
        c.setFillColor(HexColor(color))
        c.rect(x, y, 246, 115, fill=1, stroke=0)
        text(c, x, y - 24, name, 15, True)
        text(c, x, y - 43, use, 10, color=MUTED)
    footer(c, 'Единая палитра квартиры', 'Оттенки ориентировочные: точные коды краски и артикулы материалов не назначены.', 3)
    c.showPage()
    c.bookmarkPage('plan')
    c.addOutlineEntry('Планировка квартиры', 'plan')
    image(c, ROOT / 'proekt/visual/plan.jpg', 28, 84, W - 56, H - 111)
    footer(c, 'Планировка квартиры', 'План из собственного проекта. Здесь показана исходная отделка модели.', 4, concept=False)
    c.showPage()
    for num, view in enumerate(VIEWS, 5):
        c.bookmarkPage(view['key'])
        c.addOutlineEntry(view['title'], view['key'])
        image(c, ASSETS / view['image'], 28, 83, W - 56, H - 108)
        footer(c, view['title'], view['note'] + ' · вариант отделки', num)
        c.showPage()
    c.save()


def build_site():
    subprocess.run(['pdftoppm', '-scale-to', '1100', '-jpeg', '-jpegopt', 'quality=88',
                    str(PDF), str(ASSETS / 'page')], check=True)
    css = (ROOT / 'proekt.html').read_text(encoding='utf-8').split('<style>')[1].split('</style>')[0]
    css += '''
.hero{display:block;width:100%;height:auto;max-height:620px;object-fit:cover;border-radius:12px;margin:24px 0}
.swatches{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:24px 0}
.swatches i{display:block;height:56px;border-radius:6px;border:1px solid var(--line)}
.swatches span{display:block;font-size:14px;margin-top:6px}
.gallery{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.view-card{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.view-card>a img,.view-card details img{display:block;width:100%;height:auto}
.view-card h3{margin:12px 16px 4px;font-size:18px}.view-card p{margin:0 16px 12px;color:var(--muted);font-size:14px}
.view-card details{border-top:1px solid var(--line)}.view-card summary{padding:12px 16px;cursor:pointer;font-size:14px}
.lead{font-size:16px}.small{max-width:90ch}
@media(max-width:600px){.gallery{grid-template-columns:1fr}.swatches{grid-template-columns:repeat(3,1fr)}}
'''
    size = f'{PDF.stat().st_size / 1e6:.1f}'.replace('.', ',')
    sections = []
    for group in dict.fromkeys(v['group'] for v in VIEWS):
        cards = []
        for num, view in enumerate(VIEWS, 5):
            if view['group'] != group:
                continue
            cards.append(f'''<article class="view-card"><a href="proekt/photoreal-album.pdf#page={num}" target="_blank" rel="noopener"><img src="proekt/realistic/{view['image']}" width="1586" height="992" alt="{escape(view['title'])}: вариант отделки" loading="lazy" decoding="async"></a><h3>{escape(view['title'])}</h3><p>{escape(view['note'])}</p><details><summary>Сравнить с исходной моделью</summary><img src="proekt/realistic/{view['geometryImage']}" width="2560" height="1600" alt="Исходный скриншот: {escape(view['title'])}" loading="lazy" decoding="async"></details></article>''')
        sections.append(f'<section><h2>{group}</h2><div class="gallery">{"".join(cards)}</div></section>')
    swatches = ''.join(f'<div><i style="background:{color}"></i><span>{name}</span></div>' for name,color,_ in SWATCHES)
    (ROOT / 'realistic.html').write_text(f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Фотореалистичные визуализации · квартира 36,73 м²</title>
<meta name="description" content="11 фотореалистичных видов квартиры в палитре тёплого дуба, грейжа и графита. Альбом PDF на 15 страниц и сравнение с исходной 3D-моделью.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Montserrat:wght@600;700&amp;display=swap"><style>{css}</style></head>
<body><main><a class="back" href="./">Меню</a><h1>Фотореалистичные визуализации</h1>
<p class="lead">Ваша квартира в новой палитре: тёплый дуб, грейж, тауп, светлые ткани и графит. 11 видов с разных ракурсов: гостиная, кухня, прихожая, спальня, рабочее место, ванная и вечерний свет.</p>
<div class="acts"><a class="btn main" href="proekt/photoreal-album.pdf" download="Квартира 36,73 м² - Фотореалистичные визуализации.pdf">Скачать PDF · {size} МБ</a><a class="btn alt" href="proekt/photoreal-album.pdf" target="_blank" rel="noopener">Открыть PDF · 15 страниц</a><a class="btn alt" href="color-variants.html">Светлый и тёмный варианты</a><a class="btn alt" href="visual.html">Альбом исходной модели</a></div>
<p class="small">Вариант отделки · ИИ-визуализации по скриншотам вашей модели, в палитре визуального примера. Мелкие детали могут отличаться; размеры и устройство квартиры смотрите в <a href="proekt.html">собственном техническом проекте</a>.</p>
<img class="hero" src="proekt/realistic/renders/living-entry.jpg" width="1586" height="992" alt="Гостиная в палитре дуба, грейжа и графита">
<div class="swatches" aria-label="Палитра варианта">{swatches}</div>
{''.join(sections)}
<section><h2>Палитра и планировка в альбоме</h2><ul class="pages"><li><a href="proekt/photoreal-album.pdf#page=3" target="_blank" rel="noopener"><img src="proekt/realistic/page-03.jpg" width="1100" height="778" alt="Палитра цветов и материалов" loading="lazy"><span>Цвета и материалы</span></a></li><li><a href="proekt/photoreal-album.pdf#page=4" target="_blank" rel="noopener"><img src="proekt/realistic/page-04.jpg" width="1100" height="778" alt="План квартиры из собственного проекта" loading="lazy"><span>Планировка квартиры</span></a></li></ul></section>
</main></body></html>''', encoding='utf-8')
    (ASSETS / 'pages.json').write_text(json.dumps([
        {'page':i,'title':t} for i,t in enumerate(['Обложка','Содержание','Цвета и материалы','Планировка квартиры']+[v['title'] for v in VIEWS],1)
    ],ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
    print(f'{PDF}: 15 pages, {size} MB, {len(VIEWS)} generated views')


if __name__ == '__main__':
    prepare_images()
    build_pdf()
    build_site()
