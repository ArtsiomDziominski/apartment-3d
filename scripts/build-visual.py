"""Build the visual album and its website gallery from captures of the actual model.

Dependencies: reportlab, Pillow; Poppler's pdftoppm for thumbnails.
Run after capture-visual.cjs. No source geometry is edited by either script.
"""
from pathlib import Path
from html import escape
import json
import os
import subprocess
from io import BytesIO
from PIL import Image, ImageOps
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'proekt' / 'visual'
PDF = ROOT / 'proekt' / 'visual-album.pdf'
SITE = 'https://artsiomdziominski.github.io/apartment-3d/'
W, H = landscape(A4)
INK, MUTED, ACCENT = '#252521', '#79776f', '#B5562F'
PAGES = [
    ('obzor', 'Общий вид', 'Кухня-гостиная, прихожая, спальня, ванная и балкон', 'Обзор'),
    ('obzor-okna', 'Общий вид со стороны окон', 'Взаимное расположение помещений и мебели', 'Обзор'),
    ('sverhu', 'Квартира сверху', 'Планировка и расстановка мебели в объёме', 'Обзор'),
    ('plan', 'План квартиры', 'Размеры и подписи из текущего проекта', 'Обзор'),
    ('vhod', 'Вид от входной двери', 'Прихожая, гостиная и кухня', 'Прихожая'),
    ('prihozhaya', 'Прихожая', 'Шкаф 186 × 60 см до тумбы у дивана. Четыре дверцы и открытая ниша шириной 70 см', 'Прихожая'),
    ('gostinaya', 'Гостиная', 'Графитовая стена за диваном. Вк2 на торце шкафа над тумбой, высота в модели 90 см', 'Кухня-гостиная'),
    ('kuhnya', 'Кухня', 'Фасады цвета тауп, светлые верхние шкафы и цельный фартук под камень', 'Кухня-гостиная'),
    ('kuhnya-sboku', 'Кухня. Боковой ракурс', 'Дубовый пол продолжается из гостиной до цоколя кухни без стыка с плиткой', 'Кухня-гостиная'),
    ('spalnya', 'Спальня', 'Кровать, прикроватная зона и реечная перегородка', 'Спальня'),
    ('stol', 'Рабочее место', 'Стол у окна, кресло, книжные полки и доска для заметок', 'Спальня'),
    ('shkaf', 'Шкаф в спальне', 'Встроенное хранение у окна', 'Спальня'),
    ('polki', 'Полки за дверью', 'Открытые полки со скошенным торцом', 'Спальня'),
    ('vannaya', 'Ванная', 'В2 на шкафу, 165 см. Гигиенический душ у умывальника. Смеситель и выход шланга в одном корпусе на 43 см, держатель на 76,5 см.', 'Ванная'),
    ('obzor-night', 'Вечерний общий вид', 'Освещение помещений в ночном режиме', 'Вечерний свет'),
    ('vhod-night', 'Вечер. Вид от входа', 'Тёплый свет в прихожей и кухне-гостиной', 'Вечерний свет'),
    ('podsvetka', 'Гостиная вечером', 'Подсветка штор и телевизора', 'Вечерний свет'),
    ('svet-gostinaya', 'Основной свет в гостиной', 'Л1 · квадрат 2200 × 2200 мм по осям. Четыре модуля по 600 мм. Управление от Вк2.', 'Основной свет'),
    ('svet-spalnya', 'Основной свет в спальне', 'Л2 · квадрат 1600 × 1600 мм по осям. Четыре модуля по 410 мм. Трек Т3 у окна включается отдельно.', 'Основной свет'),
]


def fonts():
    folder = Path(os.environ.get('ALBUM_FONT_DIR', 'C:/Windows/Fonts'))
    pdfmetrics.registerFont(TTFont('UI', str(folder / 'segoeui.ttf')))
    pdfmetrics.registerFont(TTFont('UI-Bold', str(folder / 'segoeuib.ttf')))


