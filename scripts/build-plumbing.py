"""Build the coordinated sheets from a 36-page PDF before the plumbing revision."""
from io import BytesIO
from html import escape
import re
from pathlib import Path
import argparse
import json
import os
import subprocess

from PIL import Image, ImageOps
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NumberObject
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader, simpleSplit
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
    text(5.15,5.08,'09',10)
    block(4.55,4.60,4.58,5.07,'#c5b3d5')
    text(4.62,4.49,'08')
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
            if ident=='08': b+=-.06 if level==1.55 else .06
            if ident=='09': a=5.095 if k=='Х' else 5.21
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
    para(77,777,790,'При взгляде на смеситель горячая вода слева, холодная справа. Оси сверить по приборам и чистовым стенам. На кухне до штробления утвердить мебель. У мойки выпуск в стене на 450 мм. Переход в 3D условный, уточнить по выбранному сифону.',10,14)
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


def bathroom_elevations():
    # 10: the service box faces the viewer. +X is to the viewer's left.
    rect(668,110,51,85,'#f7f3ec')
    label(480,51,'В2 на боковине шкафа у умывальника. Душ 09 у тумбы, зеркало В4. Вид от двери.',6.8,False,SUB)
    # Model sketch, based on a 2700 mm elevation. The removable strip at right covers the fan.
    rect(652.5,76.5,70.4,4.72,'#d4cab9',INK)
    rect(652.5,81.22,70.4,104,'#f0ebde',INK)
    rect(680.35,81.22,.5,104,INK)
    rect(708.7,81.22,14.2,104,'#e0d9cb',INK)
    for i in range(8):
        rect(710.4,85+i*2.1,10.8,.85,SUB)
    label(715.8,112,'В3',6.5,True,TEAL,True)
    label(666,134,'шкаф',7,False,INK,True)
    label(693,134,'л. 34',7,False,INK,True)
    rect(650,173.2,5,5,WHITE,TEAL)
    rect(656.5,168,42,15,TEAL,r=3)
    label(677.5,178,'В2   1650',7.8,True,WHITE,True)
    label(685,206,'ниша 350',7,True,TEAL,True)
    # Shared heights on the wall and the enlarged detail, in mm above finished floor.
    heights=DATA['showerHeightMM']
    def shower_view(x,floor,scale,detail=False):
        def level(mm):
            return floor-scale*mm
        mix,hook=[level(heights[key]) for key in ('mixer','holder')]
        wand=x-79*scale
        c.saveState()
        c.setLineCap(1)
        for dx,kind in [(-32,'Г'),(32,'Х')]:
            px=x+scale*dx
            c.setStrokeColor(HexColor(COLORS[kind]))
            c.setLineWidth(max(.65,scale*7))
            c.setDash(2,2)
            c.line(px,H-floor,px,H-mix-6*scale)
            c.setDash()
        c.setStrokeColor(HexColor(TEAL))
        c.setFillColor(HexColor(WHITE))
        c.setLineWidth(max(.8,scale*6))
        c.circle(x,H-mix,scale*43,stroke=1,fill=1)
        c.circle(x,H-mix,scale*24,stroke=1,fill=1)
        c.line(x,H-mix+scale*18,x,H-mix+scale*88)
        c.setLineWidth(max(1.4,scale*21))
        c.line(x,H-mix-scale*27,x,H-mix-scale*82)
        c.setLineWidth(max(.8,scale*6))
        c.circle(wand,H-hook,scale*24,stroke=1,fill=1)
        c.setLineWidth(max(1.4,scale*17))
        c.line(wand,H-level(705),wand,H-level(899))
        c.line(wand,H-level(899),wand+scale*15,H-level(914))
        c.setLineWidth(max(.85,scale*10))
        c.line(x,H-mix-scale*82,x,H-level(120))
        c.bezier(x,H-level(120),x,H-level(59),wand,H-level(59),wand,H-level(120))
        c.line(wand,H-level(120),wand,H-level(705))
        if detail:
            c.setLineWidth(.55)
            c.setStrokeColor(HexColor(SUB))
            c.line(754,H-floor,876,H-floor)
            label(755,floor+13,'0    Чистый пол',8,False,SUB)
            for key,title,py in [('holder','Держатель',hook),('mixer','Смеситель',mix)]:
                c.line((wand if key=='holder' else x)+11,H-py,800,H-py)
                label(806,py-2,str(heights[key]),10,True,TEAL)
                label(806,py+9,title,8.5,False,SUB)
            label(806,mix+20,'на уровне сиденья',7.7,False,SUB)
            label(806,mix+39,'Одно отверстие',8.3,True,TEAL)
            label(806,mix+50,'Шланг снизу',8.3,False,SUB)
            label(806,mix+61,'на смесителе',8.3,False,SUB)
        c.restoreState()
    shower_view(665.4,331.7,.0945)
    label(668,249,'09',8,True,TEAL)
    rect(743,76,143,280,WASH,LINE,4)
    label(754,94,'09   /   Гигиенический душ',9.5,True,TEAL)
    label(754,109,'Центры от чистого пола, мм',8.5,False,SUB)
    shower_view(784,331.7,.217,True)
    # 12: rail on the kitchen partition, shifted 350 mm toward the door with its outlets.
    label(480,437,'08 ближе к двери на 350 мм по модели. В3 за съёмной панелью шкафа. Вид из ванной.',6.8,False,SUB)
    c.saveState()
    # Side of the new cabinet replaces the former rail and its corner connections.
    rect(528.6,494,17,87,'#f7f3ec')
    rect(528.6,460.5,22.9,4.7,'#d4cab9',INK)
    rect(528.6,465.2,22.9,104,'#f0ebde',INK)
    c.setDash(1,1)
    c.setStrokeColor(HexColor(TEAL))
    c.rect(534,H-486,14,15,stroke=1,fill=0)
    c.setDash()
    rect(538,477,6,6,TEAL,WHITE)
    c.setStrokeColor(HexColor('#7a8990'))
    c.setLineWidth(1.4)
    for x in (569,613):
        c.line(x,H-501,x,H-577)
    for i in range(9):
        c.line(569,H-507-8*i,613,H-507-8*i)
    for y in (505,572):
        c.line(562,H-y,569,H-y)
    c.restoreState()
    label(557,545,'08',8,True,TEAL)


