"""Update the 36-sheet technical album from revision 27afbe3 after the captures.

Run with --source pointing to a separate copy of that revision's PDF.
Requires PyMuPDF, Pillow and Poppler. Drawing geometry in mm, annotations in pt.
"""
from pathlib import Path
from io import BytesIO
import argparse, os, re, subprocess
import pymupdf as fitz
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
parser=argparse.ArgumentParser()
parser.add_argument('--source',type=Path,required=True)
source=parser.parse_args().source
out=Path('proekt/dizain-proekt.pdf')
assert source.resolve()!=out.resolve()
doc=fitz.open(source)
assert len(doc)==36 and '11,05 м' in doc[19].get_text()
fontdir=Path(os.getenv('ALBUM_FONT_DIR','C:/Windows/Fonts'))
fonts=[fitz.Font(fontfile=str(fontdir/name)) for name in ['segoeui.ttf','segoeuib.ttf']]
ink=(.16,.15,.14)
brown=(.51,.29,.12)
violet=(.48,.37,.65)
# X, Z, side, linear diffuser, all measured on the axes in 3d.html
squares=[(535,550,2200,600),(4485,1598,1600,410)]
def xy(x,z):
    return .24*(1061.6626+x*.2952751),.24*(1077.9276+z*.2952751)

def label(x,y,s,size=7.4,width=245,bold=False,color=ink,center=False,back=False):
    font=fonts[bold]
    size=min(size,width/font.text_length(s,fontsize=1))
    w=font.text_length(s,fontsize=size)
    if center:x-=w/2
    if back:p.draw_rect((x-1,y-size,x+w+1,y+1),fill=(1,1,1),color=None)
    p.insert_text((x,y),s,fontname='LightBold' if bold else 'LightUI',
                  fontfile=str(fontdir/('segoeuib.ttf' if bold else 'segoeui.ttf')),fontsize=size,color=color)

def dim(vals,at,vert=False):
    pts=[xy(at,a) if vert else xy(a,at) for a in vals]
    p.draw_line(pts[0],pts[-1],color=ink,width=.35)
    for x,y in pts:p.draw_line((x-2,y+2),(x+2,y-2),color=ink,width=.65)
    for i,(a,b) in enumerate(zip(vals,vals[1:])):
        x,y=xy(at,(a+b)/2) if vert else xy((a+b)/2,at)
        label(x-8 if vert else x,y+1.7 if vert else y-2,str(b-a),5.6,center=True,back=True)

def update_plan(n):
    s=p.read_contents().decode('latin1')
    def cut(a,b):
        nonlocal s
        start=s.rindex('q .2952751 ',0,s.index(a))
        end=s.rindex('q .2952751 ',0,s.index(b))
        assert start<end
        s=s[:start]+s[end:]
    if n in (19,20):
        cut('0 2050 m 2350' if n==19 else '0 2550 m 2350','4505 3780 m 6220')
    if n==19:
        cut('1200 1000 m 1150','3200 4620 m 3200')
        a=s.index('2350 1000 m 2350 1800')
        b=s.index('4785 2698 m 4785 2098 l S',a)+len('4785 2698 m 4785 2098 l S')
    else:
        a=s.index('1130 1780 1240 40 re f')
        b=s.index('5765 2098 40 580 re S',a)+len('5765 2098 40 580 re S')
    s=s[:a]+s[b:]
    # Remove old switch curves. Leave the second key of Вк4 (Т3) intact.
    if n in (21,25):
        for mark in ['67.30177 3447.047 m','4476.8186 3362.5758 m']:
            a=s.index(mark); b=s.index(' h f Q',a)
            s=s[:a]+s[b+4:]
    if n==22:
        for start,mark in [('430 2410 m 430 1400','1180 1400 m'),('4370 3005 m 4330 3005','4815 2398 m')]:
            a=s.index(start);b=s.index(' c h S',s.index(mark,a))+6
            s=s[:a]+s[b:]
        # Number bubbles for circuits 9 and 16
        for mark in ['848 1400 m','4618 2398 m']:
            a=s.index(mark);b=s.index(' c h S',a)+6
            s=s[:a]+s[b:]
    xref=doc.get_new_xref()
    doc.update_object(xref,'<<>>')
    doc.update_stream(xref,s.encode('latin1'))
    p.set_contents(xref)

def erase(x,y,w):
    p.add_redact_annot((x,y-3,x+w,y-.8),fill=False,cross_out=False)

