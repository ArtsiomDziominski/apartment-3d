"""Revision of 36 vector sheets. Input: the pre-finish PDF from git 653e96c.
Run after the Chrome captures with --source pointing to a separate copy of that PDF.
Requires PyMuPDF, Pillow, ReportLab, pypdf and Poppler. All sheet coordinates are pt.
Furniture coordinates are taken from 3d.html (metres), converted to mm for drawings.
"""
from pathlib import Path
from io import BytesIO
import argparse, json, os, re, runpy, subprocess
import pymupdf as pdf
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
OUT=ROOT/'proekt/dizain-proekt.pdf'
TMP=ROOT/'tmp/pdfs'
TMP.mkdir(parents=True,exist_ok=True)
parser=argparse.ArgumentParser()
parser.add_argument('--source',required=True,type=Path)
source=parser.parse_args().source
assert source.resolve()!=OUT.resolve()
doc=pdf.open(source)
assert len(doc)==36 and '1230' in doc[33].get_text()
fontdir=Path(os.getenv('ALBUM_FONT_DIR','C:/Windows/Fonts'))
fonts=[pdf.Font(fontfile=str(fontdir/name)) for name in ('segoeui.ttf','segoeuib.ttf')]
def rgb(code):
    return tuple(bytes.fromhex(code)[i]/255 for i in range(3))
INK='2E2C29'; SUB='655E55'; WHITE='FFFFFF'; OAK='AF9677'; GREIGE='C3BBAE'
TAUPE='8A8073'; LINEN='DDD7CC'; GRAPH='454540'; STONE='60706D'; PURPLE='7B5EA6'
def rect(x,y,r,b,fill=WHITE,stroke=None,w=.5):
    p.draw_rect((x,y,r,b),color=rgb(stroke) if stroke else None,fill=rgb(fill) if fill else None,width=w)
def line(x,y,r,b,color=INK,w=.5,dash=None):
    p.draw_line((x,y),(r,b),color=rgb(color),width=w,dashes=dash)
def txt(x,y,s,size=8,b=False,color=INK,align='left',width=None,rot=0):
    font=fonts[int(b)]
    if width:size=min(size,width/font.text_length(s,fontsize=1))
    offset=font.text_length(s,fontsize=size)*{'left':0,'center':.5,'right':1}[align]
    if rot:y+=offset
    else:x-=offset
    p.insert_text((x,y),s,fontname='RevBold' if b else 'Rev',fontsize=size,color=rgb(color),rotate=rot)
def center(x,y,s,size=7,**kw):txt(x,y,s,size,align='center',**kw)
def dot(x,y,r,color,fill=WHITE):
    p.draw_circle((x,y),r,color=rgb(color),fill=rgb(fill),width=.65)
def note(y,title,lines,x=906,w=259):
    rect(x,y,x+w,y+34+12*len(lines),'F4F0EA')
    rect(x,y,x+2,y+34+12*len(lines),OAK)
    txt(x+10,y+17,title,9,True,GRAPH,width=w-18)
    for i,s in enumerate(lines):txt(x+10,y+33+12*i,s,8,color=SUB,width=w-18)
def dim(x,y,r,value):
    line(x,y,r,y,SUB,.4)
    for k in (x,r):line(k-2,y+2,k+2,y-2,SUB,.55)
    center((x+r)/2,y-3,str(value),6.8)
def vdim(x,y,b,value):
    line(x,y,x,b,SUB,.45)
    for k in (y,b):line(x-2,k+2,x+2,k-2,SUB)
    center(x-3,(y+b)/2,str(value),7,rot=90)
def caption(x,y,s):
    txt(x,y,s,9,True,GRAPH)
def switch(x,y):
    dot(x,y,4,PURPLE)
    line(x+3,y-3,x+12,y-12,PURPLE,.7)
    line(x+12,y-12,x+16,y-8,PURPLE,.7)

