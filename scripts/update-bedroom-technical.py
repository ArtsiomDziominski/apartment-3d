"""Revise the existing technical PDF after the approved bedroom-lamp change.

Pass an explicit pre-revision PDF with --source. Replaces photo resources only,
adds notes in unused sidebar space on sheets 20/32, preserves all sheets (36 with the plaster sheet),
vector plans, electrical connection centres and dimensions. Run after captures.
"""
from pathlib import Path
from io import BytesIO
import argparse
import subprocess
import json
from PIL import Image, ImageOps
from pypdf import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]


def main(source):
    writer = PdfWriter(clone_from=str(source))
    photos = {'X8':'obzor', 'X10':'gostinaya', 'X11':'kuhnya', 'X12':'spalnya',
              'X13':'vannaya', 'X23':'obzor-okna', 'X26':'vhod', 'X27':'prihozhaya',
              'X30':'podsvetka', 'X33':'kuhnya-sboku', 'X36':'shkaf', 'X39':'stol',
              'X40':'polki', 'X43':'bath-reverse', 'X46':'obzor-night', 'X47':'vhod-night'}
    replaced = set()
    photos.update({f'X{885+i}':f'palette-{i}' for i in range(6)})
    for page in writer.pages:
        for resource in list(page.images):
            key = resource.name.split('.')[0]
            if key not in photos or key in replaced:
                continue
            shot = photos[key]
            folder = 'realistic/source' if shot in ['bed-head','bath-reverse'] else 'visual'
            im = ImageOps.fit(Image.open(ROOT/f'proekt/{folder}/{shot}.jpg').convert('RGB'), resource.image.size)
            resource.replace(im, quality=94, subsampling=0)
            replaced.add(key)
    pdfmetrics.registerFont(TTFont('Bedroom', 'C:/Windows/Fonts/segoeui.ttf'))
    pdfmetrics.registerFont(TTFont('Bedroom-Bold', 'C:/Windows/Fonts/segoeuib.ttf'))
    for number in [20,32]:
        page = writer.pages[number-1];w,h = map(float,(page.mediabox.width,page.mediabox.height))
        buf=BytesIO();c=canvas.Canvas(buf,pagesize=(w,h))
        x,y=910,440 if number==20 else 500
        c.setFillColorRGB(.12,.12,.12);c.setFont('Bedroom-Bold',10)
        c.drawString(x,y,'Бра спальни: выбранный вариант')
        c.setFont('Bedroom',9)
        for i,line in enumerate(['Компактный чёрный цилиндр.', 'Верхняя часть — свет вверх.',
                                 'Нижний спот — наклон на шарнире.', 'С7/С8: прежние места и высота 1500 мм.',
                                 'Выключатель на корпусе; питание прежнее.', 'Модель и габариты изделия уточняются.',
                                 'Утверждено пользователем 01.12.2026.']):
            c.drawString(x,y-20-i*15,line)
        c.save();buf.seek(0);page.merge_page(PdfReader(buf).pages[0])
    count=len(writer.pages)
    writer.add_metadata({'/Subject':f'Бра спальни обновлены 01.12.2026; {count} листов, привязки сохранены'})
    output=ROOT/'proekt/dizain-proekt.pdf'
    writer.write(output)
    subprocess.run(['pdftoppm','-scale-to','728','-jpeg','-jpegopt','quality=90',str(output),str(ROOT/'tmp/lamps/technical')],check=True)
    for i in range(1,count+1):
        Image.open(ROOT/f'tmp/lamps/technical-{i:02d}.jpg').save(ROOT/f'proekt/pages/{i:02d}.jpg',quality=90)
    print(f'Technical PDF: {count} sheets; {len(replaced)} photo resources refreshed')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--source',required=True,type=Path)
    main(parser.parse_args().source)