# Original text positions in bcb6098, then baseline positions in PDF points from top left.
# Remove the old text from the stream so search and copy agree with the visible revision.
CAPTIONS = {
    11: [
        (975.109,11336,731.33,79.5,9,'Вк5 на высоте 1100 мм гасит верхний свет, вытяжку ванной, все ленты и свет балкона.'),
        (975.109,11354,731.33,93,9,'Бра и зеркало включаются отдельно. Торшер и настольная лампа подключены к розеткам.')],
    26: [
        (123.781,28521,92.84,334.5,7.6,'входа, низ 1500, верх 1900'),
        (123.781,28675,92.84,450,7.6,'отключает линии 7–11 через КМ')],
    30: [(162.75,355.156,633,707.37,8.5,'Л10 от Вк1')],
}
for sheet, start, top, note, y0 in [(21,22659,149.25,22943,362.25),(25,27579,470.25,27803,638.25)]:
    CAPTIONS[sheet] = [
        (1240.594,start,930.45,top,7.1,'Мастер отключает линии 7–11, включая вытяжку В3,'),
        (1240.594,start+(11 if sheet==21 else 12),930.45,top+(8.25 if sheet==21 else 9),7.1,'все ленты и свет балкона. Бра и зеркало независимы.'),
    ] + [(1222.516,note+13*i,916.89,y0+9.75*i,7.39,line) for i,line in enumerate([
        'Вк5 у входа через пускатель КМ отключает линии 7–11. Это',
        'потолочный свет, вытяжка В3, балкон и ленты над шторами, за ТВ,',
        'под шкафами кухни и прихожей. Зеркало В4 остаётся на линии 4,',
        'бра С7 и С8 — на линии 6. См. ведомость на листе 26.'])]


