#!/usr/bin/env python3
"""裁出《具体数学》的单幅插图（供译者/统稿用）。

例子：
  # 用 150dpi page-NNN.png 的像素坐标（左上为原点）
  python scripts/crop_cm.py --page 19 --px 300,330,1100,700 --out images/ch01/fig-01-01.png --dpi 220
  # 或用 PDF 点坐标（595×842）
  python scripts/crop_cm.py --page 19 --pt 144,158,529,336 --out images/ch01/fig-01-01.png
"""
import argparse, re
from pathlib import Path
import pymupdf

ROOT=Path(__file__).resolve().parent.parent

def parse_box(s):
    a=[float(x) for x in re.split(r'[,\s]+',s.strip())]
    if len(a)!=4: raise SystemExit('box 需为 x0,y0,x1,y1')
    return a

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--page',type=int,required=True)
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--px'); g.add_argument('--pt')
    ap.add_argument('--out',required=True); ap.add_argument('--dpi',type=int,default=220)
    ap.add_argument('--padpx',type=float,default=4)
    a=ap.parse_args()
    doc=pymupdf.open(str(ROOT/'Concrete Mathematics.pdf')); page=doc[a.page-1]
    w,h=1240,1755
    if a.px:
        x0,y0,x1,y1=parse_box(a.px); sc=page.rect.width/w
        pt=pymupdf.Rect(x0*sc,y0*sc,x1*sc,y1*sc)
    else:
        pt=pymupdf.Rect(*parse_box(a.pt))
    if a.padpx:
        pad=a.padpx if a.px else a.padpx*page.rect.width/w
        pt=pymupdf.Rect(pt.x0-pad,pt.y0-pad,pt.x1+pad,pt.y1+pad)
    if pt.x0<0 or pt.y0<0 or pt.x1>page.rect.width or pt.y1>page.rect.height:
        raise SystemExit(f'box out of page: {pt}')
    out=Path(a.out); out.parent.mkdir(parents=True,exist_ok=True)
    pix=page.get_pixmap(clip=pt,dpi=a.dpi)
    pix.save(str(out))
    print(f'{out} <- page {a.page} box {tuple(round(v,1) for v in pt)} {pix.width}x{pix.height}')

if __name__=='__main__': main()