# Keep the original vector drawing outside revised areas. Remove old lettering
# from the searchable text layer as well as replacing the visible annotations.
def prepare(n):
    changes={
      1:[(60,239,221,255)],2:[(907,94,1168,101)],3:[(476,228,849,264)],
      5:[(730,71,1168,133)],7:[(730,98,1166,118)],13:[(916,257,1165,273)],
      15:[(264,523,287,586)],19:[(916,256,1166,262),(287,467,301,474)],20:[(1143,254,1164,261)],
      21:[(296,498,312,511)],23:[(646,444,836,450)],24:[(298,498,341,511)],
      25:[(298,498,341,511)],26:[(73,214,261,230)],
      27:[(363,338,450,357),(430,594,523,622),(904,37,1170,317)],
      28:[(904,37,1170,317)],30:[(478,24,890,795)],
      33:[(1129,199,1166,206),(1129,214,1166,220)],
      34:[(72,62,890,418),(905,44,1167,51),(916,162,1168,169)],
      35:[(68,47,884,238),(69,414,341,426),(901,24,1172,718)]
    }
    if n in (12,13,14):changes.setdefault(n,[]).extend([(189,375,198,397),(189,545,198,565)])
    if n not in (1,18,36):changes.setdefault(n,[]).append((973,805,1001,812))
    for box in changes.get(n,[]):p.add_redact_annot(box,fill=False,cross_out=False)
    if changes.get(n):p.apply_redactions(images=0,graphics=0)
    for i,font in enumerate(fonts):p.insert_font(fontname='RevBold' if i else 'Rev',fontbuffer=font.buffer)
    if n not in (1,18,36):txt(974.4,811.4,'12.2026',7.4)

def plan(n):
    # 1:40. Window wall Z=0 at y=258.70. Niche starts at 4800.
    x=254.8; end=297.32; top=467.05; base=598.86
    if n in (12,13,14):
        rect(186,506,239.4,517)
        line(198.1,506,198.1,517,SUB,.45)
        line(194.7,top,240.6,top,SUB,.4)
        line(195.8,top+2.3,200.4,top-2.3,SUB,.55)
        center(196,(258.7+top)/2,'2940',5.7,rot=90)
        center(196,(top+base)/2,'1860',5.7,rot=90)
        return
    if n==19:
        rect(x+.4,top,end,512.1,'F2EEE6')
        for k in range(4,87,8):
            line(x+max(0,k-45),top+min(45,k),x+min(42,k),top+max(0,k-42),'D7CBB8',.4)
        line(x,474.84,332.75,474.84)
        line(x-2,476.84,x+2,472.84)
        rect(285,467.9,302,473.9)
        center(293.8,473,'1100',5.6)
        line(x,top,end,top);line(end,top,end,513)
        return
    # Clear only furniture linework. Leave the board, P2 and old unrelated circuits intact.
    if n!=22:
        rect(x+.4,top+.1,end+1,535.4)
        rect(x+.4,535,end+1,base-.45)
    else:
        rect(252.25,499,254.8,507,'DFDCD7')
        rect(255.4,470,298,546)
        line(x,470,x,546)
        rect(261,463,262.7,469)
        rect(265,568.8,297.6,570.8)
    color=INK if n==15 else 'ACA397'
    weight=.55 if n==15 else .32
    if n==15:rect(x+.4,top,end,base,'F5EEE4')
    if n==28:line(256.7,top,256.7,base,GREIGE,3)
    for mm in (0,520,1040,1450,1860):
        y=top+mm*72/1016
        line(x,y,end,y,color,weight)
    line(end,top,end,base,color,weight)
    if n in (24,25):
        line(262.59,588.23,301.57,579.87,SUB,.3)
        rect(258.34,583.98,266.85,592.48,'B77617',WHITE)
        line(261.18,557.4,301.57,551.52,SUB,.3)
        rect(256.22,546.77,266.14,568.03,'595651',INK)
    if n==15:
        rect(269,497,282,569,'F5EEE4')
        center(278,533,'шкаф 1860×600',6.2,rot=90)
        note(314,'Прихожая  /  шкаф до тумбы',['Габариты в модели 1860 × 600 × 2650 мм.','Секция со штангой 1040 мм, со щитом 820 мм.','Тумба у дивана 500 × 500 мм. См. листы 30 и 34.'])
    if n in (20,21,25):line(295.2,top+2.13,295.2,base-2.13,'C87421',1.5,'[4 2] 0')
    if n in (21,22,24,25):
        if n!=22:rect(297.7,494,342 if n!=21 else 313,511)
        if n in (21,25):
            # End the existing dashed arc at the new switch.
            rect(290.6,457,298,466.94)
            line(287.4,463,297,456,PURPLE,.6,'[3 2] 0')
        if n==22:
            line(261.9,464.1,261.9,462.5,PURPLE,.8)
            line(261.9,462.5,287.4,462.5,PURPLE,.8)
            line(287.4,462.5,287.4,467,PURPLE,.8)
        switch(287.4,463)
        if n!=22:
            line(292,463,306,470,SUB,.4)
            txt(308,472,'Вк2 1 кл h 900',5.8,True,PURPLE)
        if n in (24,21):
            note(548,'Вк2  /  торец шкафа',['Центр на высоте 900 мм над чистым полом.','В модели ось в 460 мм от стены с диваном.','До монтажа согласовать крепление и трассу.'])