def update_bathroom(doc):
    for number in sorted({10,24,25,26,32,*CAPTIONS}):
        page=doc.pages[number-1]
        stream=page.get_contents()
        skip=False
        retained=[]
        ops=stream.operations
        if number==32:
            # Four complete graphics groups: the old В2 marker, badge, dimension and value.
            assert ops[3315][1]==b'q' and ops[3497][1]==b'Q'
            assert ops[3435][0][4:6]==[222.70313,210.45313] and ops[3475][0][4]==-12.0625
            del ops[3315:3498]
        for args,op in ops:
            if op==b'Tm':
                x,y=args[4:6]
                if number==32 and x==74.15625 and y==130.96875:
                    args[4]=NumberObject(139)
                    args[5]=NumberObject(75)
                skip=(any(abs(x-px)<.001 and abs(y-py)<.001 for px,py,*_ in CAPTIONS.get(number,())) or
                      number==10 and x>970 and 10210<y<10303 or
                      number==10 and x>995 and y==10363 or
                      number in (24,25) and 480<x<481 and y==593.375 or
                      number==26 and 490<x<491 and y in (28560,28573,28585) or
                      number==26 and y==28528 and (490<x<491 or 742<x<743) or
                      number==32 and x>630 and y in (34880,35395))
            if op==b'ET': skip=False
            if not (skip and op in [b'Tj',b'TJ']):
                retained.append((args,op))
        stream.operations=retained
        page.replace_contents(stream)
    # The cover shares images with sheets 4 and 10. Replace each resource once.
    for page,views in [(4,{'X9.jpg':'obzor','X23.jpg':'obzor-okna'}),
                       (10,{'X13.jpg':'vannaya','X43.jpg':'sanuzel'}),
                       (11,{'X46.jpg':'obzor-night'})]:
        for picture in doc.pages[page-1].images:
            if picture.name not in views:
                continue
            with Image.open(OUT/'visual'/(views[picture.name]+'.jpg')) as image:
                picture.replace(ImageOps.fit(image,picture.image.size),quality=94,subsampling=0)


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
bath = 'Над коробом инсталляции высотой 1200 мм оставить нишу 350 мм. Выше — шкаф с двумя дверцами и планкой 50 мм под натяжной потолок. Размеры по модели, уточнить на месте. См. листы 18, 19 и 34.'
notes = {
    2: (190,'Сантехника и защита от протечек','Лист 18 — выводы и датчики «Нептун». Листы 22–26 — резерв электрики. Листы 31–33 — доступ к узлам и привязки к мебели.'),
    7: (268,'Сантехника кухни',kitchen),
    10: (268,'Сантехника ванной',bath),
    19: (727,'Ванная   /   шкаф над инсталляцией','Профиль потолка примыкает к неподвижной планке над дверцами. Верх шкафа 2650 мм, планка 50 мм до полотна. Сверить по обмеру. См. лист 34.'),
    34: (298,'Ванная   /   над инсталляцией','Эскиз по 3D-модели, мм. Шкаф до перегородки с кухней. На две дверцы отведено 595 мм. У стены съёмная панель 150 мм с решёткой вверху и отдельным каналом к В3. За дверцами две полки.'),
    22: (160,'Нептун   /   резерв трасс','От Щ к модулю Н1 предусмотреть постоянное питание. От модуля к датчикам и приводам предусмотреть трассы по выбранной системе. Координаты по обмеру. См. листы 18 и 26.'),
    23: (230,'Нептун   /   дополнение к журналу','Щ → Н1, Н1 → приводы ХВС и ГВС. Для проводных датчиков Д1–Д8 предусмотреть линии к модулю. Длины и тип кабелей уточнить по месту и паспорту. В итоги не включены.'),
    24: (458,'Нептун   /   резерв Н1','Способ подключения и место модуля уточнить. Питание независимо от Вк5. Н1 учитывается отдельно от розеток и выводов на плане. См. лист 26.'),
    25: (424,'Нептун   /   резерв Н1','Постоянное питание модуля вне Вк5 и КМ. Резерв не входит в количество розеток и выводов. См. листы 18 и 26.'),
    31: (344,'Стена 7   /   кухня',kitchen),
    32: (514,'Стены 10–12   /   ванная',bath),
    33: (688,'','ПММ — свой ввод ХВС и слив в тумбе мойки. См. лист 18.')
}


def drawing(target, page, scale, crop):
    # Use the actual PDF geometry in both web viewers. Crop coordinates are in output pixels.
    x,y,w,h=crop
    png=TMP/f'drawing-{page}'
    subprocess.run(['pdftoppm','-f',str(page),'-l',str(page),'-singlefile','-scale-to',str(scale),
                    '-x',str(x),'-y',str(y),'-W',str(w),'-H',str(h),'-png',str(target),str(png)],check=True)
    return Image.open(png.with_suffix('.png'))


