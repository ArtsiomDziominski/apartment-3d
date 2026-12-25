"""Build two finish PDFs and the comparison page from published JPEGs and manifests."""
from pathlib import Path
from html import escape
import importlib.util
import json
import subprocess
import sys
from hashlib import sha256
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('album_helpers', ROOT / 'scripts/build-photoreal.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
W, H = base.W, base.H
CONFIG = {name: json.loads((ROOT / f'proekt/variants/{name}/generation.json').read_text(encoding='utf-8'))
          for name in ['light', 'dark']}


def build_pdf(name, data):
    assets = ROOT / f'proekt/variants/{name}'
    pdf = ROOT / f'proekt/photoreal-{name}.pdf'
    c = canvas.Canvas(str(pdf), pagesize=(W, H), pageCompression=1)
    c.setTitle(f"Квартира 36,73 м². {data['title']}")
    c.setAuthor('apartment-3d')
    c.setSubject(f"{data['title']}. ИИ-визуализации варианта отделки. 25.12.2026")
    c.bookmarkPage('cover'); c.addOutlineEntry('Обложка', 'cover')
    base.image(c, assets / 'renders/living-entry.jpg', 0, 120, W, H - 120, crop=True)
    c.setFillColor(HexColor('#252622')); c.rect(0, 0, W, 120, fill=1, stroke=0)
    base.text(c, 30, 94, data['title'].upper() + ' · ИИ-ВИЗУАЛИЗАЦИИ', 12, True, '#D5C4AB')
    base.text(c, 30, 55, 'Квартира 36,73 м²', 28, True, '#FFFFFF')
    base.text(c, 30, 26, data['summary'], 11, color='#D9D5CC')
    base.text(c, W - 190, 94, '11 ракурсов · 25.12.2026', 10, color='#D5C4AB')
    c.showPage()
    c.bookmarkPage('contents'); c.addOutlineEntry('Содержание', 'contents')
    base.text(c, 32, H - 55, 'Содержание', 28, True)
    rows = [('Цвета и материалы', '03', 'palette'), ('Планировка', '04', 'plan'),
            ('Гостиная', '05-06', 'living-entry'), ('Кухня', '07-08', 'kitchen-front'),
            ('Прихожая', '09', 'hall'), ('Спальня и рабочее место', '10-12', 'bedroom-window'),
            ('Ванная', '13-14', 'bath-main'), ('Вечерний свет', '15', 'living-evening'),
            ('Основной свет в 3D', '16–17', 'svet-gostinaya')]
    for i, (title, nums, dest) in enumerate(rows):
        y = H - 105 - 34 * i
        base.text(c, 32, y, title, 13); base.text(c, 370, y, nums, 11, color=base.ACCENT)
        c.setStrokeColor(HexColor('#E5E1DA')); c.line(32, y - 11, 421, y - 11)
        c.linkRect('', dest, (30, y - 12, 424, y + 18), thickness=0)
    base.image(c, assets / 'renders/bedroom-window.jpg', 453, 239, 352, 240)
    base.text(c, 32, 113, base.LAYOUT, 10, color=base.MUTED)
    base.text(c, 32, 95, 'В спальне поворотные рейки отделяют рабочий стол у окна от кровати.', 10, color=base.MUTED)
    base.footer(c, data['title'], 'ИИ может интерпретировать мелкие детали. Изображения не заменяют чертежи и обмеры.', 2)
    c.showPage()
    c.bookmarkPage('palette'); c.addOutlineEntry('Цвета и материалы', 'palette')
    base.text(c, 32, H - 52, 'Цвета и материалы', 27, True)
    base.text(c, 32, H - 78, data['summary'], 12, color=base.MUTED)
    for i, (title, color, use) in enumerate(data['palette']['swatches']):
        x, y = 32 + (i % 3) * 265, 325 - (i // 3) * 180
        c.setFillColor(HexColor(color)); c.rect(x, y, 246, 115, fill=1, stroke=0)
        base.text(c, x, y - 24, title, 15, True); base.text(c, x, y - 43, use, 10, color=base.MUTED)
    base.footer(c, data['title'], 'Оттенки ориентировочные: точные коды краски и артикулы материалов не назначены.', 3)
    c.showPage()
    c.bookmarkPage('plan'); c.addOutlineEntry('Планировка квартиры', 'plan')
    base.image(c, ROOT / 'proekt/visual/plan.jpg', 28, 84, W - 56, H - 111)
    base.footer(c, 'Планировка квартиры', 'Шкаф 186 × 60 см до тумбы у дивана. В кухне и гостиной единый пол. На плане показана базовая палитра.', 4, concept=False)
    c.showPage()
    for num, view in enumerate(data['views'], 5):
        c.bookmarkPage(view['key']); c.addOutlineEntry(view['title'], view['key'])
        base.image(c, assets / view['image'], 28, 83, W - 56, H - 108)
        base.footer(c, view['title'], view['note'] + ' · ' + data['title'].lower(), num)
        c.showPage()
    base.lighting_pages(c)
    c.save()
    subprocess.run(['pdftoppm', '-scale-to', '1100', '-jpeg', '-jpegopt', 'quality=88',
                    str(pdf), str(assets / 'page')], check=True)
    pages = ['Обложка', 'Содержание', 'Цвета и материалы', 'Планировка квартиры'] + [v['title'] for v in data['views']] + [v[1] for v in base.LIGHTS]
    (assets / 'pages.json').write_text(json.dumps([
        {'page':i, 'title':t} for i,t in enumerate(pages,1)
    ],ensure_ascii=False,indent=2)+'\n', encoding='utf-8')
    print(f'{pdf.name}: {len(pages)} pages, {pdf.stat().st_size/1e6:.1f} MB')


def versioned(path):
    return f"{path}?v={sha256((ROOT / path).read_bytes()).hexdigest()[:10]}"


def image_attrs(path):
    with Image.open(ROOT / path) as im:
        return f'src="{versioned(path)}" width="{im.width}" height="{im.height}"'


def build_site():
    variants = {
        'original': {
            'title': 'Дуб, грейж и графит',
            'summary': 'Тёплый дуб, грейж, тауп, светлые ткани и камень',
            'palette': {'swatches': base.SWATCHES},
            'pdf': 'proekt/photoreal-album.pdf', 'assets': 'proekt/realistic',
            'views': base.VIEWS,
        },
        **{name: {**data, 'pdf': f'proekt/photoreal-{name}.pdf',
                  'assets': f'proekt/variants/{name}'} for name, data in CONFIG.items()},
    }
    css = (ROOT / 'proekt.html').read_text(encoding='utf-8').split('<style>')[1].split('</style>')[0]
    css += '''
.variants,.pair{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.variant,.comparison{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
.variant>img{display:block;width:100%;height:auto}.variant .body{padding:18px}
.variant h2{margin:0 0 6px;font-size:22px}.variant p{margin:0 0 14px;color:var(--muted);font-size:16px}
.pair figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.pair figure img{display:block;width:100%;height:auto}.pair figcaption{padding:10px 14px;font-weight:600;font-size:16px}
.pair figure a:focus-visible{outline-offset:-3px}.lead{font-size:16px}
.jump{display:flex;flex-wrap:wrap;gap:8px;margin:24px 0}.jump a{padding:8px 12px;border:1px solid var(--line);border-radius:999px;color:var(--fg);text-decoration:none;font-size:14px}
.swatches{display:flex;gap:6px;margin:14px 0}.swatches i{width:100%;height:26px;border-radius:4px;border:1px solid var(--line)}
section{scroll-margin-top:20px}section>h2{font-size:22px;margin-bottom:12px}
@media(max-width:800px){.variants,.pair{grid-template-columns:1fr}}
'''
    cards = []
    for name,data in variants.items():
        size = f"{(ROOT/data['pdf']).stat().st_size/1e6:.1f}".replace('.', ',')
        data['pdf'] = versioned(data['pdf'])
        swatches = ''.join(f'<i style="background:{color}" title="{title}"></i>' for title,color,_ in data['palette']['swatches'])
        walk = '<a class="btn alt" href="3d.html?finish=oak#interior">Посмотреть в 3D</a>' if name == 'original' else ''
        cover = image_attrs(f"{data['assets']}/renders/living-entry.jpg")
        cards.append(f'''<article class="variant"><img {cover} alt="Гостиная: {data['title'].lower()}"><div class="body"><h2>{data['title']}</h2><p>{data['summary']}</p><div class="swatches" aria-label="Палитра">{swatches}</div><div class="acts"><a class="btn main" href="{data['pdf']}" download="Квартира 36,73 м² - {data['title']}.pdf">Скачать PDF · {size} МБ</a><a class="btn alt" href="{data['pdf']}" target="_blank" rel="noopener">Открыть</a>{walk}</div></div></article>''')
    sections = []
    for num, view in enumerate(CONFIG['light']['views'],5):
        figures = []
        for name,data in variants.items():
            photo = image_attrs(f"{data['assets']}/renders/{view['key']}.jpg")
            figures.append(f'''<figure><a href="{data['pdf']}#page={num}" target="_blank" rel="noopener"><img {photo} alt="{escape(view['title'])}: {data['title'].lower()}" loading="lazy" decoding="async"></a><figcaption>{data['title']}</figcaption></figure>''')
        source = image_attrs('proekt/realistic/' + base.VIEWS[num - 5]['geometryImage'])
        sections.append(f'<section id="{view["key"]}"><h2>{view["title"]}</h2><div class="pair">{"".join(figures)}</div><details><summary>Сравнить с 3D-моделью</summary><img {source} alt="Исходный скриншот: {escape(view["title"])}" loading="lazy" style="display:block;width:100%;height:auto;margin-top:12px"></details></section>')
    jumps = ''.join(f'<a href="#{v["key"]}">{v["title"]}</a>' for v in CONFIG['light']['views'])
    (ROOT / 'color-variants.html').write_text(f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Все варианты отделки · квартира 36,73 м²</title>
<meta name="description" content="Три отдельных PDF квартиры: дуб и грейж, светлая и тёмная отделка. По 11 фотореалистичных видов и 17 страниц в каждом. Сравнение одинаковых ракурсов.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&amp;family=Montserrat:wght@600;700&amp;display=swap"><style>{css}</style></head>
<body><main><a class="back" href="./">Меню</a><h1>Все варианты отделки</h1>
<p class="lead">Сравните три варианта отделки с одних и тех же ракурсов. В каждом PDF 17 страниц А4 с палитрой, планом, 11 ИИ-визуализациями и двумя видами потолка из 3D-модели.</p>
<div class="variants">{''.join(cards)}</div>
<p class="small" style="margin-top:20px">Обновлено 25.12.2026. {base.LAYOUT} В спальне рабочее место отделено от кровати поворотными рейками. Под каждым ракурсом можно раскрыть снимок 3D-модели. Детали ИИ-визуализаций могут отличаться от модели. Размеры и расположение оборудования смотрите в <a href="proekt.html">техническом проекте</a>. Во всех вариантах — выбранные компактные бра с поворотной нижней частью. <a href="3d.html#bra">Проверить бра в 3D</a>. <a href="visual.html">Альбом обновлённой 3D-модели</a>.</p>
<p class="small">На тёмной стене спальни — антрацитовые розетки Schneider Electric Sedna Design: SDD114021 и рамка SDD314801. <a href="https://www.elektrika.lv/en/installation/switches-and-sockets/sockets/sedna-design?tabular=t" target="_blank" rel="noopener">Посмотреть серию в магазине</a>. Внешний вид в ИИ-визуализации приблизительный.</p>
<nav class="jump" aria-label="Перейти к ракурсу">{jumps}</nav>
{''.join(sections)}
</main></body></html>''',encoding='utf-8')


if __name__ == '__main__':
    pdfmetrics.registerFont(TTFont('Album', 'C:/Windows/Fonts/segoeui.ttf'))
    pdfmetrics.registerFont(TTFont('Album-Bold', 'C:/Windows/Fonts/segoeuib.ttf'))
    if '--site-only' not in sys.argv:
        for name,data in CONFIG.items():
            build_pdf(name,data)
    build_site()