def gallery():
    rect(72,62,890,418)
    caption(75,77,'Прихожая   /   фасады, вид от прохода')
    caption(494,77,'Прихожая   /   наполнение и доступ к щиту')
    # 1:30. Left to right from the entrance: 700, 410, 410, 520, 520.
    k=72/762;top=106;bottom=top+2700*k
    for x in [150,559]:
        X=lambda mm:x+k*mm
        Y=lambda mm:bottom-k*mm
        rect(x,top,X(2560),bottom,'FCFAF6',INK)
        rect(x,top,X(2560),Y(2650),OAK,INK)
        rect(x,Y(1900),X(700),Y(600),'F1E6D6',INK)
        rect(x,Y(600),X(700),Y(450),LINEN,INK)
        rect(x,Y(2650),X(700),Y(1900),'DCC6A8',INK)
        line(X(350),Y(2650),X(350),Y(1900))
        line(X(278),Y(540),X(425),Y(540),INK,1.25)
        for a in [100,270,430,600]:dot(X(a),Y(1650),1.8,INK,INK)
        center(X(350),Y(1210),'крючки 1650',6.5);center(X(350),Y(195),'обувь',6.5)
        if x==150:
            rect(X(700),Y(2650),X(2560),Y(62),'D3BB9D',INK)
            for a in (1110,1520,2040):line(X(a),Y(2650),X(a),Y(62))
            for a in (1070,1150,2000,2080):line(X(a),Y(950),X(a),Y(1350),INK,1.35)
            line(X(730),Y(52),X(2530),Y(52),'C57822',1.9)
            dims=[700,410,410,520,520]
        else:
            line(X(1520),Y(2650),X(1520),bottom)
            for a in (450,850,1250,2050):line(X(700),Y(a),X(1520),Y(a),SUB,1.2)
            for a in (2050,2330):line(X(1520),Y(a),X(2560),Y(a),SUB,1.2)
            rect(X(1135),Y(1900),X(1435),Y(1500),GRAPH)
            center(X(1285),Y(1700)+2,'Щ',8,b=True,color=WHITE)
            center(X(930),Y(1700),'щиток',6.5)
            center(X(1110),Y(1020),'полки',7)
            line(X(1540),Y(1970),X(2540),Y(1970),INK,1.1)
            center(X(2040),Y(1790),'штанга 1970',7)
            dims=[700,820,1040]
        line(x-6,bottom,X(2560)+6,bottom,INK,1.3)
        a=0
        for w in dims:
            dim(X(a),bottom+17,X(a+w),w);a+=w
        dim(x,bottom+34,X(2560),'2560')
        vdim(x-16,top,bottom,'2700')
        vdim(X(2560)+15,Y(2650),bottom,'2650')
    center(271,413,'Л10   /   1800 мм в цоколе, отступы по 30 мм',7.6,b=True)
    center(680,413,'Ось Щ в 1285 мм от входной стены. Низ 1500, верх 1900.',7.6,b=True)


