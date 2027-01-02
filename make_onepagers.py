#!/usr/bin/env python3
"""Render the cw-lean v0.2.0 one-pagers (ReportLab, US Letter), then the 300 DPI PNGs.

    python3 make_onepagers.py

Writes, in the repository root:
    cw-lean-one-pager-v0.2.0.pdf / .png
    cw-lean-cdps-one-pager-v0.2.0.pdf / .png

Every number on these pages comes from the committed record (README.md,
RESULTS.md, docs/647-search.md) or from a direct count over the word lists
embedded in CWLean/Data/*.lean. The one external figure, the 59 even-overlap
pairs in D. Doering's 646H, is quoted from the README of
github.com/HeywoodGeblomi/a32-12-15-641, which compared against a local copy
of Doering's file. The PNG step needs pdftoppm (poppler-utils) and stamps 300 DPI.
"""
import shutil
import subprocess
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont("DejaVu", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
from reportlab.lib import colors

ROOT = Path(__file__).resolve().parent
W, H = letter
LM, RM = 46, W - 46

INK = colors.HexColor("#111111")
MUT = colors.HexColor("#555555")
ACC = colors.HexColor("#0b3d91")
BAD = colors.HexColor("#d7263d")
GOOD = colors.HexColor("#1b7f3b")
BAND = colors.HexColor("#fdecef")
HEADBG = colors.HexColor("#e8eef8")
LINE = colors.HexColor("#bbbbbb")


class Page:
    def __init__(self, out, title):
        self.c = canvas.Canvas(str(out), pagesize=letter)
        self.c.setTitle(title)
        self.c.setAuthor("Heywood Geblomi")
        self.y = H - 44

    def header(self, kicker, title, subtitle, byline):
        c = self.c
        y = self.y
        c.setFillColor(MUT); c.setFont("DejaVu-Bold", 8)
        c.drawString(LM, y, kicker)
        y -= 26
        c.setFillColor(INK); c.setFont("DejaVu-Bold", 22)
        c.drawString(LM, y, title)
        y -= 17
        c.setFillColor(ACC); c.setFont("DejaVu-Bold", 11.5)
        c.drawString(LM, y, subtitle)
        y -= 14
        c.setFillColor(MUT); c.setFont("DejaVu", 9)
        c.drawString(LM, y, byline)
        y -= 10
        c.setStrokeColor(INK); c.setLineWidth(1); c.line(LM, y, RM, y)
        self.y = y

    def para(self, text, size=9, leading=11.6, font="DejaVu", color=INK, indent=0):
        c = self.c
        y = self.y
        c.setFont(font, size); c.setFillColor(color)
        line = ""
        for w in text.split():
            t = (line + " " + w).strip()
            if c.stringWidth(t, font, size) > RM - LM - indent:
                c.drawString(LM + indent, y, line); y -= leading; line = w
            else:
                line = t
        if line:
            c.drawString(LM + indent, y, line); y -= leading
        self.y = y
        return y

    def head(self, text):
        c = self.c
        y = self.y - 8
        c.setFillColor(ACC); c.setFont("DejaVu-Bold", 11)
        c.drawString(LM, y, text)
        self.y = y - 14

    def table(self, cols, hdr, rows, rh=15, size=8.5, highlight=None, colorize=None):
        """rows: list of tuples. highlight(row)→bool shades a row. colorize(row, i, val)→color or None."""
        c = self.c
        y = self.y
        top = y + 4
        c.setFillColor(HEADBG); c.rect(LM, y - 4, RM - LM, rh, stroke=0, fill=1)
        c.setFillColor(INK); c.setFont("DejaVu-Bold", size)
        for x, h in zip(cols, hdr):
            c.drawString(x + 3, y, h)
        y -= rh
        for r in rows:
            hl = bool(highlight and highlight(r))
            if hl:
                c.setFillColor(BAND); c.rect(LM, y - 4, RM - LM, rh, stroke=0, fill=1)
            for i, (x, val) in enumerate(zip(cols, r)):
                col = colorize(r, i, val) if colorize else None
                c.setFillColor(col or INK)
                c.setFont("DejaVu-Bold" if (hl or col) else "DejaVu", size)
                c.drawString(x + 3, y, val)
            c.setStrokeColor(LINE); c.setLineWidth(0.4); c.line(LM, y - 4, RM, y - 4)
            y -= rh
        c.setStrokeColor(LINE); c.line(LM, top, RM, top)
        self.y = y

    def code(self, lines):
        c = self.c
        for ln in lines:
            c.setFillColor(INK); c.setFont("Courier", 8.5)
            c.drawString(LM, self.y, ln)
            self.y -= 11

    def footer(self, left, right):
        c = self.c
        y = self.y - 5
        c.setStrokeColor(LINE); c.line(LM, y, RM, y)
        y -= 11
        c.setFillColor(MUT); c.setFont("DejaVu", 7.5)
        c.drawString(LM, y, left)
        c.drawRightString(RM, y, right)
        self.y = y

    def save(self):
        print(self.c._filename, "bottom y =", round(self.y, 1))
        self.c.showPage(); self.c.save()



def stat_cards(p, items, h=64):
    c = p.c
    y = p.y
    gap = 10
    w = (RM - LM - gap * (len(items) - 1)) / len(items)
    for k, (big, l1, l2, col) in enumerate(items):
        x = LM + k * (w + gap)
        c.setFillColor(colors.HexColor("#f3f6fb")); c.rect(x, y - h, w, h, stroke=0, fill=1)
        c.setFillColor(col); c.rect(x, y - h, 4, h, stroke=0, fill=1)
        c.setFont("DejaVu-Bold", 24); c.drawString(x + 14, y - 28, big)
        c.setFillColor(INK); c.setFont("DejaVu", 8.2)
        c.drawString(x + 14, y - 42, l1)
        c.drawString(x + 14, y - 53, l2)
    p.y = y - h - 12


def main_page():
    out = ROOT / "cw-lean-one-pager-v0.2.0.pdf"
    p = Page(out, "cw-lean v0.2.0: kernel-checked certificates for A(32,12,15) ≥ 646")
    p.header(
        "CDPS EDITION  /  CW-LEAN  /  v0.2.0  /  LEAN 4 KERNEL CERTIFICATES",
        "CW-LEAN: FIVE KERNEL CERTIFICATES AT 646",
        "Kernel-checked in Lean 4. A tie with Brouwer's table, not a new record.",
        "Heywood Geblomi  |  January 1, 2027  |  v0.2.0  |  Lean 4.35.0, core only",
    )
    p.y -= 16
    stat_cards(p, [
        ("646", "words per code, length 32,", "weight 15, distance ≥ 12", ACC),
        ("5", "codes certified in the kernel", "(decide +kernel, no native_decide)", ACC),
        ("TIE", "Brouwer's table lists 646", "(D. Doering): not a new record", BAD),
    ])
    p.para("cw-lean is a Lean 4 checker for constant-weight binary codes, with kernel-checked certificates that a "
           "listed set of words is a valid code. Each of the five codes here proves AtLeast 32 12 15 646, the "
           "statement A(32,12,15) ≥ 646. The word lists live in github.com/HeywoodGeblomi/a32-12-15-641. "
           "There are no sorries, and no Mathlib or Batteries.")

    p.head("What is proved")
    p.para("CWLean/Spec.lean defines weight, Hamming distance dist, IsCWCode n d w L (every word below 2^n, weight w, "
           "pairwise distinct, any two at distance at least d) and AtLeast n d w m (some valid code has exactly m words). "
           "CWLean/Checker.lean gives a Boolean checker checkCW and the soundness theorem "
           "checkCW_sound : checkCW n d w L = true → IsCWCode n d w L. Each certificate splits the 208,335 pairs into "
           "one theorem per row, proved by decide +kernel, and chains the rows in Main.lean.", size=8.5, leading=10.8)
    p.y -= 2
    cols = [LM, LM + 150, LM + 330, LM + 440]
    rows = [
        ("best646", "CW.K.best646.atLeast", "A(32,12,15) ≥ 646", "about 265 s"),
        ("ktl5k3_7", "CW.K.c646_ktl5k3_7.atLeast", "A(32,12,15) ≥ 646", "276 s"),
        ("r2l5k3_9", "CW.K.c646_r2l5k3_9.atLeast", "A(32,12,15) ≥ 646", "279 s"),
        ("r2l5k3_10", "CW.K.c646_r2l5k3_10.atLeast", "A(32,12,15) ≥ 646", "254 s"),
        ("r2l5k3_11", "CW.K.c646_r2l5k3_11.atLeast", "A(32,12,15) ≥ 646", "344 s"),
        ("bch31_14_510", "CW.K.bch31_14_510.atLeast", "A(31,12,14) ≥ 510", "37.8 s (8 jobs)"),
    ]
    p.table(cols, ["code", "kernel theorem", "statement", "build time (RESULTS.md)"], rows, size=8.2)
    p.y -= 10
    p.para("The 510-word entry matches the lower bound Brouwer's table credits to [CXY] and claims nothing beyond it.",
           size=8.5, leading=10.8)

    p.head("Axioms and what counts")
    p.para("#print axioms on all six CW.K.*.atLeast theorems shows only [propext, Quot.sound]. CI rebuilds the default "
           "target and all six certificates and checks this on every push. An independent "
           "leanchecker --fresh replay of the best646 certificate exited 0 in 251 s. The optional native_decide fast "
           "path (CWLean/Records.lean) adds a native_decide axiom, trusts the compiler, and does not count as a "
           "certificate; it is outside the default build.", size=8.5, leading=10.8)

    p.head("The checker rejects bad lists")
    p.para("CWLean/NegativeTests.lean, kernel-checked: a duplicate word, a weight-16 word, a pair at distance 10, and a "
           "word at least 2^32 whose low 32 bits have weight 15 are all rejected, as short lists and as best646 mutants.",
           size=8.5, leading=10.8)

    p.head("The 647 search: closed, negative")
    p.para("Searches for a 647-word code ran on 2026-12-06 and 2026-12-07 and kept stalling at 646 with exactly one "
           "conflicting pair left. No 647 was found. Nothing in that note bounds the true value of A(32,12,15) "
           "(docs/647-search.md).", size=8.5, leading=10.8)

    p.head("What is new, and what is not")
    p.para("The bound is not new: 646 ties the table. What is new is that these codes are inequivalent to Doering's. "
           "In each of the five lists embedded in CWLean/Data, every pair of words meets in an odd number of positions, "
           "so there are 0 even-overlap pairs. The README of a32-12-15-641 reports 59 even-overlap pairs in Doering's "
           "646H, and pairwise intersection sizes are unchanged by permuting coordinates. That comparison is not a "
           "Lean theorem in this repository. See the CDPS one-pager.", size=8.5, leading=10.8)

    p.head("Reproduce")
    p.code(["lake build", "bash scripts/build_kernel.sh CWKernel/Best646 CWKernel.Best646",
            "lake env lean scripts/print_kernel_axioms.lean"])
    p.footer("README.md  |  RESULTS.md  |  docs/647-search.md  |  github.com/HeywoodGeblomi/cw-lean", "MIT License")
    p.save()
    return out


def cdps_page():
    out = ROOT / "cw-lean-cdps-one-pager-v0.2.0.pdf"
    p = Page(out, "cw-lean v0.2.0 CDPS: the certificate ties the table; the novelty is inequivalence")
    p.header(
        "CDPS EDITION  /  CW-LEAN  /  v0.2.0  /  CLAIM VS DECLARATION",
        "646 TIES THE TABLE",
        "Valid codes, kernel-checked. Not a record. The novelty is inequivalence to Doering.",
        "Heywood Geblomi  |  January 1, 2027  |  v0.2.0  |  CDPS one-pager",
    )
    p.y -= 16
    stat_cards(p, [
        ("TIE", "A(32,12,15) ≥ 646 matches", "Brouwer's table (D. Doering)", BAD),
        ("0", "even-overlap pairs in each of", "the five certified 646 codes", GOOD),
        ("59", "even-overlap pairs in Doering's", "646H (per a32-12-15-641 README)", ACC),
    ])
    p.para("Read quickly, \"five kernel-checked proofs of A(32,12,15) ≥ 646\" sounds like a record. It is not. "
           "The README says so directly: this is a \"best found\" result that ties the entry in Brouwer's table "
           "(D. Doering, 646) and is not a new record. The checks pass, the axioms are clean, and the declaration "
           "AtLeast 32 12 15 646 is exactly what it says: a lower bound of 646. What the declaration does not say, "
           "and what a headline could wrongly add, is \"new\" or \"better\".")

    p.head("What the kernel certifies, and what it does not")
    cols = [LM, LM + 300, LM + 420]
    rows = [
        ("Each of the five lists is a valid (32, 12, 15) code of 646 words", "yes, kernel", "CWKernel/*/Main.lean"),
        ("Axioms of each atLeast theorem: [propext, Quot.sound] only", "yes", "scripts/print_kernel_axioms.lean"),
        ("646 is larger than the table entry", "no: it ties 646", "README.md"),
        ("A 647-word code exists or does not exist", "not addressed", "docs/647-search.md"),
        ("These codes are inequivalent to Doering's code", "not formalized here", "see below"),
    ]
    p.table(cols, ["statement", "status", "record"], rows, size=8.2,
            colorize=lambda r, i, v: GOOD if v.startswith("yes") else (BAD if v.startswith("no") else None))

    p.head("Where the genuine novelty is: inequivalence to Doering's code")
    p.para("The word lists embedded in CWLean/Data were counted directly for this page. In each of the five 646 codes, "
           "every pair of words meets in an odd number of positions (3, 5, 7 or 9), so there are 0 even-overlap pairs. "
           "The README of github.com/HeywoodGeblomi/a32-12-15-641 reports that Doering's file a32.12.15.646H has 59 pairs "
           "that meet in an even number of positions (4, 6 or 8). The multiset of pairwise intersection sizes does not "
           "change when coordinates are permuted, so none of these codes is equivalent to Doering's under any "
           "relabelling of the 32 coordinates.", size=8.5, leading=10.8)
    p.y -= 2
    cols2 = [LM, LM + 170, LM + 300, LM + 420]
    rows2 = [
        ("best646", "0", "3, 5, 7, 9", "646"),
        ("ktl5k3_7", "0", "3, 5, 7, 9", "646"),
        ("r2l5k3_9", "0", "3, 5, 7, 9", "646"),
        ("r2l5k3_10", "0", "3, 5, 7, 9", "646"),
        ("r2l5k3_11", "0", "3, 5, 7, 9", "646"),
        ("Doering 646H (reported)", "59", "includes 4, 6, 8", "646"),
    ]
    p.table(cols2, ["code", "even-overlap pairs", "overlap sizes", "words"], rows2, size=8.2,
            highlight=lambda r: r[0].startswith("Doering"))

    p.head("The tension, stated plainly")
    p.para("The Lean certificates settle validity, and they settle it well. They say nothing about whether the bound is "
           "new, and nothing about equivalence. The tie is a fact about the published table, and the inequivalence is a "
           "separate comparison against Doering's file. Neither is a theorem in this repository. A reader who takes "
           "\"kernel-checked\" to mean \"record\" has moved from the declaration to a claim it does not make.",
           size=8.5, leading=10.8)

    p.head("Honest scope")
    p.para("The even-overlap counts for the five codes are a direct count over the embedded lists, not a Lean proof. "
           "The 59 figure for Doering's code is quoted from the a32-12-15-641 README, which compared against a local "
           "copy of Doering's file that is not redistributed. Inequivalence is under coordinate permutation only. "
           "The certificates tie the known lower bound; they do not improve it.", size=8.5, leading=10.8)
    p.footer("README.md  |  docs/647-search.md  |  a32-12-15-641 README  |  github.com/HeywoodGeblomi/cw-lean", "MIT License")
    p.save()
    return out


def to_png(pdf):
    if not shutil.which("pdftoppm"):
        raise SystemExit("pdftoppm (poppler-utils) is required for the 300 DPI PNG")
    stem = pdf.parent / pdf.name[:-len(".pdf")]
    subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile", str(pdf), str(stem)], check=True)
    png = pdf.parent / (stem.name + ".png")
    try:
        from PIL import Image
        im = Image.open(png)
        im.save(png, dpi=(300, 300))
    except ImportError:
        pass
    print("wrote", png)


if __name__ == "__main__":
    for pdf in (main_page(), cdps_page()):
        to_png(pdf)
