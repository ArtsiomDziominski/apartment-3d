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
        im = ImageOps.fit(Image.open(filename), (round(w * 3), round(h * 3)), centering=(.5, 0))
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


LIGHTS = [
    ('svet-gostinaya', 'Основной свет в гостиной', 'Л1 · 2200 × 2200 мм по осям. По центру каждой стороны модуль 600 мм. Выключатель Вк2.'),
    ('svet-spalnya', 'Основной свет в спальне', 'Л2 · 1600 × 1600 мм по осям. Четыре модуля по 410 мм. Вк4 управляет Л2 и Т3 раздельно.'),
]


def lighting_pages(c):
    for num, (key, title, note) in enumerate(LIGHTS, 16):
        c.bookmarkPage(key)
        c.addOutlineEntry(title, key)
        image(c, ROOT / 'proekt/visual' / (key+'.jpg'), 28, 83, W-56, H-108)
        footer(c, title, note, num, concept=False)
        text(c, W-220, 24, '3D-модель · базовая отделка', 9, color=MUTED)
        c.showPage()


def build_pdf():
    pdfmetrics.registerFont(TTFont('Album', 'C:/Windows/Fonts/segoeui.ttf'))
    pdfmetrics.registerFont(TTFont('Album-Bold', 'C:/Windows/Fonts/segoeuib.ttf'))
    c = canvas.Canvas(str(PDF), pagesize=(W, H), pageCompression=1)
    c.setTitle('Квартира 36,73 м². Фотореалистичные визуализации')
    c.setAuthor('apartment-3d')
    c.setSubject('Дуб, грейж и графит. ИИ-визуализации. 25.12.2026')
    c.bookmarkPage('cover')
    c.addOutlineEntry('Обложка', 'cover')
    image(c, ASSETS / 'renders/living-entry.jpg', 0, 120, W, H - 120, crop=True)
    c.setFillColor(HexColor('#252622'))
    c.rect(0, 0, W, 120, fill=1, stroke=0)
    text(c, 30, 94, 'ФОТОРЕАЛИСТИЧНЫЕ ВИЗУАЛИЗАЦИИ', 10, color='#D5C4AB')
    text(c, 30, 55, 'Квартира 36,73 м²', 28, True, '#FFFFFF')
    text(c, 30, 26, 'Дуб, грейж и графит', 12, color='#D9D5CC')
    text(c, W - 190, 26, '11 ракурсов · 25.12.2026', 10, color='#D5C4AB')
    c.showPage()
    c.bookmarkPage('contents')
    c.addOutlineEntry('Содержание', 'contents')
    text(c, 32, H - 55, 'Содержание', 28, True)
    rows = [('Цвета и материалы', '03', 'palette'), ('Планировка', '04', 'plan'),
            ('Гостиная', '05-06', 'living-entry'), ('Кухня', '07-08', 'kitchen-front'),
            ('Прихожая', '09', 'hall'), ('Спальня и рабочее место', '10-12', 'bedroom-window'),
            ('Ванная', '13-14', 'bath-main'), ('Вечерний свет', '15', 'living-evening'),
            ('Основной свет в 3D', '16–17', 'svet-gostinaya')]
    for i, (title, nums, dest) in enumerate(rows):
        y = H - 105 - 34 * i
        text(c, 32, y, title, 13)
        text(c, 370, y, nums, 11, color=ACCENT)
        c.setStrokeColor(HexColor('#E5E1DA'))
        c.line(32, y - 11, 421, y - 11)
        c.linkRect('', dest, (30, y - 12, 424, y + 18), thickness=0)
    image(c, ASSETS / 'renders/bedroom-window.jpg', 453, 239, 352, 240)
    text(c, 32, 113, 'Основа изображений - скриншоты собственной 3D-модели квартиры.', 10, color=MUTED)
    text(c, 32, 95, 'Шкаф продлён до тумбы. На кухне и в гостиной один пол без плитки.', 10, color=MUTED)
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
    footer(c, 'Планировка квартиры', 'Шкаф 186 × 60 см до тумбы у дивана. В кухне и гостиной единый пол. На плане показана базовая палитра.', 4, concept=False)
    c.showPage()
    for num, view in enumerate(VIEWS, 5):
        c.bookmarkPage(view['key'])
        c.addOutlineEntry(view['title'], view['key'])
        image(c, ASSETS / view['image'], 28, 83, W - 56, H - 108)
        footer(c, view['title'], view['note'] + ' · вариант отделки', num)
        c.showPage()
    lighting_pages(c)
    c.save()


def build_site():
    subprocess.run(['pdftoppm', '-scale-to', '1100', '-jpeg', '-jpegopt', 'quality=88',
                    str(PDF), str(ASSETS / 'page')], check=True)
    import importlib.util
    spec = importlib.util.spec_from_file_location('color_variants', ROOT / 'scripts/build-color-variants.py')
    variants = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(variants)
    variants.build_site()
    size = f'{PDF.stat().st_size / 1e6:.1f}'.replace('.', ',')
    (ASSETS / 'pages.json').write_text(json.dumps([
        {'page':i,'title':t} for i,t in enumerate(['Обложка','Содержание','Цвета и материалы','Планировка квартиры']+[v['title'] for v in VIEWS]+[v[1] for v in LIGHTS],1)
    ],ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
    print(f'{PDF}: 17 pages, {size} MB, {len(VIEWS)} generated views')


if __name__ == '__main__':
    # Published JPEG files are authoritative after the kitchen revision.
    build_pdf()
    build_site()