def elevations():
    rect(478,24,890,795)
    caption(485,38,'2. Гостиная  /  стена с диваном')
    txt(485,50,'Г3 и Г4 на стене. Вк2 вынесен на торец шкафа над тумбой, см. вид справа.',7)
    k=72/762
    x=506; base=318
    X=lambda mm:x+mm*k
    Y=lambda mm:base-mm*k
    rect(x,Y(2700),X(2940),base,'E6E2DC',INK)
    rect(x,Y(2700),X(2940),Y(890),'706C66')
    rect(X(1000),Y(1820),X(2100),Y(1120),'E9DDCB',GRAPH,1.4)
    center(X(1550),Y(1430),'картина 1100 × 700',7)
    rect(x,Y(620),X(500),base,TAUPE,INK)
    rect(x,Y(130),X(500),base,GRAPH)
    rect(X(550),Y(880),X(2550),base,LINEN,INK)
    center(X(1500),Y(520),'диван',8)
    rect(X(2570),Y(550),X(2770),base,TAUPE,INK)
    for mm,t in [(340,'Г4'),(2750,'Г3')]:
        a=X(mm);h=Y(300)
        dot(a,h-16,8,'216EB0','216EB0');center(a,h-13,t,7,b=True,color=WHITE)
        rect(a-5,h-3,a+5,h+3,WHITE,'216EB0')
        line(a,h-3,a,h+3,'216EB0')
    vdim(x-12,Y(2700),base,'2700')
    for a,b in [(0,340),(340,2750),(2750,2940)]:dim(X(a),334,X(b),b-a)
    dim(x,352,X(2940),2940)
    txt(x,371,'От торца шкафа до окна. Центры Г3 и Г4 на высоте 300 мм.',7)
    txt(x,383,'Г4 в тумбе 500 × 500 × 620 мм. Внизу ниша для робота.',7)
    x=810
    rect(x,Y(2700),X(600),base,'D6BFA4',INK)
    rect(x,Y(620),X(500),base,TAUPE,INK)
    dot(X(460),Y(900),7,PURPLE,PURPLE);center(X(460),Y(900)+2,'Вк2',6,b=True,color=WHITE)
    vdim(X(600)+10,Y(900),base,900)
    dim(x,334,X(460),460);dim(x,352,X(600),600)
    center(X(300),371,'торец шкафа',7,b=True)
    center(X(300),383,'от стены',7)
    caption(485,426,'4. Прихожая  /  ниша и шкаф со стороны прохода')
    txt(485,439,'Слева входная стена. Фасады сняты. Щ и П2 остаются в секции с полками.',7)
    x=510;base=714
    rect(x,Y(2700),X(2560),base,'F3EEE7',INK)
    rect(x,Y(2700),X(2560),Y(2650),OAK,INK)
    for a in (700,1520):line(X(a),Y(2650),X(a),base)
    rect(x,Y(2650),X(700),Y(1900),'D5BFA5',INK)
    rect(x,Y(600),X(700),Y(450),'D5BFA5',INK)
    center(X(350),Y(2250),'антресоль',7)
    for a in [100,270,430,600]:dot(X(a),Y(1650),1.8,INK,INK)
    for a in (450,850,1250,2050):line(X(700),Y(a),X(1520),Y(a),SUB)
    for a in (1970,2050,2330):line(X(1520),Y(a),X(2560),Y(a),SUB)
    center(X(2040),Y(1570),'штанга 1970',7)
    rect(X(1135),Y(1900),X(1435),Y(1500),GRAPH)
    center(X(1285),Y(1700)+2,'Щ',8,b=True,color=WHITE)
    rect(X(850)-4,Y(150)-4,X(850)+4,Y(150)+4,'AF722C')
    center(X(850),Y(290),'П2',7,b=True)
    line(X(730),Y(54),X(2530),Y(54),'C7751C',1.6)
    vdim(x-14,Y(2700),base,'2700')
    for a,b in [(0,850),(850,1285),(1285,2560)]:dim(X(a),732,X(b),b-a)
    dim(x,752,X(2560),2560)
    txt(510,777,'Л10 от Вк1   /   подсветка цоколя 1800 мм. Размеры шкафа по листу 34.',7.3,True)
    note(498,'Центры, мм',['Щ     1700','П2     150','Вк2   900'],x=770,w=106)
    note(605,'Вк2  /  по модели',['Ось 460 от стены.','Крепление и трассу','согласовать до','заказа шкафа.'],x=770,w=106)
    note(303,'Стена за диваном',['Графитовая отделка от окна до торца шкафа.','Вк2 на боковине со стороны тумбы. Положение','показано по 3D. Проверить доступ и подвод кабеля.'])