def outlet_board(target):
    # Sheet 24 uses mm. The existing schedule below it uses cm.
    board=ROOT/'electric/rozetki.png'
    with Image.open(board) as image:
        if image.size!=(2160,5800):
            raise ValueError('Check electrical board layout')
        pdf=TMP/'socket-labels.pdf'
        draw=Canvas(str(pdf),pagesize=(2160,5800))
        def block(x,y,w,h,lines):
            draw.setFillColor(HexColor('#f3f0e8'))
            draw.rect(x,5800-y-h,w,h,fill=1,stroke=0)
            draw.setFillColor(HexColor(INK))
            for dx,dy,font,size,text in lines:
                assert pdfmetrics.stringWidth(text,font,size)<=w-dx, text
                draw.setFont(font,size)
                draw.drawString(x+dx,5800-y-dy,text)

        block(0,0,2160,2390,[
            (125,82,'Bold',48,'Электрика   /   розетки и выключатели'),
            (125,138,'UI',29,'Лист 24. На плане высоты в мм от чистого пола до центра, в таблице ниже — в см.'),
            (125,189,'UI',28,'26 розеток, 9 выводов, 7 выключателей. Резерв Н1 для «Нептуна» учитывается отдельно.')])
        with drawing(target,24,4120,(789,452,1820,2105)) as diagram:
            draw.drawImage(ImageReader(diagram),170,5800-245-2105,1820,2105)
        block(1200,3380,763,73,[
            (0,27,'UI',24,'На боковине шкафа у умывальника'),
            (0,58,'UI',24,'фен, бритва, щётка'),
            (697,44,'Bold',24,'165')])
        block(1200,3467,660,99,[
            (0,23,'UI',24,'Вентилятор за съёмной панелью шкафа.'),
            (0,53,'UI',24,'Вывод за вентилятором. Управление'),
            (0,83,'UI',24,'правой клавишей Вк3')])
        block(1265,5226,759,72,[
            (4,28,'UI',24,'Мастер отключает линии 7–11 через КМ.'),
            (4,58,'UI',24,'Бра и зеркало работают независимо.')])
        block(1100,5460,980,36,[(24,27,'Bold',24,'Г3 С3'),
                                 (169,27,'UI',24,'Торшер и лампа на столе подключены к розеткам')])
        block(196,3107,690,73,[(0,27,'UI',24,'На торце шкафа над тумбой у дивана.'),
                               (0,58,'UI',24,'Место установки уточнить до монтажа')])
        block(196,3788,695,76,[
            (8,28,'UI',24,'Вк5 над Вк1 у выхода. Отключает линии 7–11,'),
            (8,60,'UI',24,'включая вытяжку В3, все ленты и свет балкона')])
        block(0,5497,2160,303,[
            (127,45,'Bold',27,'Привязки и управление   /   листы 21–26 и 30–32'),
            (127,91,'UI',25,'В2 на боковине шкафа над инсталляцией, центр на 165 см. Длину трассы от РК8 до шкафа уточнить по месту.'),
            (127,132,'UI',25,'Вк5 управляет линиями 7–11. Бра С7 и С8 остаются на линии 6, зеркало В4 — на линии 4. Питание Н1 независимо от Вк5.'),
            (127,173,'UI',25,'Подсветку столешницы включает сенсор на профиле, трек Т1 — клавиша Вк6. Полотенцесушитель водяной.'),
            (127,214,'UI',25,'До монтажа сверить мебель, положение приборов и кабельные трассы. Подбор оборудования и защиты — по проекту электроснабжения.')])
        draw.save()
        subprocess.run(['pdftoppm','-singlefile','-r','72','-png',str(pdf),str(TMP/'text')],check=True)
        with Image.open(TMP/'text.png') as labels:
            for area in [(0,0,2160,2390),(196,3107,886,3180),(196,3788,891,3864),(0,5497,2160,5800),
                         (1200,3380,1963,3453),(1200,3467,1860,3566),
                         (1265,5226,2024,5298),(1100,5460,2080,5496)]:
                image.paste(labels.crop(area),area[:2])
        image.save(TMP/'outlets.png')
    board.write_bytes((TMP/'outlets.png').read_bytes())