def square(x,z,l,mod):
    x1,y1=xy(x,z);x2,y2=xy(x+l,z+l)
    p.draw_rect((x1,y1,x2,y2),width=2.55,color=ink)
    for sign in (-1,1):
        d=sign*l/2
        cx,cz=x+l/2,z+l/2
        p.draw_line(xy(cx-mod/2,cz+d),xy(cx+mod/2,cz+d),width=1.38,color=(1,.90,.65))
        p.draw_line(xy(cx+d,cz-mod/2),xy(cx+d,cz+mod/2),width=1.38,color=(1,.90,.65))

def note(x,y,title,lines,w=245):
    p.draw_rect((x,y,x+w,y+28+len(lines)*12),fill=(.96,.95,.92),color=None)
    label(x+9,y+15,title,8.6,w-18,True)
    for i,t in enumerate(lines):label(x+9,y+30+i*12,t,7.6,w-18)

# Same source cameras, same crop as the previous 36-sheet revision.
shots={5:['vhod','prihozhaya'],6:['gostinaya','podsvetka','interior'],
       8:['spalnya','shkaf','bra'],9:['stol','polki'],11:[None,'vhod-night']}
for n,names in shots.items():
    p=doc[n-1]
    for im,name in zip(p.get_images(),names,strict=True):
        if not name:continue
        ref,_,w,h=im[:4]
        path=Path(f'proekt/visual/{name}.jpg')
        if (w,h)==(1920,1200):data=path.read_bytes()
        else:
            buf=BytesIO()
            ImageOps.fit(Image.open(path),(w,h)).save(buf,format='JPEG',quality=94)
            data=buf.getvalue()
        p.replace_image(ref,stream=data)