def floors():
    # Erase the kitchen strip including the old red joint. Continue the plank pattern.
    rect(376.7,571.3,564.1,648.1,'F0E2CB')
    for i in range(11):
        y=572.2+i*7.09
        line(377,y,563.8,y,'D6C4A5',.5)
        for u in range(381+(i%2)*42,564,85):line(u,y,u,min(648,y+7.09),'D6C4A5',.5)
    center(471,608,'единый пол с гостиной',6.4,b=True)
    center(412,350,'ламинат под дуб',6.3,b=True)
    rect(906,38,1170,328)
    for i,(color,label) in enumerate([('F0E2CB','Дуб. Комнаты, кухня и прихожая'),('D0D6D7','Ванная с порогом, 4,20 м² по проекту'),('DDDAD5','Балкон, 3,60 м² по проекту')]):
        y=46+23*i;rect(910,y,933,y+14,color,SUB);txt(940,y+10,label,8)
    note(129,'Кухня и гостиная',['Одинаковый декор и направление досок до цоколя.','Отдельную полосу плитки и стык у кухни исключить.','Площадь заказа определить по чистовому обмеру.','Запас и зазоры сверить с требованиями изготовителя.'])
    note(235,'Ванная и балкон',['Керамогранит сохраняется в обеих зонах.','Стык у двери ванной сверить по отметкам пола.','Гидроизоляция ванной по проекту с заходом на','стены 200 мм, у ванны до её верха.'])
    note(340,'До заказа',['Уточнить артикул покрытия и условия применения','на кухне. Плинтус в цвет стен или пола. Под','встроенными шкафами плинтус не устанавливать.','Запас на подрезку по проекту 10–15 %.','Керамогранит ванной и балкона 300 × 300 мм.'])

def walls():
    line(256.7,259,256.7,467,GRAPH,3.5)
    line(608.7,500.3,721.4,500.3,GRAPH,3.5)
    rect(906,38,1170,320)
    for i,(color,label) in enumerate([(GREIGE,'Грейж, моющаяся матовая краска'),(GRAPH,'Графит, акцентные поверхности'),('C1A985','Фартук, цельная панель под светлый камень'),('5A99A2','Ванная, плитка до потолка')]):
        y=46+23*i;rect(910,y,933,y+14,color,SUB)
        txt(940,y+10,label,8,width=222)
    note(153,'Акцентные стены  /  по модели',['За диваном от окна до шкафа 2940 мм.','В спальне над изголовьем по ширине 1600 мм.','Границы и цвет проверить на выкрасках.'])
    note(244,'Кухня и ванная',['Фартук около 1,5 м² по исходному проекту.','Вырезы и примыкания проверить по месту.','Ванная около 19,8 м² по проекту. Светлая плитка,','экран ванны и короб инсталляции под камень.'])
    note(346,'Примечания',['Откосы в цвет стен. За встроенной мебелью заход','чистовой отделки 100 мм. Плитка после гидроизоляции.','Плитка 300 × 600 мм от оси раковины, швы 2 мм.','Затирка в тон. Штукатурка 10 мм по листу 36.','Площади уточнить обмером с учётом раскладки.','Запас по проекту 10 %.'])