def text(c, x, y, value, size=12, bold=False, color=INK):
    c.setFillColor(HexColor(color))
    c.setFont('UI-Bold' if bold else 'UI', size)
    c.drawString(x, y, value)


def photo(c, name, x, y, w, h, crop=False):
    filename = OUT / (name + '.jpg')
    source = str(filename)
    if crop:
        im = Image.open(filename)
        im = ImageOps.fit(im, (round(w * 3), round(h * 3)), centering=(.5, .5))
        data = BytesIO()
        im.save(data, format='JPEG', quality=94)
        data.seek(0)
        source = ImageReader(data)
    c.drawImage(source, x, y, width=w, height=h,
                preserveAspectRatio=not crop, anchor='c', mask='auto')


def footer(c, title, subtitle, number):
    c.setStrokeColor(HexColor(ACCENT))
    c.setLineWidth(.9)
    c.line(28, 65, W - 28, 65)
    text(c, 28, 40, title, 16, True)
    text(c, 28, 22, subtitle, 9.5, color=MUTED)
    text(c, W - 69, 40, f'{number:02d}', 13, color=MUTED)
    c.linkURL(SITE + 'visual.html', (W - 95, 17, W - 28, 58), relative=0, thickness=0)


def build_pdf():
    fonts()
    c = canvas.Canvas(str(PDF), pagesize=(W, H), pageCompression=1)
    c.setTitle('Квартира 36,73 м². Визуальная часть проекта')
    c.setAuthor('apartment-3d')
    c.setSubject('Визуальный альбом текущей модели квартиры. 25.12.2026')
    c.setKeywords('квартира, визуальная часть, интерьер, apartment-3d')
    c.bookmarkPage('cover')
    c.addOutlineEntry('Обложка', 'cover')
    c.setFillColor(HexColor('#20211F'))
    c.rect(0, 0, W, H, fill=1, stroke=0)
    photo(c, 'obzor', 326, 0, W - 326, H, crop=True)
    text(c, 32, H - 47, 'ВИЗУАЛЬНАЯ ЧАСТЬ ПРОЕКТА', 10, color='#D4C1A1')
    c.setStrokeColor(HexColor('#D4C1A1'))
    c.line(32, H - 65, 292, H - 65)
    text(c, 32, 353, 'КВАРТИРА', 31, True, '#FFFFFF')
    text(c, 32, 300, '36,73 м²', 42, True, '#FFFFFF')
    for i, line in enumerate(['Кухня-гостиная · спальня', 'Прихожая · ванная · балкон']):
        text(c, 34, 242 - 21 * i, line, 12, color='#DEDCD4')
    text(c, 34, 72, 'Дуб, грейж и графит  /  3D-модель', 10, color='#DEDCD4')
    text(c, 34, 49, '25.12.2026', 10, color='#D4C1A1')
    c.showPage()
    c.bookmarkPage('contents')
    c.addOutlineEntry('Содержание', 'contents')
    text(c, 32, H - 55, 'Содержание', 28, True)
    text(c, 32, H - 82, 'Визуальный альбом квартиры', 12, color=MUTED)
    rows = [('Общие виды и план', '03–06', 3), ('Прихожая', '07–08', 7),
            ('Кухня-гостиная', '09–11', 9), ('Спальня и рабочее место', '12–15', 12),
            ('Ванная', '16', 16), ('Вечернее освещение', '17–19', 17), ('Основной свет', '20–21', 20)]
    for i, (title, nums, dest) in enumerate(rows):
        y = H - 125 - i * 39
        text(c, 34, y, title, 14)
        text(c, 365, y, nums, 12, color=ACCENT)
        c.setStrokeColor(HexColor('#E4E1DA'))
        c.line(34, y - 13, 420, y - 13)
        c.linkRect('', f'p{dest}', (30, y - 15, 425, y + 20), thickness=0)
    photo(c, 'sverhu', 452, 190, 350, 290)
    text(c, 34, 121, 'Планировка и мебель — по проекту квартиры и действующей 3D-модели.', 10, color=MUTED)
    text(c, 34, 103, 'Размеры шкафа и место Вк2 проверьте перед монтажом по листам 30 и 34.', 10, color=MUTED)
    footer(c, 'Квартира 36,73 м²', 'Визуальная часть проекта', 2)
    c.showPage()
    for number, (name, title, subtitle, group) in enumerate(PAGES, 3):
        c.bookmarkPage(f'p{number}')
        c.addOutlineEntry(title, f'p{number}')
        if name == 'vannaya':
            photo(c, name, 28, H/2+32, W/2-32, H/2-56, crop=True)
            tile=(W/2-48)/3
            for i,detail in enumerate(('v2','gig-dush','mixer-09')):
                photo(c, detail, 28+i*(tile+8), 80, tile, H/2-56, crop=True)
            photo(c, 'sanuzel', W/2+4, 80, W/2-32, H-104, crop=True)
        else:
            photo(c, name, 28, 80, W - 56, H - 104)
        footer(c, title, subtitle, number)
        c.showPage()
    c.save()


