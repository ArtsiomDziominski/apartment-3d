"""Сверка сцен, подписей и опорных значений проекта. Запуск с установленным pypdf."""
import ast
import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return (ROOT / name).read_text(encoding='utf8')


def model(source, end):
    body = source.split('// ---------- textures', 1)[1].split('// ---------- '+end, 1)[0]
    # Имена объектов для ракурса вентиляции и подсказка на плане отличаются.
    body = body.replace(".name='stretchPanel'", '').replace('const fridgeFiller=', '')
    body = body.replace(';const ventFiller=', ';\nconst ventFiller=')
    return [s for s in body.splitlines() if s and not s.startswith(('// short message', 'let flashT=', 'createFinishes('))]


def array(source, name):
    body = source.split('const '+name+'=', 1)[1].split('];', 1)[0]+']'
    if name == 'FURN':
        body = body.replace('hallStart', re.search(r'const hallStart=([0-9.]+);', source)[1])
    return ast.literal_eval(body)


scene = read('3d.html')
plan = read('plan.html')
table = read('razmery.html')
assert model(scene, 'views') == model(plan, 'plan look'), 'Разошлись 3D и план'
pdf = PdfReader(ROOT/'proekt/dizain-proekt.pdf')
assert len(pdf.pages) == 36
sheets = {i: page.extract_text() for i, page in enumerate(pdf.pages, 1)}
assert '1300×550' in sheets[15]
assert '320 / 600' in sheets[33]
assert '54,19' in sheets[36]
assert len(pdf.pages[1]['/Annots']) == 36
assert 'const hallStart=2.94;' in scene and "makeSwitch('Вк2',0.46,hallStart" in scene
assert '1860×600×2650' in sheets[34] and '1800 мм' in sheets[34]
assert 'единый пол с гостиной' in sheets[27] and '2,89' not in sheets[27]
assert 'Дуб, грейж и графит' in sheets[35]
for n in (12,13,14):
    assert all(v in sheets[n] for v in ('2940', '1860')) and '1230' not in sheets[n]
rows = [re.sub('<[^>]*>', ' ', row) for row in re.findall('<tr>(.*?)</tr>', table, re.S)]
for name, value in [('Рабочий стол', '130 × 55'), ('Шкаф над холодильником', '60 × 60'),
                    ('Полки у двери', '70 × 21,5'), ('Унитаз подвесной', '36 × 54'),
                    ('Штукатурка', '54,19'), ('Штукатурка', '56,6')]:
    assert any(name in row and value in row for row in rows), (name, value)

passages = [int(mm)//10 for mm in re.findall(r' (\d+)$', sheets[16].split('Проходы\n')[1].split('Примечания')[0], re.M)]
assert len(passages) == 11
assert [int(item[0]) for item in array(plan, 'PASS')] == passages, 'Проходы, лист 16'
assert [int(v) for v in re.findall(r'class="v">(\d+)</td>', table.split('id="prohody"')[1].split('</section>')[0])] == passages
furniture = [(name, size) for name, size, *_ in array(plan, 'FURN')]
assert ('стол', '130×55') in furniture and ('унитаз', '36×54') in furniture
assert ('шкаф', '186×60') in furniture
assert '6.03,6.58' in scene and '4.355,0.91,0.95,4.87,5.49' in scene

points = array(scene, 'SOCK')
assert sum(p[6] for p in points) == 26
assert len([p for p in points if not p[6]]) == 9
assert len(set(p[0] for p in points)) == len(points)
assert set(ast.literal_eval(scene.split('const MAINS=new Set(',1)[1].split(');',1)[0])) == {
    'living','kitchen','worktop','hall','bed','bedtrack','bath','fan','plinth','tvled','ambient','balcony'
}
assert "lampMat('worktop',mat.led)" in scene and "['worktop',2.95" in scene
assert "box(0.018,0.13,1.5,1.9,4.065,4.365" in scene and 'низ 1500, верх 1900' in sheets[26]
assert 'block(4.69,5.05,4.7,Z1)' in scene and 'cyl(4.87,0.415,4.93,0.18,0.03,' in scene
assert 'cyl(2.575,0.45,5.445,0.025,0.09,' in scene and 'в стене на 450' in sheets[18]
for key, _, _, _, _, h, count, *_ in points:
    line = re.search(re.escape(key)+r' (?:×\d+|вывод).*?h \d+', sheets[24])[0]
    assert ('×'+str(count) if count else 'вывод') in line and f'h {round(h*1000)}' in line, line
assert len(re.findall(r"makeSwitch\('Вк\d'", scene)) == 7
assert 'Л10 от Вк1' in sheets[30]
assert 'сенсор на профиле' in sheets[21] and 'датчик движения' not in sheets[30]
assert 'лампы у кровати' not in sheets[11]
data = json.loads(read('plumbing-data.js').split(' = ', 1)[1].strip().rstrip(';'))
assert len(data['fixtures']) == 9 and len(data['sensors']) == 8
assert len(data['sensors'][6]) == 2, 'Д7 ожидает обмера'
for n in (10, 18, 32):
    assert '430' in sheets[n] and '765' in sheets[n], n
assert '1650' in sheets[26] and '1650' in sheets[32]
for name, side, module in [('living',2200,600), ('bed',1600,410)]:
    assert re.search(rf"squareTrack\('{name}',[\d.]+,[\d.]+,{side/1000},{module}\)",scene)
    assert all(f'{side} × {side}' in sheets[n] for n in (19,20))
assert '21,25 м' in sheets[20] and '21,25 м' in table
assert 'буквой П' not in ''.join(sheets.values())
for name in ('visual-album','photoreal-album','photoreal-light','photoreal-dark'):
    album = PdfReader(ROOT/f'proekt/{name}.pdf')
    visual = name=='visual-album'
    assert len(album.pages) == (21 if visual else 18)
    assert len(album.pages[1]['/Annots']) == (8 if visual else 10)
    if not visual:
        assert 'Из гостиной к кухне' in album.pages[6].extract_text()
        assert album.get_page_number(album.pages[1]['/Annots'][3].get_object()['/Dest'][0].get_object()) == 6
    for page, side in [(-2,2200),(-1,1600)]:
        assert f'{side} × {side}' in album.pages[page].extract_text()
print('Проверены общая часть сцен, 11 проходов, контрольные размеры, ведомость электрики и листы санузла.')