def finishes():
    rect(69,46,888,239);rect(900,22,1173,719)
    caption(71,57,'Основная отделка    /    дуб, грейж и графит')
    rows=[
        ('Комнаты, кухня и прихожая','Матовая краска','Грейж',GREIGE),
        ('За диваном и над изголовьем','Акцентная отделка','Графит',GRAPH),
        ('Пол комнат, кухни и прихожей','Единое покрытие без стыка у кухни','Тёплый дуб',OAK),
        ('Шкафы, рейки и рабочий стол','Вертикальная текстура дерева','Дуб',OAK),
        ('Кухня, нижние фасады и тумба ванной','Матовая отделка','Тауп',TAUPE),
        ('Кухня, верхние фасады и планка','Светлая матовая отделка','Слоновая кость',LINEN),
        ('Кухня, столешница и фартук','Светлый камень, цельная панель фартука','Тёплый серо-бежевый','E2D8C9'),
        ('Ванная, экран и короб инсталляции','Камень с прожилками','Серо-зелёный',STONE),
        ('Балкон и пол ванной','Керамогранит, артикул уточнить','Серый, в ванной дымчатый','807870')]
    for i,(where,what,label,color) in enumerate(rows):
        y=78+i*18.3
        line(71,y+6,878,y+6,'D9D3CA',.4)
        txt(74,y,where,8);txt(369,y,what,8)
        rect(614,y-9,638,y+2,color,SUB,.35)
        txt(647,y,label,8)
    txt(71,422,'Основная палитра. Дуб, грейж и графит.',7.1,True)
    caption(908,40,'Цветовые ориентиры   /   3D')
    for i,(label,color) in enumerate([('Дуб',OAK),('Грейж',GREIGE),('Тауп',TAUPE),('Светлый текстиль',LINEN),('Графит',GRAPH),('Камень',STONE)]):
        y=60+i*44
        rect(909,y,975,y+31,color)
        txt(988,y+13,label,9,True);txt(988,y+26,'#'+color,8,color=SUB)
    note(339,'Образцы перед заказом',['HEX передаёт цвет на экране. Точные коды NCS,','RAL и артикулы декоров для основной палитры','не назначены. Утвердить выкраски, текстиль и','образцы дерева при дневном и вечернем свете.'])
    note(448,'Варианты кухни',['Первая иллюстрация показывает текущую модель.','Остальные пять примеров – варианты из меню','«Цвета». Их коды относятся к этим примерам.','Схема пола и размеры мебели общие.'])
    note(558,'Детали',['ТВ-тумба в оттенке тауп, верх под дуб. Ручки','тёмные. Над изголовьем розетки антрацитовые,','бра с поворотной нижней частью. Потолок белый.'])
    txt(70,664,'Гостиная   /   светлая ткань, тёплый дуб и графитовая стена',10,True)
    txt(70,683,'Материалы основной палитры при дневном освещении. Оттенки на экране приблизительные.',8,color=SUB)
    for i,(name,col) in enumerate([('Дуб',OAK),('Грейж',GREIGE),('Тауп',TAUPE),('Ткань',LINEN),('Графит',GRAPH),('Камень',STONE)]):
        a=70+135*i;rect(a,698,a+128,752,col);txt(a,771,name,8,True)