def build_site():
    subprocess.run(['pdftoppm', '-scale-to', '1100', '-jpeg', '-jpegopt', 'quality=88',
                    str(PDF), str(OUT / 'page')], check=True)
    css = (ROOT / 'proekt.html').read_text(encoding='utf-8').split('<style>')[1].split('</style>')[0]
    size = f'{PDF.stat().st_size / 1_000_000:.1f}'.replace('.', ',')
    page_data = [('Обложка', 'Общее'), ('Содержание', 'Общее')] + [(p[1], p[3]) for p in PAGES]
    groups = list(dict.fromkeys(g for _, g in page_data))
    sections = []
    for group in groups:
        cards = []
        for num, (title, g) in enumerate(page_data, 1):
            if g != group:
                continue
            cards.append(f'<li><a href="proekt/visual-album.pdf#page={num}" target="_blank" rel="noopener"><img src="proekt/visual/page-{num:02d}.jpg" width="1100" height="778" alt="{escape(title)}" loading="lazy" decoding="async"><span><b>{num}</b>{escape(title)}</span></a></li>')
        sections.append(f'<section><h2>{escape(group)}</h2><ul class="pages">{"".join(cards)}</ul></section>')
    (ROOT / 'visual.html').write_text(f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Визуальный альбом квартиры 36,73 м²: 21 страница с общими видами, интерьером по комнатам и вечерним освещением. Просмотр и скачивание PDF.">
<title>Визуальный альбом · квартира 36,73 м²</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Montserrat:wght@600;700&amp;display=swap">
<style>{css}</style></head><body><main>
<a class="back" href="./">Меню</a><h1>Визуальный альбом</h1>
<p><a class="btn alt" href="color-variants.html">Все варианты отделки: дуб и грейж, светлый и тёмный</a></p>
<p class="lead">На 21 странице собраны общие виды, планировка, прихожая, кухня-гостиная, спальня, рабочее место, ванная, вечерний свет и виды потолка. Чистые кадры текущей 3D-модели без интерфейса и логотипов.</p>
<div class="acts"><a class="btn main" href="proekt/visual-album.pdf" download="Квартира 36,73 м² - Визуальная часть.pdf">Скачать PDF · {size} МБ</a><a class="btn alt" href="proekt/visual-album.pdf" target="_blank" rel="noopener">Открыть PDF</a><a class="btn alt" href="proekt.html">Чертежи и технический альбом</a></div>
<p class="small">А4, альбомная ориентация · 25.12.2026. Нажмите на страницу, чтобы открыть её в PDF. Планировка и мебель по проекту квартиры; мебель показана условно.</p>
{''.join(sections)}
</main></body></html>''', encoding='utf-8')
    (OUT / 'pages.json').write_text(json.dumps([
        {'page':i, 'title':t, 'group':g} for i,(t,g) in enumerate(page_data,1)
    ],ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
    print(f'{PDF}: {len(page_data)} pages, {size} MB')


if __name__ == '__main__':
    build_pdf()
    build_site()
