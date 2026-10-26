"""Render PDF pages and contact sheets; validate page counts and bounds."""
from pathlib import Path
import json
import pymupdf
from PIL import Image,ImageOps,ImageDraw
ROOT=Path(__file__).resolve().parents[1];O=ROOT/'output'/'pdf_qa';O.mkdir(parents=True,exist_ok=True)
rows=[]
for name,expected in [('Krishna_Rai_BTP2_Report',None),('Krishna_Rai_BTP2_Presentation',15)]:
    d=pymupdf.open(ROOT/'docs'/(name+'.pdf'));assert expected is None or len(d)==expected
    folder=O/name;folder.mkdir(exist_ok=True);thumbs=[]
    for i,page in enumerate(d,1):
        pix=page.get_pixmap(matrix=pymupdf.Matrix(1.3,1.3));dest=folder/f'page-{i:02}.png';pix.save(dest)
        im=Image.open(dest).convert('RGB');im.thumbnail((600,800));tile=Image.new('RGB',(640,845),'#e2e8f0');tile.paste(im,((640-im.width)//2,24));ImageDraw.Draw(tile).text((16,820),f'{name} / {i}',fill='black');thumbs.append(tile)
        text=page.get_text(); assert len(text)>100
        for block in page.get_text('dict')['blocks']:
            if 'lines' not in block:continue
            for line in block['lines']:
                for span in line['spans']:
                    x0,y0,x1,y1=span['bbox']
                    assert x0>=0 and x1<=page.rect.width+1 and y0>=0 and y1<=page.rect.height+1,(i,span)
    for start in range(0,len(thumbs),6):
        sheet=Image.new('RGB',(1920,1690),'#cbd5e1')
        for j,tile in enumerate(thumbs[start:start+6]):sheet.paste(tile,((j%3)*640,(j//3)*845))
        sheet.save(O/f'{name}_sheet_{start//6+1:02}.png')
    rows.append(dict(file=name,pages=len(d),text_bounds='passed'))
(O/'verification.json').write_text(json.dumps(rows,indent=2));print(rows)