def tint_elevations(n):
    # Use lighter tints on technical sheets to keep the dimension lines readable.
    # Only change vector fills. Preserve original symbols, lettering and strokes.
    stream=p.read_contents()
    if n==31:
        def cabinet(m):
            x,y=map(float,m.groups())
            tint=b'.82 .72 .60' if x==154 else b'.69 .65 .60' if y>=203 else b'.94 .92 .88'
            return tint+m[0][17:]
        stream,count=re.subn(rb'\.9059 \.8745 \.8235 rg [^/]+/G3 gs ([\d.]+) ([\d.]+) ',cabinet,stream)
        assert count==14
    if n==32:
        wall=b'50 24 319 270 re\nf'
        assert wall in stream
        stream=stream.replace(wall,wall+b'\nq .66 .65 .63 rg 50 24 160 157.5 re f Q',1)
        stream=stream.replace(b'0.4314 0.3569 0.2863 rg',b'.75 .64 .51 rg')
    if n==33:
        stream=stream.replace(b'.9137 .8863 .8392 rg',b'.64 .60 .55 rg')
        stream=stream.replace(b'.9255 .9137 .8941 rg',b'.89 .85 .79 rg')
    ref=doc.get_new_xref()
    doc.update_object(ref,'<<>>')
    doc.update_stream(ref,stream)
    p.set_contents(ref)

photos={'X9':'obzor','X23':'obzor-okna','X26':'vhod','X27':'prihozhaya','X10':'gostinaya',
        'X30':'podsvetka','X11':'kuhnya','X33':'kuhnya-sboku','X12':'spalnya','X36':'shkaf',
        'X39':'stol','X40':'polki','X13':'vannaya','X43':'sanuzel','X46':'obzor-night','X47':'vhod-night',
        'X885':'kuhnya',**{f'X{885+i}':f'palette-{i}' for i in range(1,6)}}
