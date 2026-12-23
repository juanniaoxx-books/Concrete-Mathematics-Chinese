#!/usr/bin/env python3
"""《具体数学》译稿完整性/体例基本检查（不替代人工看图）。"""
from pathlib import Path
import re, sys
ROOT=Path(__file__).resolve().parent.parent
PARTS=[('c1.md','ch01',1),('c2.md','ch02',2),('c3.md','ch03',3),('c4.md','ch04',4),('c5.md','ch05',5),('c6.md','ch06',6),('c7.md','ch07',7),('c8.md','ch08',8),('c9.md','ch09',9)]

def main():
    bad=False
    for fn,src,ch in PARTS:
        p=ROOT/fn
        if not p.exists():
            print('MISSING',fn); bad=True; continue
        s=p.read_text(encoding='utf-8')
        sr=(ROOT/'work'/'src'/({'ch01':'ch01','ch02':'ch02','ch03':'ch03','ch04':'ch04','ch05':'ch05','ch06':'ch06','ch07':'ch07','ch08':'ch08','ch09':'ch09','appA':'appA','appB':'appB','appC':'appC'}[src]+'.en.txt')).read_text()
        notes_src=len(re.findall(r'^::: 旁批',sr,re.M)); notes_out=len(re.findall(r'^!!! note "旁批"',s,re.M))
        tags=len(re.findall(r'\\tag\{',s)); imgs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',s)
        missing=[x for x in imgs if not (ROOT/x).exists()]
        leftovers=[]
        for pat in [r'::: 旁批',r'\[\[HEADING',r'\\x0[cbe]',r'\\x14',r'\\x15',r'\\tag\{[^}]*\}\{']:
            if re.search(pat,s): leftovers.append(pat)
        print(f'{fn:8s} chars={len(s):7d} notes {notes_out}/{notes_src} tags={tags:3d} imgs={len(imgs):3d} missing_imgs={len(missing)}')
        if notes_out<notes_src or missing or leftovers: print('  !!', 'notes',notes_out,notes_src,'missing',missing[:3],'leftovers',leftovers); bad=True
        if re.search(r'^#{1,3} .*[\u4e00-\u9fff]',s,re.M) is None: print('  no zh heading?')
    print('CHECK', 'FAIL' if bad else 'OK')
if __name__=='__main__': main()