def wall_view(target):
    board=ROOT/'electric/steny.png'
    with Image.open(board) as image:
        if image.size!=(2160,6048):
            raise ValueError('Check wall board layout')
        # Reuse the original title. Elevations 1–12 come from sheets 30–32.
        image.paste('#f3f0e8',(0,300,2160,6048))
        footer=TMP/'legend.pdf'
        doc=Canvas(str(footer),pagesize=(2160,480))
        doc.setFillColor(HexColor('#f3f0e8'))
        doc.rect(0,0,2160,480,fill=1,stroke=0)
        doc.setFillColor(HexColor(INK))
        doc.setFont('Bold',36)
        doc.drawString(147,420,'Как читать развёртки   /   листы 30–32')
        doc.setFont('UI',28)
        for i,line in enumerate([
            'Высота дана от чистого пола до центра, привязки внизу идут от левого угла. Все размеры в мм.',
            'Малые квадраты показывают розетки в блоке. Отдельный заполненный квадрат обозначает вывод кабеля.',
            'Синим показаны розетки комнат, оранжевым — кухня, красным — линии техники, бирюзовым — ванная.',
            'Фиолетовым отмечены выключатели. Щ — щиток в шкафу прихожей. Номера точек см. на листе 24.',
            'В2 находится на боковине шкафа. У В3 высота вывода 2500, центр вентилятора в модели 2520.',
            'Положение мебели условное. Перед монтажом сверить привязки с обмером и чертежами мебели.'
        ]):
            doc.drawString(147,357-i*49,line)
        doc.save()
        subprocess.run(['pdftoppm','-singlefile','-r','72','-png',str(footer),str(TMP/'legend')],check=True)
        with Image.open(TMP/'legend.png') as legend:
            image.paste(legend,(0,5568))
        for i in range(3):
            with drawing(target,30+i,2700,(147,56,1866,1718)) as walls:
                image.paste(walls,(147,323+1730*i))
        image.save(TMP/'board.png')
    board.write_bytes((TMP/'board.png').read_bytes())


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
    update_bathroom(doc)
    changed=sorted({18,*CAPTIONS,*notes})
    for number in changed:
        buf=BytesIO()
        c=Canvas(buf,pagesize=(W,H))
        c.setLineWidth(.7)
        for _,_,cx,cy,font,text in CAPTIONS.get(number,()):
            label(cx,cy,text,font)
        if number in (24,25):
            label(615.5,703.73,'В2 ×1 IP44 h 1650',4.65,True,'#088b8d')
        if number==18:
            sheet18()
        elif number==26:
            label(367.79,339.75,'На боковине шкафа у умывальника',7.6)
            label(556.86,339.75,'1650',7.6)
            label(367.79,363.75,'Вентилятор за съёмной панелью шкафа.',7.6)
            label(367.79,373.5,'Вывод за вентилятором на перегородке',7.6)
            label(367.79,382.5,'с кухней. Правая клавиша Вк3.',7.6)
            controls()
        elif number in notes:
            y,title,value=notes[number]
            x=732 if number in (7,10) else 909
            if number in (22,25): x,y=86,85
            if number==19: x=86
            if title: label(x,y,title,11,True,TEAL)
            end=para(x,y+18,210 if number in (22,25) else 650 if number==19 else 1159-x,value,9 if number==33 else 10,14)
            assert end<(810 if number==19 else 726),(number,end)
            if number==23:
                label(x,end+13,'В2   /   строка 46',10,True,TEAL)
                para(x,end+30,247,'Центр розетки теперь на 1650 мм. Метраж РК8 → В2 в таблице до переноса. Длину кабеля уточнить по трассе до шкафа.',9.5,13)
            if number==34:
                assert end<411
                rect(914,417,100,7,'#d4cab9',INK)
                rect(914,424,100,146,'#f0ebde',INK)
                rect(953.6,424,.8,146,INK)
                rect(994,424,20,146,'#e0d9cb',INK)
                for i in range(10):
                    rect(997,430+i*2.6,14,1,SUB)
                label(1004,467,'В3',8,True,TEAL,True)
                rect(914,570,100,47,WHITE,LINE)
                rect(914,617,100,9,'#e8e5de',INK)
                label(1021,423,'Планка 50 до полотна',10,True)
                label(1021,441,'Верх шкафа 2650',10)
                label(1021,489,'Ширина 745',10)
                label(1021,505,'Глубина 250 с фасадами',10)
                label(1021,521,'Высота 1100',10)
                rect(911,554,6,6,WHITE,TEAL)
                label(1021,552,'В2 у умывальника 1650',10,True,TEAL)
                label(1021,570,'Низ шкафа 1550',10)
                label(1021,596,'Открытая ниша 350',10,True,TEAL)
                label(1021,625,'Верх короба 1200',10)
                para(909,655,250,'Проверить доступ к В3, сечение и тягу канала, петли у В2 и крепление планки. На листе 32 вывод В3 на 2500 мм, центр вентилятора в модели на 2520 мм. Сверить по месту.',10,14)
            if number==10:
                para(731,80,425,'Ванна 170 × 70 см с изливом и двумя лейками. У двери стиральная машина 60 × 45 см и полки. Умывальник на подвесной тумбе, над ним зеркало с подсветкой. Справа от сидящего на унитазе, у тумбы, гигиенический душ со скрытым смесителем и подводом воды снизу. Водяной полотенцесушитель 50 × 80 см на перегородке с кухней сдвинут к двери вместе с выводами. Шкаф до стены, решётка на съёмной панели.',9,13)
                for name,px in [('v2',732),('mixer-09',949)]:
                    with Image.open(OUT/'visual'/f'{name}.jpg') as source:
                        detail=ImageOps.fit(source,(828,980))
                        c.drawImage(ImageReader(detail),px,H-596,207,245)
                label(732,617,'В2   /   розетка на боковине шкафа',10,True,TEAL)
                para(732,635,205,'Центр на 1650 мм от чистого пола, на 100 мм выше низа шкафа. Сверить корпус, петли и подвод кабеля до изготовления мебели.',9.5,13)
                label(949,617,'09   /   гигиенический душ',10,True,TEAL)
                para(949,635,207,'Одно отверстие на уровне верха сиденья. Центр смесителя на 430 мм от пола. Рычаг сверху, шланг подключён к корпусу снизу. Держатель на 765 мм. См. лист 32.',9.5,13)
                label(750,192,'— Душ у тумбы. Смеситель со встроенным выходом шланга на высоте 430 мм',9)
            if number==32:
                assert end<626
                bathroom_elevations()
                rect(905,625,260,91,PALE,r=4)
                label(915,642,'09   /   Гигиенический душ',11,True,TEAL)
                mark(922,659,'Х')
                mark(940,659,'Г')
                label(951,662,'→  скрытый смеситель  →  шланг и лейка',9.5,True)
                para(915,679,240,'Справа от сидящего. ХВС и ГВС снизу в коробе. Одно отверстие под смеситель по шаблону прибора. Проверить раму и длину шланга.',9.5,13)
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
    for i in [1,4,*changed]:
        Image.open(TMP/f'sheet-{i:02}.png').save(OUT/f'pages/{i:02}.jpg',quality=92)
    for i in [18,26]:
        subprocess.run(['pdftoppm','-f',str(i),'-l',str(i),'-scale-to','2382','-png',str(target),str(TMP/'full')],check=True)
    im=Image.open(TMP/'full-18.png')
    im.crop((152,158,1750,880)).save(OUT/'water.png')

    im=Image.open(TMP/'full-26.png')
    im.crop((140,1192,1740,1612)).save(ROOT/'electric/neptun.png')
    outlet_board(target)
    wall_view(target)
    # Use the current drawings for the three navigation thumbnails.
    for name,file,area in [
        ('3d',OUT/'visual/obzor.jpg',None),
        ('proekt',OUT/'pages/01.jpg',(36,14,716,439)),
        ('plan',OUT/'visual/plan.jpg',None),
        ('razmery',ROOT/'plan/razmery-plan.jpg',(202,1220,1802,2220)),
        ('electric',ROOT/'electric/rozetki.png',(280,729,1880,1729)),
    ]:
        with Image.open(file) as im:
            source=im.crop(area) if area else im
            source.resize((800,500),Image.Resampling.LANCZOS).convert('RGB').save(ROOT/f'thumbs/{name}.jpg',quality=91)
    size=f'{target.stat().st_size/1_000_000:.1f}'.replace('.',',')
    for page in ('index.html','proekt.html'):
        path=ROOT/page
        html=re.sub(r'(PDF, |Скачать PDF · )\d+,\d МБ',lambda m:m[1]+size+' МБ',path.read_text('utf8'),count=1)
        path.write_text(html,encoding='utf8',newline='\n')
    web_tables()
    print(target.stat().st_size,changed)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path,required=True)
    build(parser.parse_args().source)