seen=set()
for n,p in enumerate(doc,1):
    for ref,_,w,h,_,_,_,key,*_ in p.get_images():
        if ref in seen:continue
        name=photos.get(key)
        if n==10 and w==828:name='gig-dush' if key.endswith('105d') else 'mixer-09'
        if not name:continue
        seen.add(ref)
        buf=BytesIO()
        pic=Image.open(f'proekt/visual/{name}.jpg')
        nw=min(w,pic.width)
        ImageOps.fit(pic,(nw,round(nw*h/w))).save(buf,format='JPEG',quality=94)
        p.replace_image(ref,stream=buf.getvalue())
    if n in (31,32,33):tint_elevations(n)
    prepare(n)
    if n==1:
        txt(62,251,'36 листов  /  А3  /  25.12.2026',10,True)
        txt(62,295,'Дуб, грейж и графит',16,True)
        for j,s in enumerate(['Единый пол в кухне и гостиной','Шкаф до тумбы у дивана, 1860 мм','Вк2 на торце шкафа, привязка по модели']):
            txt(63,322+j*17,s,9.5,color=SUB)
    if n==2:
        txt(909,101,'4. Лист 35. Дуб, грейж и графит. Образцы и варианты отделки.',7.4)
        for i in range(36):
            x=85+(i//18)*397
            y=78+(i%18)*21.1
            p.insert_link({'kind':pdf.LINK_GOTO,'page':i,'to':pdf.Point(0,0),
                           'from':pdf.Rect(x,y,x+369,y+20)})
    if n==3:
        txt(478,236,'12. Основная палитра «Дуб, грейж и графит» приведена на листе 35.',9.4)
        txt(493,249,'Точные коды краски и декоров выбрать по образцам. Выполнить',9.4)
        txt(493,262,'выкраски и согласовать их с заказчиком.',9.4)
    if n==5:
        for j,t in enumerate(['Слева от входа ниша шириной 70 см со скамьёй, ящиком, крючками и антресолью.',
            'Шкаф 186 × 60 см до тумбы у дивана. У ниши две дверцы по 41 см, за ними полки и щит.',
            'Ближе к дивану две дверцы по 52 см и штанга. Подсветка в цоколе длиной 180 см.',
            'Вк2 показан на торце шкафа над тумбой. Точную привязку согласовать перед монтажом.',
            'Перегородка у кухни 100 мм. Свет в прихожей даёт встроенный трек длиной 1,5 м.']):
            txt(731,79+j*13,t,9,width=426)
    if n in (6,8):
        name,title=('interior','Гостиная от входа. Стена за диваном доходит до шкафа.') if n==6 else ('bra','Спальня. Дубовое изголовье, графитовая стена и бра.')
        p.insert_image((732,265,1142,521.25),filename=f'proekt/visual/{name}.jpg')
        caption(732,541,title)
    if n==7:
        txt(731,105,'яруса до 265 см. Нижние фасады цвета тауп, верх светлый. Фартук под светлый камень.',9)
        txt(731,118,'Пол продолжается из гостиной до цоколя кухни. Свет дают трек и подсветка столешницы.',9)
    if n==13:
        txt(917,263,'по голой стене. Напротив стена ванной той же длины. Пол кухни',7.4)
        txt(917,273,'продолжается из гостиной без отдельной полосы плитки.',7.4)
    if n in [12,13,14,15,16,17,19,20,21,22,24,25,28,29]:plan(n)
    if n==19:txt(917,261,'центру прихожей. В спальне трек 2200 поперёк комнаты от',7.4)
    if n==20:txt(1162,260,'1,8 м',7.1,align='right')
    if n==22:note(632,'Трасса 8   /   Вк2',['Конечная точка на торце шкафа по 3D. Способ','подвода и длину уточнить до монтажа.'],x=73,w=157)
    if n==23:
        txt(647,450,'Свет гостиной. Вк2 на торце шкафа, люстра Л1.',7.6)
        note(643,'Вк2   /   строка 8',['4,0 м и итоги таблицы даны до переноса Вк2.','Уточнить длину от РК2 до торца шкафа по месту.'])
    if n==26:
        txt(74,220,'Вк2   На торце шкафа над тумбой, по модели.',7.6)
        txt(93,230,'Свет гостиной. Монтаж уточнить.',7.6)
    if n==27:floors()
    if n==28:walls()
    if n==30:elevations()
    if n==32:
        note(252,'Стена за кроватью',['Графит над дубовым изголовьем на ширину 1600 мм.','С5 и С6 с рамками цвета антрацит. См. лист 35.'])
    if n==33:
        txt(1162,205,'тауп',7.1,True,align='right')
        txt(1162,219,'светлые',7.1,True,align='right')
    if n==34:
        gallery()
        txt(908,50,'Прихожая, створки 410 + 410 + 520 + 520',7.1)
        txt(1162,50,'1860×600×2650',7.1,True,align='right')
        txt(917,168,'до потолка. Фасады и планка под дуб, с вертикальным рисунком.',7.4)
    if n==35:finishes()

doc.set_toc([[1,item['title'],item['no']] for item in json.loads(Path('proekt/sheets.json').read_text(encoding='utf8'))])
doc.set_metadata({**doc.metadata,'subject':'Дуб, грейж и графит. Редакция 25.12.2026. Шкаф 1860 мм, единый пол кухни и гостиной.'})
doc.subset_fonts()
doc.save(OUT,garbage=4,deflate=True)
doc.close()
print('Replaced images:',len(seen))
subprocess.run(['pdftoppm','-scale-to','728','-jpeg','-jpegopt','quality=92',str(OUT),'proekt/pages/sheet'],check=True)
for n in range(1,37):
    (ROOT/f'proekt/pages/sheet-{n:02d}.jpg').replace(ROOT/f'proekt/pages/{n:02d}.jpg')
helper=runpy.run_path('scripts/build-plumbing.py')
helper['outlet_board'](OUT)
helper['wall_view'](OUT)
for name,file,area in [('proekt','proekt/pages/01.jpg',(36,14,716,439)),
                       ('razmery','plan/razmery-plan.jpg',(202,1220,1802,2220)),
                       ('electric','electric/rozetki.png',(280,729,1880,1729))]:
    with Image.open(file) as im:
        im.crop(area).resize((800,500),Image.Resampling.LANCZOS).convert('RGB').save(f'thumbs/{name}.jpg',quality=91)
