#!/usr/bin/env python3
"""按页渲染原书供校对（只供 work/ 使用，不进入站点）。"""
from pathlib import Path
import argparse, pymupdf
ROOT=Path(__file__).resolve().parent.parent
ap=argparse.ArgumentParser(); ap.add_argument('--first',type=int,default=6); ap.add_argument('--last',type=int,default=650); ap.add_argument('--dpi',type=int,default=150); ap.add_argument('--overwrite',action='store_true'); a=ap.parse_args()
out=ROOT/'work'/'pages'; out.mkdir(parents=True,exist_ok=True)
doc=pymupdf.open(str(ROOT/'Concrete Mathematics.pdf'))
for pno in range(a.first,a.last+1):
    dst=out/f'page-{pno:03d}.png'
    if dst.exists() and not a.overwrite: continue
    pix=doc[pno-1].get_pixmap(dpi=a.dpi); pix.save(str(dst))
print('done')
