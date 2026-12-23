#!/usr/bin/env python3
"""把 work/pages 的页图做成每页 20 张的接触印样，供译文插图/版式校对。"""
from pathlib import Path
import pymupdf
ROOT=Path(__file__).resolve().parent.parent
PARTS=[('01',15,34),('02',35,80),('03',81,115),('04',116,166),('05',167,270),('06',271,333),('07',334,394),('08',395,452),('09',453,510),('A',511,617),('B',618,645),('C',646,650)]
out=ROOT/'work'/'contact'; out.mkdir(parents=True,exist_ok=True)
for code,first,last in PARTS:
    for si in range(first-1,last,20):
        pages=range(si+1,min(last,si+20)+1)
        doc=pymupdf.open(); pg=doc.new_page(width=5*286,height=4*420)
        for k,pno in enumerate(pages):
            x=(k%5)*286; y=(k//5)*420
            pg.insert_image(pymupdf.Rect(x+2,y+16,x+282,y+408),filename=str(ROOT/'work'/'pages'/f'page-{pno:03d}.png'))
            pg.insert_text((x+8,y+14),f'p{pno}',fontsize=11,color=(0.7,0,0))
        doc.save(out/f'ch{code}-{si+1:03d}.png'); doc.close()
print('done')
