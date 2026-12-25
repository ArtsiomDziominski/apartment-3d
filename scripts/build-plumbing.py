"""Build the coordinated sheets from a 36-page PDF before the plumbing revision."""
from io import BytesIO
from html import escape
import re
from pathlib import Path
import argparse
import json
import os
import subprocess

from PIL import Image
from pypdf import PdfReader, PdfWriter
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'proekt'
TMP = ROOT / 'tmp/pdfs'
DATA = json.loads((ROOT / 'plumbing-data.js').read_text('utf8').split(' = ', 1)[1].strip().rstrip(';'))
for name, file in [('UI','segoeui.ttf'), ('Bold','segoeuib.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(Path(os.getenv('ALBUM_FONT_DIR','C:/Windows/Fonts')) / file)))

INK, SUB, TEAL, LINE = '#193143', '#455c67', '#066c62', '#b6c6cb'
WHITE, PALE, WASH = '#ffffff', '#ebf5f2', '#f3f6f8'
COLORS = dict(Х='#1467ac', Г='#b43a2e', К='#554637', П='#845396')
W,H = 1191.12,841.92


def label(x,y,value,size=10,bold=False,color=INK,center=False):
    c.setFillColor(HexColor(color))
    c.setFont('Bold' if bold else 'UI',size)
    (c.drawCentredString if center else c.drawString)(x,H-y,value)


def rect(x,y,w,h,fill=WHITE,stroke=None,r=0):
    c.setFillColor(HexColor(fill))
    c.setStrokeColor(HexColor(stroke or fill))
    c.roundRect(x,H-y-h,w,h,r,stroke=int(bool(stroke)),fill=1)


def para(x,y,width,value,size=10,step=14,color=SUB):
    for line in simpleSplit(value,'UI',size,width):
        label(x,y,line,size,False,color)
        y+=step
    return y


def mark(x,y,k):
    c.setFillColor(HexColor(COLORS[k]))
    c.circle(x,H-y,7,fill=1,stroke=0)
    label(x,y+3,k,8,True,WHITE,True)


def badge(x,y,t):
    rect(x-14,y-9,28,18,TEAL,r=5)
    label(x,y+3,t,9,True,WHITE,True)


def plan():
    # Orthographic detail of the kitchen run and bathroom, dimensions in model metres.
    def x(a): return 100+(a-1.72)*155
    def y(a): return 104+(a-3.575)*155
    def block(a,b,d,e,fill=WHITE,r=0,stroke=LINE):
        rect(x(a),y(d),(b-a)*155,(e-d)*155,fill,stroke,r)
    def text(a,b,t,size=10,color=INK):
        label(x(a),y(b),t,size,True,color,True)
    rect(76,79,799,361,WASH,r=6)
    block(4.505,6.57,3.575,5.49,'#e4ebee')
    for a,b,d,e in [(1.62,1.72,4.425,5.49),(1.62,6.67,5.49,5.59),
                    (4.355,4.505,4.425,5.49),(4.355,6.67,3.475,3.575),(6.57,6.67,3.575,5.49)]:
        block(a,b,d,e,'#81959e')
    block(4.505,5.205,3.575,3.79,'#f9fafa')
    text(4.85,3.71,'Полки',9,SUB)
    block(5.25,5.85,3.58,4.025,r=5)
    text(5.52,3.85,'04',12)
    block(5.87,6.57,3.79,5.49,r=8)
    block(5.94,6.50,3.86,5.42,WASH,r=17)
    text(6.22,4.56,'07  Ванна',11)
    block(5.25,5.85,4.89,5.49,r=3)
    block(5.34,5.76,4.97,5.38,WASH,r=16)
    text(5.55,5.065,'06',11)
    block(4.505,5.25,5.24,5.49)
    block(4.68,5.06,4.70,5.24,r=23)
    text(4.87,5.005,'05',11)
    text(4.62,5.02,'09',10)
    text(4.62,5.17,'08')
    text(5.35,4.44,'ВАННАЯ',11,SUB)
    text(4.38,4.15,'Вход  →',9,SUB)
    text(2.98,4.71,'КУХНЯ',11,SUB)
    for a,b,t in [(1.72,2.32,'Холодильник'),(2.32,2.82,'Мойка'),(2.82,3.27,'ПММ'),
                  (3.27,3.755,'Ящики'),(3.755,4.355,'Индукция')]:
        block(a,b,4.89,5.49)
        text((a+b)/2,5.24 if t not in ['Мойка','ПММ'] else 4.98,t,9)
    text(2.57,5.14,'01 / 02')
    text(3.045,5.36,'03')
    label(x(2.865),y(5.35),'←',12,True,TEAL)
    # Spread coincident symbols for legibility. No dimension can be read from a symbol.
    for ident,*points in DATA['outlets']:
        for k,a,level,b in points:
            if ident in ('01–02','06') and k!='К': a+=-.045 if k=='Х' else .045
            if ident=='03':
                a=2.645 if k=='Х' else 2.755
                b=5.31
            if ident=='05': a+=-.065 if k=='Х' else .065
            if ident=='08': b=5.31 if level==1.55 else 5.43
            mark(x(a),y(b),k)
    for ident,_,a,level,b in (s for s in DATA['sensors'] if len(s)==5):
        badge(x(2.46 if ident=='Д1' else a),y(b)+(7 if ident=='Д2' else 0),ident)
    label(97,110,'Условные обозначения',13,True)
    for i,desc in enumerate(['Холодная вода','Горячая вода','Канализация','Полотенцесушитель']):
        px,py=108+154*(i%2),137+26*(i//2)
        mark(px,py,list(COLORS)[i])
        label(px+14,py+4,desc,10)
    badge(111,191,'Д')
    label(132,195,'Датчик протечки',10,True,TEAL)
    label(97,221,'01–03   Подключения в тумбе мойки',11,True)
    para(112,239,325,'Фильтр запитать от ХВС мойки. Для ПММ выделить свой ввод ХВС с краном и отдельный вывод канализации. Д1 контролирует тумбу, Д2 — пол под машиной.',10,14)
    label(112,299,'Вид сверху   /   окна выше по плану   /   значки смещены для читаемости',9,False,SUB)


def sheet18():
    rect(57,14,1119,813,WHITE,INK)
    rect(895,14,281,813,WHITE,INK)
    label(77,47,'План сантехнических выводов',21,True)
    label(77,65,'Фрагмент кухни и ванной  /  36,73 м²  /  координация до выбора оборудования',10,False,SUB)
    label(668,47,'18    /    САНТЕХНИКА',13,True,TEAL)
    plan()
    label(77,466,'Высоты от чистого пола до центра вывода, мм',14,True)
    label(657,465,'Ø — диаметр в мм   ·   высоты предварительные',9,False,SUB)
    rect(76,478,799,25,INK)
    cols=[85,115,237,373,510,560]
    for a,t in zip(cols,['№','Прибор','Вода','Слив','Зона','Что проверить перед монтажом']):
        label(a,495,t,10,True,WHITE)
    for i,row in enumerate(DATA['fixtures']):
        y=503+i*29
        rect(76,y,799,29,WASH if i%2 else WHITE)
        for j,(a,t) in enumerate(zip(cols,[f'{i+1:02}',*row[:-1]])):
            assert pdfmetrics.stringWidth(t,'Bold' if j in [0,1,4] else 'UI',9.6)<cols[j+1]-a-2, t
            label(a,y+18,t,9.6,j in [0,1,4],TEAL if j==4 else INK)
        lines=simpleSplit(row[-1],'UI',9.4,308)
        assert len(lines)<=2
        for n,t in enumerate(lines):
            label(560,y+(11 if len(lines)>1 else 18)+12*n,t,9.4,False,SUB)
    para(77,777,790,'При взгляде на смеситель горячая вода слева, холодная справа. Оси сверить по приборам и чистовым стенам. На кухне до штробления утвердить мебель. В 3D труба сифона условно на 680 мм, проектный вывод в стене на 450 мм. Уточнить переход по сифону.',10,14)
    label(77,813,'Сверить трассы с электрикой. Предусмотреть звукоизоляцию канализации и теплоизоляцию ГВС. Привязки по месту и паспортам.',9.5)
    label(910,48,'Нептун',20,True,TEAL)
    label(910,68,'Предварительная схема защиты',11,True)
    y=98
    for ident,desc,*rest in DATA['sensors']:
        badge(924,y-3,ident)
        y=para(945,y,211,desc,10.4,14,INK)+9
    y=max(366,y+4)
    rect(907,y-15,256,107,PALE,r=5)
    label(918,y+3,'При одной паре вводов',11,True,TEAL)
    para(918,y+22,232,'Один модуль и два электрокрана на ХВС и ГВС до ответвлений. При сигнале от любого датчика закрыть оба крана. Сохранить ручное перекрытие и доступ к узлу.',10.4,14,INK)
    y+=119
    label(910,y,'Границы защиты',12,True)
    y=para(910,y+19,247,'* Д4 сработает, только если вода достигнет датчика. Для отдельного контура полотенцесушителя отключение не подтверждено. Проверить необходимость отдельного датчика.',10.2,14)+9
    y=para(910,y,247,'Краны не останавливают течь до них или подпор канализации. Датчики ставить на пути воды с доступом для проверки, вне обычных брызг.',10.2,14)+10
    y=para(910,y,247,'Стояки, счётчики, число вводов, положение ручных кранов и ревизий уточнить по обмеру. Электрика и проверка системы на листе 26.',10.2,14)
    assert y<729, y
    rect(895,730,281,97,WHITE,INK)
    label(907,751,'Дизайн-проект квартиры 36,73 м²',11,True)
    label(907,771,'План сантехнических выводов',10,True)
    label(907,793,'ДП     /     без масштаба     /     12.2026',10)
    label(907,813,'По листам 15, 18, 32, 33 и модели',9,False,SUB)
    label(1101,813,'18  /  36',12,True,TEAL)


def shower_symbol():
    # Symbol on elevation 12. No mounting heights assigned.
    c.saveState()
    c.setStrokeColor(HexColor(TEAL))
    c.setLineWidth(1.1)
    c.setLineCap(1)
    c.circle(575,H-639,3.8,stroke=1)
    c.line(575,H-639,578,H-636)
    c.bezier(575,H-643,575,H-682,588,H-682,588,H-638)
    c.setLineWidth(2.3)
    c.line(588,H-638,588,H-630)
    c.line(588,H-630,584,H-628)
    c.line(584,H-628,583,H-630)
    label(578,621,'09',9,True,TEAL)
    c.restoreState()


def controls():
    c.translate(0,-110)
    rect(70,486,800,210,WASH,r=6)
    label(85,511,'Нептун   /   резерв питания и управления',15,True)
    label(626,511,'Эскиз   ·   места и трассы по обмеру',10,True,TEAL)
    for x,title,small in [(86,'Щит Щ','Вне Вк5 и пускателя КМ'),(357,'Модуль «Нептун»','Доступная сухая зона'),(626,'Краны ХВС и ГВС','Для одной пары вводов')]:
        rect(x,533,226,53,WHITE,LINE,4)
        label(x+113,554,title,12,True,TEAL,True)
        label(x+113,572,small,10,False,SUB,True)
    for x in [334,604]:
        label(x,566,'→',19,True,TEAL,True)
    label(470,606,'↑   Д1–Д8   /   места контроля на листе 18',11,True,TEAL,True)
    para(86,628,359,'Н1 — точка питания модуля. Форму подключения, питание, защиту, сечения и местоположение определит электрик по паспорту комплекта. В линии 1–11 и метраж листа 23 резерв не включён.',10,14)
    para(473,628,375,'Предусмотреть трассы к двум приводам и восьми датчикам для проводного варианта. Проверить совместимость, число каналов и резерв питания. Протестировать каждый датчик, сигнал тревоги и закрытие обоих кранов при выключенном Вк5.',10,14)
    label(86,686,'Принцип работы по инструкции Neptun Smart / Smart+, стр. 3–4, 8. Комплект не выбран.',9,False,SUB)
    c.linkURL('https://master-water.ru/files/pdf/neptun_smart_-_instrukciya_po_ekspluatacii.pdf',(86,H-690,460,H-674),relative=1)


kitchen = 'В тумбе мойки 01 с фильтром 02 предусмотреть отдельный ввод ХВС с краном и собственный вывод канализации для ПММ 03. Проверить смену колб, доступ к кранам и проход шлангов. Д1 в тумбе, Д2 под ПММ. См. лист 18.'
bath = 'Стиральная машина 04, унитаз на инсталляции 05, раковина 06, ванна с душем и изливом 07. Оставить ревизии. Уточнить контур полотенцесушителя 08. Гигиенический душ 09 со скрытым смесителем у унитаза показан на листе 18.'
notes = {
    2: (190,'Сантехника и защита от протечек','Лист 18 — выводы и датчики «Нептун». Листы 22–26 — резерв электрики. Листы 31–33 — доступ к узлам и привязки к мебели.'),
    7: (268,'Сантехника кухни',kitchen),
    10: (268,'Сантехника ванной',bath),
    22: (160,'Нептун   /   резерв трасс','От Щ к модулю Н1 предусмотреть постоянное питание. От модуля к датчикам и приводам предусмотреть трассы по выбранной системе. Координаты по обмеру. См. листы 18 и 26.'),
    23: (230,'Нептун   /   дополнение к журналу','Щ → Н1, Н1 → приводы ХВС и ГВС. Для проводных датчиков Д1–Д8 предусмотреть линии к модулю. Длины и тип кабелей уточнить по месту и паспорту. В итоги не включены.'),
    24: (458,'Нептун   /   резерв Н1','Способ подключения и место модуля уточнить. Питание независимо от Вк5. Н1 учитывается отдельно от розеток и выводов на плане. См. лист 26.'),
    25: (424,'Нептун   /   резерв Н1','Постоянное питание модуля вне Вк5 и КМ. Резерв не входит в количество розеток и выводов. См. листы 18 и 26.'),
    31: (344,'Стена 7   /   кухня',kitchen),
    32: (514,'Стены 10–12   /   ванная',bath),
    33: (688,'','ПММ — свой ввод ХВС и слив в тумбе мойки. См. лист 18.')
}


def web_tables():
    path=ROOT/'razmery.html'
    page=path.read_text('utf8')
    rows=[]
    for i,row in enumerate(DATA['fixtures'],1):
        title,water,drain,sensor,note=map(escape,row)
        if drain.startswith('Ø'):
            drain='Слив — '+drain
        rows.append(f'<tr><td><b>{i:02} · {title}</b></td><td>{water}</td><td>{drain}</td><td class="n"><b>{sensor}</b> · {note}</td></tr>')
    sensors=[f'<li><b>{ident}</b> · {escape(desc)}</li>' for ident,desc,*pos in DATA['sensors']]
    for tag,key,values in [('tbody','waterRows',rows),('ul','waterSensors',sensors)]:
        start,end=f'<{tag} id="{key}">',f'</{tag}>'
        assert page.count(start)==1
        page=re.sub(start+'.*?'+end,lambda _: '\n'.join([start,*values,end]),page,flags=re.S)
    path.write_text(page,'utf8',newline='\n')


def build(source):
    global c
    TMP.mkdir(exist_ok=True,parents=True)
    doc=PdfWriter(clone_from=str(source))
    if len(doc.pages)!=36 or 'Нептун' in doc.pages[17].extract_text():
        raise ValueError('Use the 36-sheet source before this revision')
    changed=sorted([18,26,*notes])
    for number in changed:
        buf=BytesIO()
        c=Canvas(buf,pagesize=(W,H))
        c.setLineWidth(.7)
        if number==18:
            sheet18()
        elif number==26:
            controls()
        else:
            y,title,value=notes[number]
            x=732 if number in (7,10) else 909
            if number in (22,25): x,y=86,85
            if title: label(x,y,title,11,True,TEAL)
            end=para(x,y+18,210 if number in (22,25) else 1159-x,value,9 if number==33 else 10,14)
            assert end<726,(number,end)
            if number==32:
                assert end<626
                shower_symbol()
                rect(905,625,260,91,PALE,r=4)
                label(915,642,'09   /   Гигиенический душ',11,True,TEAL)
                mark(922,659,'Х')
                mark(940,659,'Г')
                label(951,662,'→  скрытый смеситель  →  шланг и лейка',9.5,True)
                para(915,679,240,'Стена 12, слева от сидящего, между дверью и коробом. Высота условна. Проверить глубину, ход шланга и проводку Вк3 и Вк6 со стороны кухни.',9.5,13)
        c.save()
        layer=PdfReader(buf).pages[0]
        if number==18:
            doc.remove_page(17)
            doc.insert_page(layer,17)
        else:
            doc.pages[number-1].merge_page(layer)
    target=OUT/'dizain-proekt.pdf'
    doc.add_metadata({'/Subject':'36 листов. Сантехнические выводы и предварительная схема «Нептун» на листах 18 и 26.'})
    doc.write(target)
    subprocess.run(['pdftoppm','-scale-to','728','-png',str(target),str(TMP/'sheet')],check=True)
    for i in changed:
        Image.open(TMP/f'sheet-{i:02}.png').save(OUT/f'pages/{i:02}.jpg',quality=92)
    for i in [18,26]:
        subprocess.run(['pdftoppm','-f',str(i),'-l',str(i),'-scale-to','2382','-png',str(target),str(TMP/'full')],check=True)
    im=Image.open(TMP/'full-18.png')
    im.crop((152,158,1750,880)).save(OUT/'water.png')

    im=Image.open(TMP/'full-26.png')
    im.crop((140,1192,1740,1612)).save(ROOT/'electric/neptun.png')
    web_tables()
    print(target.stat().st_size,changed)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path,required=True)
    build(parser.parse_args().source)
