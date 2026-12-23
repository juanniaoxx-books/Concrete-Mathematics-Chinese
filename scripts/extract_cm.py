#!/usr/bin/env python3
"""Concrete Mathematics 专用抽取：正文按段落，页边旁批按锚点夹在段落之后。
输出 work/src/chNN.en.txt（附录 A/B/C → appA.en.txt 等），并打印旁批统计。
"""
from __future__ import annotations
import argparse, re, sys
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "Concrete Mathematics.pdf"
OUT = ROOT / "work" / "src"

PARTS = [
    ("01", "Recurrent Problems", 15, 35),
    ("02", "Sums", 35, 81),
    ("03", "Integer Functions", 81, 116),
    ("04", "Number Theory", 116, 167),
    ("05", "Binomial Coefficients", 167, 271),
    ("06", "Special Numbers", 271, 334),
    ("07", "Generating Functions", 334, 395),
    ("08", "Discrete Probability", 395, 453),
    ("09", "Asymptotics", 453, 511),
    ("A", "Answers to Exercises", 511, 618),
    ("B", "Bibliography", 618, 646),
    ("C", "Credits for Exercises", 646, 651),
]

LIG = {"\x0b": "ff", "\x0c": "fi", "\x0d": "fl", "\x0e": "ffi", "\x0f": "ffl",
       "\x14": "≤", "\x15": "≥", "\x06": "Σ",
       "\u00a1": "(", "\u00a2": ")", "\u00a3": "[", "\u00a4": "]",
       "\u00a5": "⌊", "\u00a6": "⌋", "\u00a7": "⌈", "\u00a8": "⌉",
       "\u00a9": "{", "\u00aa": "}", "\u00ad": "⟨", "\u00ae": "⟩"}

def norm(s: str) -> str:
    for a, b in LIG.items():
        s = s.replace(a, b)
    return s

def dehyphen(lines: list[str]) -> str:
    out = ""
    for i, raw in enumerate(lines):
        t = norm(raw.strip())
        if not t:
            continue
        if i < len(lines) - 1 and t.endswith("-") and len(t) > 1 and t[-2].isalpha():
            # PDF 断词：去掉行尾连字符；真正含连字符的词（如 self-）保留见非小写开头
            nxt = lines[i + 1].strip()
            if nxt and nxt[0].islower():
                out += t[:-1]
                continue
        out += t + " "
    return re.sub(r"\s+", " ", out).strip()