for n in (6,8,19,20,21,22,23,25):
    p=doc[n-1]
    if n in (19,20,21,22,25):update_plan(n)
    lines=[]
    def replace(x,y,width,s,size=7.4):
        erase(x,y,width)
        lines.append((x,y,s,size,width))
    if n==6:replace(749.7,179.2,414,' — Квадрат Л1 220 × 220 см выключен. Горят ленты над шторами и за телевизором.',9)
    if n==8:
        replace(731,105.8,429,'дверь открывается на 90°. Основной свет Л2 — квадратный трек 160 × 160 см. Трек Т3',9)
        replace(731,118.4,428,'над рабочей зоной включается отдельно. Две клавиши Вк4 у двери.',9)
    if n in (19,25):
        y=150 if n==19 else 69.8
        replace(940,y,226,'Встроенные треки Т1–Т3 и замкнутые квадраты Л1, Л2.')
        replace(940,y+9.8,226,'Размеры по осям. Раскладка модулей на листе 20.')
    if n==19:erase(415,302.6,50)
    if n==25:
        # Keep leaders, shift their captions clear of the new rails.
        outlets=(.08,.31,.56)
        leads=[
            (430,301.2,407,311,'Г5 ×1 h 300',outlets),
            (424,316.8,405,319,'Вк7 2 кл h 900',violet),
            (408,363.6,390,363.6,'Г1 ×3 +ТВ/LAN h 1100',outlets),
            (419,393.3,402,393.3,'Г6 вывод h 1300',brown),
            (674,372.1,679,365,'С8 вывод h 1500',brown),
            (683,389.8,690,389.8,'С6 ×1 h 1200',outlets)]
        for x,y,*_ in leads:erase(x,y,48)
    if n==20:
        replace(927.9,63.8,203,'Гостиная · квадрат 2200 × 2200 по осям,',7.1)
        replace(927.9,73.4,203,'по одному модулю 600 на каждой стороне',7.1)
        replace(927.9,87,207,'Спальня · квадрат 1600 × 1600, четыре модуля по 410',7.1)
        replace(78,710.9,208,'По осям 21,25 м  ·  предварительно',8.4)
        for i,(room,side,mod) in enumerate([('Гостиная',2200,600),('Спальня',1600,410)]):
            y=729.9+16*i
            replace(103,y,176,f'{room}  ·  квадрат {side} × {side}',8.2)
            replace(415,y,183,f'4 × {mod} по центрам сторон',8.2)
        replace(817,742.9,32,'10 шт.',8.5)
        replace(621,780.9,223,'До раскроя проверить восемь углов, вводы и зазоры.',8.2)
    if n in (21,25):
        replace(930.4,78 if n==21 else 399.8,234,'Квадрат Л1 в гостиной. Лента за ТВ от Г6, с пульта.',7.1)
        replace(930.4,135 if n==21 else 456,234,'Левая клавиша — квадрат Л2, правая — трек Т3 у окна.',7.1)
        erase(308,437.4,6);erase(586,464.8,7)
    if n==22:
        erase(308,359.6,6);erase(574,430.3,8)
    if n in (20,22,25):erase(670,431.6,11)
    if n==23:
        replace(916,660,235,'Проверка трасс 8, 9 и 16',8.6)
        replace(916,676,235,'Длины и итоги даны до переноса Вк2 и изменения Л1, Л2.',7.6)
        replace(916,688,235,'Пересчитать по месту после выбора точек ввода в треки.',7.6)
    if p.first_annot:p.apply_redactions(images=0,graphics=0)
    for args in lines:label(*args)
    if n in (19,20,21,22,25):
        for spec in squares:square(*spec)
    if n in (19,20):
        dim([0,535,2735,3270],2310)
        dim([0,550,2750],900,True)
        dim([3990,4485,6085,6580],1880)
        dim([1360,1598,3198,3435],4840,True)
    if n==19:
        label(408,291,'ниша под шторы 230',4.8,center=True,back=True)
        label(374,355,'Л1   2200 × 2200',7.4,bold=True,center=True)
        label(639,433,'Л2   1600 × 1600',7.4,bold=True,center=True)
    if n==25:
        for _,_,x,y,s,color in leads:label(x,y,s,4.65,color=color,back=True)
        for y,end in [(311,300),(319,314.8),(363.6,361.6),(393.3,391.4)]:
            p.draw_line((441,y-1.5),(458,end),color=(.55,.55,.55),width=.27)
    if n in (20,22,25):label(636,431,'Л2',6,center=True,bold=True,color=brown,back=True)
    if n in (21,25):
        for a,b,c,d in [((287.4,463),(304,467),(323,464),(328,xy(0,2750)[1])),
                        ((572.05,497),(581,491),(590,489),(601,xy(0,3198)[1]))]:
            p.draw_bezier(a,b,c,d,color=violet,width=.65,dashes='[3 2] 0')
        for x,y in [(310,465),(587,493)]:label(x,y,'а',5.6,bold=True,color=violet,back=True)
        if n==21:
            label(370,361,'Л1',6,bold=True,color=brown)
            label(636,431,'Л2',6,bold=True,color=brown)
    if n==22:
        for num,pts,tag in [(9,[(430,2410),(430,2050),(535,2050)],(430,2220)),
                            (16,[(4370,3005),(4330,3005),(4330,2690),(4485,2690)],(4330,2690))]:
            p.draw_polyline([xy(*v) for v in pts],color=violet,width=.85)
            p.draw_circle(xy(*pts[-1]),2,fill=violet,color=violet,width=.3)
            x,y=xy(*tag)
            p.draw_circle((x,y),4.2,color=violet,width=.4,fill=(1,1,1))
            label(x,y+1.6,str(num),4.6,center=True,bold=True,color=violet)
        note(73,200,'Л1 и Л2   /   трассы 9 и 16',['Вводы показаны условно. До монтажа','проверить пересечения с трассами,','доступ к РК2, РК4 и РК6, зазоры для','профиля и закладных. Длины уточнить','по месту. См. лист 23.'],155)

doc.set_metadata({**doc.metadata,'subject':'Квадратные треки Л1 и Л2. Предварительная раскладка по модели квартиры.'})
doc.subset_fonts()
doc.save(out,garbage=4,deflate=True)
doc.close()
subprocess.run(['pdftoppm','-scale-to','728','-jpeg','-jpegopt','quality=92',str(out),'proekt/pages/sheet'],check=True)
for n in range(1,37):
    Path(f'proekt/pages/sheet-{n:02d}.jpg').replace(Path(f'proekt/pages/{n:02d}.jpg'))
for key,path in [('proekt','proekt/pages/01.jpg'),('walk','proekt/visual/interior.jpg'),
                 ('vecher','proekt/visual/podsvetka.jpg')]:
    with Image.open(path) as im:
        if key=='proekt':im=im.crop((36,14,716,439))
        im.resize((800,500),Image.Resampling.LANCZOS).save(f'thumbs/{key}.jpg',quality=91)
