"""Air Force Doctrine Publications (AFDPs) as anchored text segments (R1.4).

AFDPs have no paragraph numbers: chapters ("CHAPTER 3: COMMAND AND CONTROL SYSTEMS"), all-caps
section headings, then plain paragraphs and bullets. So anchors come from the headings, and a
paragraph's anchor is its position in its section:

====================================  ============================================  ==============
anchor                                what                                          kind
====================================  ============================================  ==============
``front-p3``                          cover, foreword and other front matter, by    front-matter
                                      PDF page (table of contents skipped)
``ch3``, ``appA``, ``refs``           chapter, appendix, references heading         heading
``ch3-aoc-organization``              section heading                               heading
``ch3-aoc-organization-p2``           2nd paragraph or bullet in that section       paragraph,
                                                                                    bullet
``fn-13``                             footnote 13                                   footnote
====================================  ============================================  ==============

Text comes from ``pdftotext -bbox-layout``, whose blocks are the publication's paragraphs. Running
headers and page numbers are dropped. A paragraph split across a page break is rejoined. Images
are not read; a figure is transcribed only when a task needs it.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import yaml

from .. import REPO_ROOT


@dataclass(frozen=True)
class Pub:
    source_id: str
    pdf_name: str
    url: str
    sha256: str
    running_header: str

    @property
    def raw(self) -> Path:
        return REPO_ROOT / "corpus" / "raw" / self.source_id / self.pdf_name

    @property
    def out_dir(self) -> Path:
        return REPO_ROOT / "corpus" / "text" / self.source_id


DOC = "https://www.doctrine.af.mil/Portals/61/documents/"
PUBS = {p.source_id: p for p in (
    Pub("AFDP-3-0.1", "AFDP3-0.1CommandandControl.pdf", DOC + "AFDP_3-0_1/AFDP3-0.1CommandandControl.pdf",
        "82c18a5816c4a343f238076bc7de7fd808ab4e069a3d4ff5003b3877663e496f",
        "Air Force Doctrine Publication 3-0.1, Command and Control"),
    Pub("AFDP-3-60", "3-60-AFDP-TARGETING.pdf", DOC + "AFDP_3-60/3-60-AFDP-TARGETING.pdf",
        "115657093e6822440dec65212bbdffff8cc0c7cc22b6872aa11184110d0822d4",
        "Air Force Doctrine Publication 3-60, Targeting"),
    Pub("AFDP-3-52", "3-52-AFDP-AIRSPACE-CONTROL.pdf", DOC + "AFDP_3-52/3-52-AFDP-AIRSPACE-CONTROL.pdf",
        "5560c44df8c3cbd8d16123f25e0b2d34fc140c77834de4689efaea33fefc3eea",
        "Air Force Doctrine Publication 3-52, Airspace Control"),
    Pub("AFDP-3-03", "3-03-AFDP-COUNTERLAND.pdf", DOC + "AFDP_3-03/3-03-AFDP-COUNTERLAND.pdf",
        "4d9b51920819f05159658cbdac140a5310defae4c9fae721fac5f6a03063b183",
        "Air Force Doctrine Publication 3-03, Counterland Operations"),
)}


@dataclass
class Seg:
    anchor: str
    kind: str
    page: int
    text: str


@dataclass(frozen=True)
class Block:
    page: int
    x: float
    y: float
    lines: int
    text: str
    size: float        # median word height: footnotes are set smaller than body text


BLOCK = re.compile(r'<block xMin="([\d.]+)" yMin="([\d.]+)" xMax="[\d.]+" yMax="[\d.]+">(.*?)</block>', re.S)
LINE = re.compile(r"<line .*?</line>", re.S)
WORD = re.compile(r">([^<]*)</word>")
WORD_BOX = re.compile(r'<word xMin="[\d.]+" yMin="([\d.]+)" xMax="[\d.]+" yMax="([\d.]+)">')
PAGE = re.compile(r'<page width="[\d.]+" height="([\d.]+)">(.*?)</page>', re.S)
TOP = re.compile(r"^(CHAPTER (\d+)|APPENDIX ([A-Z])): (.+)$")
BULLET = re.compile(r"^[•▪●]\s*")
END = (".", ":", "?", "!", "”", '"', ";")
FN_SPLIT = re.compile(r"(?<=[.)”])\s+(?=\d{1,3} [A-Z“])")
LEADER = re.compile(r"\.{6,}|…{2,}")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def blocks(pdf: Path) -> tuple[list[Block], list[float]]:
    out = subprocess.run(["pdftotext", "-bbox-layout", "-enc", "UTF-8", str(pdf), "-"],
                         capture_output=True, text=True, check=True).stdout
    result, heights = [], []
    for pno, (h, body) in enumerate(PAGE.findall(out), start=1):
        heights.append(float(h))
        # reading order: top to bottom, then left to right (AFDPs are set in one column; a footnote
        # number set apart from its text sits on the same line, to its left)
        found = sorted(BLOCK.findall(body),
                       key=lambda b: (round(float(b[1]) / 3), round(float(b[0])), b[2].count("<word")))
        for x, y, inner in found:
            lines = LINE.findall(inner)
            text = " ".join(" ".join(html.unescape(w) for w in WORD.findall(ln)) for ln in lines)
            text = re.sub(r"\s+", " ", text).strip()
            sizes = sorted(float(b) - float(a) for a, b in WORD_BOX.findall(inner))
            if text:
                result.append(Block(pno, float(x), float(y), len(lines), text,
                                    sizes[len(sizes) // 2] if sizes else 0.0))
    return result, heights


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def is_heading(b: Block) -> bool:
    letters = re.sub(r"[^A-Za-z]", "", b.text)
    return (b.lines <= 2 and len(letters) >= 4 and letters.isupper()
            and not b.text.rstrip().endswith((".", ","))) and not BULLET.match(b.text)


def segment(blks: list[Block], heights: list[float], pub: Pub) -> tuple[list[Seg], dict]:
    segs: list[Seg] = []
    notes: dict = {"footnotes": 0, "rejoined": 0}
    used: set[str] = set()

    def unique(a: str) -> str:
        n, b = 2, a
        while b in used:
            b, n = f"{a}-{n}", n + 1
        used.add(b)
        return b

    state = "front"
    ctx = section = ""
    para = 0
    fn_seen: list[int] = []
    pending_fn: tuple[int, int] | None = None

    def _figure_text(page: int, text: str) -> None:
        key = f"{section or 'front'}-figure-text-p{page}"
        ft = next((s for s in segs if s.anchor == key), None)
        if ft is None:
            used.add(key)
            segs.append(Seg(key, "figure-text", page, text))
        else:
            ft.text += " | " + text
    sizes = sorted(round(b.size, 1) for b in blks if b.lines >= 3)
    body_size = max(set(sizes), key=sizes.count) if sizes else 0.0
    front: dict[int, list[str]] = {}

    for b in blks:
        h = heights[b.page - 1]
        # running headers and page numbers
        if b.text.startswith(pub.running_header) or b.text == pub.running_header:
            continue
        if b.y > h - 80 and b.x > 200 and re.fullmatch(r"[ivxlc]+|\d+", b.text):   # centred page number
            continue
        # footnotes: set smaller than body text, in the lower part of a page; each starts with its
        # number, and one block may hold several
        nxt = (fn_seen[-1] + 1) if fn_seen else 1
        small = b.size < body_size * 0.9 and b.y > h * 0.35
        numbered = re.match(rf"{nxt} \S", b.text) and b.y > h * 0.35
        if small or numbered or (pending_fn and b.page == pending_fn[1]):
            for piece in FN_SPLIT.split(b.text):
                if re.fullmatch(r"\d{1,3}", piece) and int(piece) > (fn_seen[-1] if fn_seen else 0):
                    pending_fn = (int(piece), b.page)      # the number set apart from its text
                    continue
                m = re.match(r"(\d{1,3}) (\S.*)$", piece)
                if pending_fn and not m:
                    m = re.match(r"(\d+) (.*)$", f"{pending_fn[0]} {piece}", re.S)
                pending_fn = None
                if m and (not fn_seen or int(m.group(1)) > fn_seen[-1]):
                    fn_seen.append(int(m.group(1)))
                    segs.append(Seg(unique(f"fn-{m.group(1)}"), "footnote", b.page, m.group(2)))
                    notes["footnotes"] += 1
                elif fn_seen and segs and segs[-1].kind == "footnote" and segs[-1].page == b.page:
                    segs[-1].text += " " + piece
                else:
                    _figure_text(b.page, piece)
            continue
        m_top = TOP.match(b.text)
        if state == "front":
            if m_top and m_top.group(2) == "1" and not LEADER.search(b.text):
                state = "body"
            else:
                if not LEADER.search(b.text) and b.text != "Table of Contents":
                    front.setdefault(b.page, []).append(b.text)
                continue
        if m_top or b.text == "REFERENCES":
            if m_top:
                ctx = f"ch{m_top.group(2)}" if m_top.group(2) else f"app{m_top.group(3)}"
            else:
                ctx = "refs"
            section, para = ctx, 0
            segs.append(Seg(unique(ctx), "heading", b.page, b.text))
            continue
        if is_heading(b):
            title = re.sub(r"\s*\d+$", "", b.text)          # trailing footnote reference
            section, para = unique(f"{ctx}-{slug(title)}"), 0
            segs.append(Seg(section, "heading", b.page, title))
            continue
        # a paragraph broken by a page break, a column or a wrapped bullet: rejoin it when the last
        # paragraph did not end a sentence and this block does not start a new one
        open_para = next((s for s in reversed(segs[-8:]) if s.kind in ("paragraph", "bullet")
                          and not s.text.rstrip().endswith(END)), None)
        starts_mid = b.text[:1].islower() or b.text[:1].isdigit() or b.text[:1] in "(,;"
        closes = len(b.text.split()) <= 6 and b.text.rstrip().endswith(END)
        if open_para is not None and not BULLET.match(b.text) and (starts_mid or closes):
            open_para.text += " " + b.text
            notes["rejoined"] += 1
            continue
        # short labels from figures drawn as text ("ROZ", "See & Avoid"): kept per page, not
        # numbered as paragraphs
        if len(b.text.split()) <= 4 and not b.text.rstrip().endswith(END) and not BULLET.match(b.text):
            _figure_text(b.page, b.text)
            continue
        para += 1
        bullet = BULLET.match(b.text)
        segs.append(Seg(unique(f"{section}-p{para}"), "bullet" if bullet else "paragraph", b.page,
                        ("• " + b.text[bullet.end():]) if bullet else b.text))
    if fn_seen:
        notes["footnote_numbers_missing"] = sorted(set(range(1, fn_seen[-1] + 1)) - set(fn_seen))
    out = [Seg(f"front-p{p}", "front-matter", p, " ".join(t)) for p, t in sorted(front.items())]
    return out + segs, notes


def pdftotext_version() -> str:
    out = subprocess.run(["pdftotext", "-v"], capture_output=True, text=True)
    return (out.stderr or out.stdout).splitlines()[0].strip()


def build(pub: Pub, pdf: Path | None = None, out: Path | None = None) -> dict:
    pdf = pdf or pub.raw
    out = out or pub.out_dir
    got = sha256(pdf)
    if got != pub.sha256:
        raise ValueError(f"{pdf}: SHA-256 {got} is not the pinned {pub.sha256}")
    segs, notes = segment(*blocks(pdf), pub)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "segments.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for s in segs:
            f.write(json.dumps(asdict(s), ensure_ascii=False, sort_keys=True) + "\n")
    counts: dict[str, int] = {}
    for s in segs:
        counts[s.kind] = counts.get(s.kind, 0) + 1
    manifest = {
        "source_id": pub.source_id,
        "url": pub.url,
        "sha256": got,
        "extractor": f"{pdftotext_version()} -bbox-layout",
        "built": date.today().isoformat(),
        "counts": dict(sorted(counts.items())),
        **notes,
    }
    (out / "MANIFEST.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True),
                                       encoding="utf-8")
    return manifest