def line_info(page, printed_page: int):
    """返回 (main paragraphs, margin notes). (top,bottom,text)"""
    d = page.get_text("dict")
    lines = []
    for block in d["blocks"]:
        if block.get("type") != 0:
            continue
        for ln in block["lines"]:
            text = "".join(s.get("text", "") for s in ln["spans"]).strip()
            if not text:
                continue
            x0, y0, x1, y1 = ln["bbox"]
            if y0 < 88 or y0 > 651:
                continue  # header / footer
            sizes = [s.get("size", 0) for s in ln["spans"] if s.get("text", "").strip()]
            lines.append({"text": text, "x0": x0, "y0": y0, "x1": x1, "y1": y1, "size": max(sizes or [0])})

    if not lines:
        return [], []
    # NOTE: the PDF page number is offset; use the book's own printed folio.
    # Folios sit in the top/bottom margin as small standalone numbers.
    cands = []
    for w in page.get_text("words"):
        x0, y0, x1, y1, wt = w[:5]
        if re.fullmatch(r"\d{1,3}", wt) and (y1 < 100 or y0 > 640) and (y1 - y0) < 25:
            cands.append(int(wt))
    printed = max(cands) if cands else printed_page
    # odd printed page → margin is on the left; even → right
    if printed % 2 == 1:
        is_margin = lambda l: l["x1"] < 151 and l["y0"] > 90
    else:
        is_margin = lambda l: l["x0"] > 410 and l["y0"] > 90
    margin = [l for l in lines if is_margin(l)]
    main = [l for l in lines if not is_margin(l)]
    main.sort(key=lambda l: (l["y0"], l["x0"]))
    margin.sort(key=lambda l: (l["y0"], l["x0"]))

    # group main lines into paragraphs by first-line indent / large gap / heading size change
    paras = []
    if main:
        left = min(l["x0"] for l in main if l["size"] <= 11.5)
        cur = None
        prev = None
        for l in main:
            new = cur is None
            if cur is not None and prev is not None:
                if l["y0"] - prev["y1"] > 6.5:
                    new = True
                if l["x0"] > left + 10 and l["size"] <= 11.5:
                    new = True
                if (l["size"] > 12) != (prev["size"] > 12):
                    new = True
                # centered display math line (not prose) starts its own block
                if l["size"] <= 11.5 and l["x0"] > left + 28 and not re.match(r"^[•◦▪]", l["text"]):
                    new = True
            if new:
                if cur is not None:
                    paras.append(cur)
                cur = {"ys": l["y0"], "ye": l["y1"], "raw": [l["text"]], "heading": l["size"] > 12}
            else:
                cur["raw"].append(l["text"])
                cur["ye"] = max(cur["ye"], l["y1"])
            prev = l
        if cur is not None:
            paras.append(cur)
    for p in paras:
        p["text"] = dehyphen(p["raw"])

    # group contiguous margin lines into notes
    notes = []
    cur = None
    prev = None
    for l in margin:
        if cur is None or (prev is not None and l["y0"] - prev["y1"] > 7):
            if cur is not None:
                notes.append(cur)
            cur = {"ys": l["y0"], "ye": l["y1"], "raw": [l["text"]]}
        else:
            cur["raw"].append(l["text"])
            cur["ye"] = max(cur["ye"], l["y1"])
        prev = l
    if cur is not None:
        notes.append(cur)
    for n in notes:
        n["text"] = dehyphen(n["raw"])
    # attach each note to the paragraph containing its top; else nearest paragraph above/next.
    for n in notes:
        best = None
        for i, p in enumerate(paras):
            if p["ys"] - 3 <= n["ys"] <= p["ye"] + 3:
                best = i
                break
        if best is None:
            for i, p in enumerate(paras):
                if p["ys"] >= n["ys"]:
                    best = i
                    break
        if best is None and paras:
            best = len(paras) - 1
        if best is not None:
            paras[best].setdefault("notes", []).append(n)
        else:
            # note on page with no paragraph (rare): make a paragraph for it
            paras.append({"ys": n["ys"], "ye": n["ye"], "text": "", "notes": [n], "heading": False})
    return paras, notes

def extract_part(part, doc):
    code, name, first, stop = part
    paras = []
    for pno in range(first, stop):
        ps, ns = line_info(doc[pno - 1], pno)
        paras.append((pno, ps))
    out = []
    total_notes = 0
    for pno, ps in paras:
        out.append(f"\n<!-- p{pno} -->\n")
        for p in ps:
            for n in p.get("notes", []):
                total_notes += 1
            if p.get("text"):
                if p.get("heading"):
                    out.append(f"[[HEADING p{pno}]] {p['text']}\n")
                else:
                    out.append(p["text"] + "\n")
            for n in p.get("notes", []):
                out.append(f"\n::: 旁批 (原书 p{pno}, y={int(n['ys'])}–{int(n['ye'])}；必须译成紧贴此处的 !!! note，不可改成脚注/尾注)\n{n['text']}\n:::\n")
            out.append("\n")
    return "".join(out), total_notes

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(str(DOC))
    only = {x.strip() for x in args.only.split(",") if x.strip()}
    for part in PARTS:
        code, name, first, stop = part
        if only and code not in only: continue
        body, nnotes = extract_part(part, doc)
        fn = f"ch{code}.en.txt" if code.isdigit() else f"app{code}.en.txt"
        (OUT / fn).write_text(f"# {name} (原书 p{first}–{stop-1})\n" + body, encoding="utf-8")
        print(fn, len(body), "chars", nnotes, "margin notes", f"p{first}–{stop-1}")

if __name__ == "__main__":
    main()
