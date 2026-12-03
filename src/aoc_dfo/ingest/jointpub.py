"""Joint publications as anchored text segments (task 1.3 follow-on, R1.4).

First user: JP 3-60, Joint Targeting, 28 Sep 2018 (``JP-3-60-2018``), a scanned DoD FOIA release
whose text layer is OCR. Second: JP 3-30, Joint Air Operations, 25 Jul 2019 (``JP-3-30-2019``,
CSIS archived copy, Amendment 003), whose text is born digital and needs no corrections; its
title-case running headers are found by repetition (``frequent_headers``).

Pipeline: ``pdftotext -layout`` → page text → **corrections** (``corrections.yaml``, each checked
against the page image and applied only if its text is found exactly as many times as expected) →
segments → figure transcriptions added (``figures/fig-<n>.md``).

Anchors, cited as ``https://w3id.org/aoc-dfo/source/<id>#<anchor>``:

=====================  ==========================================================  ============
anchor                 what                                                        kind
=====================  ==========================================================  ============
``preface-3.a``        preface paragraph                                           paragraph
``summary-of-changes`` summary of changes                                          front-matter
``exsum-vii``          executive summary, one segment per page (printed page)      exec-summary
``ch-II``              chapter heading (with any epigraph)                         heading
``II-sec-A``           section heading inside a chapter                            heading
``II-3.b.2.a``         paragraph: chapter, then 1. / a. / (1) / (a) / 1. / a.      paragraph
``app-C``, ``C-2.a``   appendix heading and paragraphs                             heading, paragraph
``vignette-I-1``       boxed vignette                                              vignette
``fig-II-2``           figure caption                                              figure
``fig-II-2-transcribed``  figure transcribed from the image                        figure-transcription
``abbr-JIPTL``         glossary part I                                             abbreviation
``term-combat-assessment``  glossary part II                                       term
``back-1``             back-cover material after the glossary                      back-matter
=====================  ==========================================================  ============

The paragraph number is the publication's own, written with dots and without parentheses:
``II-3.b.(2)(a)`` in doctrine citation style is ``II-3.b.2.a`` here.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

import yaml

from .. import REPO_ROOT


@dataclass(frozen=True)
class Pub:
    source_id: str
    short: str            # "JP 3-60" as printed in running footers
    pdf_name: str
    url: str
    sha256: str
    vignettes: tuple[str, ...] = ()       # all-caps titles of boxed vignettes
    ocr: bool = False
    frequent_headers: bool = False        # drop edge lines repeated on many pages (title-case headers)

    @property
    def raw(self) -> Path:
        return REPO_ROOT / "corpus" / "raw" / self.source_id / self.pdf_name

    @property
    def out_dir(self) -> Path:
        return REPO_ROOT / "corpus" / "text" / self.source_id


JP_3_60_2018 = Pub(
    source_id="JP-3-60-2018",
    short="JP 3-60",
    pdf_name="21-F-0520_JP_3-60_9-28-2018.pdf",
    url=("https://www.esd.whs.mil/Portals/54/Documents/FOID/Reading%20Room/Joint_Staff/"
         "21-F-0520_JP_3-60_9-28-2018.pdf"),
    sha256="2a2fa51f1376d55d46c2f6767f40b48bfe24f3057bfe8ad038f3bf6dd81ee20e",
    vignettes=("COMBINED JOINT TASK FORCE 180", "JOINT FORCE COMMANDER-CRITICAL TARGETS"),
    ocr=True,
)
JP_3_30_2019 = Pub(
    source_id="JP-3-30-2019",
    short="JP 3-30",
    pdf_name="JointAirOperations_jp3_30.pdf",
    url="https://aerospace.csis.org/wp-content/uploads/2019/09/JointAirOperations_jp3_30.pdf",
    sha256="3e6c7becbcdb8e8bdb0ecdf5de2b6a78a21a53b92f25b8df2407ee17bc7bca2c",
    vignettes=("ODYSSEY DAWN",),
    frequent_headers=True,
)
PUBS = {p.source_id: p for p in (JP_3_60_2018, JP_3_30_2019)}


@dataclass
class Seg:
    anchor: str
    kind: str
    page: int
    text: str


# --- page text --------------------------------------------------------------------------------

def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def raw_pages(pdf: Path) -> list[str]:
    text = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(pdf), "-"],
                          capture_output=True, text=True, check=True).stdout
    pages = text.split("\f")
    if pages and not pages[-1].strip():
        pages.pop()
    return pages


@dataclass
class CorrectionLog:
    applied: list[dict] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)


def apply_corrections(pages: list[str], spec: dict) -> tuple[list[str], CorrectionLog]:
    """Apply ``rules`` (regex, every page) then ``fixes`` (literal, one page). Each entry states
    how many times it applies (default 1); a different count is a problem, so a correction can
    never silently miss or over-apply when the input changes."""
    log = CorrectionLog()
    pages = list(pages)
    for r in spec.get("rules", []):
        rx = re.compile(r["find"])
        n = 0
        for i, p in enumerate(pages):
            pages[i], k = rx.subn(r["replace"], p)
            n += k
        if n != r.get("count", 1):
            log.problems.append(f"rule {r['find']!r}: {n} matches, expected {r.get('count', 1)}")
        log.applied.append({"rule": r["find"], "count": n})
    for f in spec.get("fixes", []):
        i = f["page"] - 1
        n = pages[i].count(f["find"])
        want = f.get("count", 1)
        if n != want:
            log.problems.append(f"p{f['page']} {f['find']!r}: found {n}, expected {want}")
            continue
        pages[i] = pages[i].replace(f["find"], f["replace"])
        log.applied.append({"page": f["page"], "find": f["find"], "replace": f["replace"]})
    return pages, log


ROMAN_PAGE = re.compile(r"^[ivx]+$")
_ROMAN = (("x", 10), ("ix", 9), ("v", 5), ("iv", 4), ("i", 1))


def _unroman(s: str) -> int:
    n, i = 0, 0
    for sym, val in _ROMAN:
        while s.startswith(sym, i):
            n, i = n + val, i + len(sym)
    return n


def _roman(n: int) -> str:
    out = ""
    for sym, val in _ROMAN:
        while n >= val:
            out, n = out + sym, n - val
    return out


def frequent_edge_lines(pages: list[str], min_pages: int = 3) -> set[str]:
    """Lines that open or close at least ``min_pages`` pages: running headers such as a chapter's
    title-case name. Chapter-opening headings are all caps, so they are not caught."""
    from collections import Counter
    c: Counter = Counter()
    for page in pages:
        idx = [ln.strip() for ln in page.splitlines() if ln.strip()]
        c.update(set(idx[:2] + idx[-2:]))
    return {ln for ln, n in c.items() if n >= min_pages and not ln.isupper()}


def page_lines(page: str, short: str, extra: set[str] = frozenset()) -> tuple[list[str], str | None]:
    """Lines without running headers and footers, and the printed page label if found."""
    footer = re.compile(
        rf"^\s*(?:(?P<a>[ivx]+|(?:[IVX]+|[A-K]|GL)\s*-\s*\d[\d ]*)\s+{re.escape(short)}"
        rf"|{re.escape(short)}|(?P<b>[ivx]+|(?:[IVX]+|[A-K]|GL)\s*-\s*\d[\d ]*))\s*$")
    header = re.compile(r"^\s*(Chapter [IVX]+|Appendix [A-F]|Executive Summary|Glossary|Preface|"
                        r"Summary of Changes|Intentionally Blank|Overview|"
                        r"Component Targeting Processes|Legal Considerations in Targeting|"
                        r"Targeting Automation|Combat Assessment|References|"
                        r"Administrative Instructions|Roles and Responsibilities|"
                        r"The Joint Targeting Cycle)\s*$")
    lines = page.splitlines()
    idx = [i for i, ln in enumerate(lines) if ln.strip()]
    edge = set(idx[:2] + idx[-2:])
    label = None
    keep = []
    for i, ln in enumerate(lines):
        if i in edge:
            m = footer.match(ln)
            if m:
                label = re.sub(r"\s+", "", m.group("a") or m.group("b") or "") or label
                continue
            if header.match(ln) or ln.strip() in extra:
                continue
        keep.append(ln)
    return keep, label


# --- paragraph numbering ------------------------------------------------------------------------

LEVELS = ("num", "alpha", "pnum", "palpha", "num", "alpha")
MARKER = re.compile(r"^\s*(?:(?P<num>\d{1,2})\.|(?P<alpha>[a-z])\.|\((?P<pnum>\d{1,2})\)|"
                    r"\((?P<palpha>[a-z])\))\s+(?P<rest>\S.*)?$")


def marker(line: str) -> tuple[str, int] | None:
    m = MARKER.match(line)
    if not m or (m.group("alpha") in ("e", "i") and (m.group("rest") or "").startswith(("g.", "e."))):
        return None
    for kind in ("num", "alpha", "pnum", "palpha"):
        v = m.group(kind)
        if v is not None:
            return kind, (int(v) if v.isdigit() else ord(v) - 96)
    return None


def next_stack(stack: list[int], kind: str, v: int) -> list[int] | None:
    """The new numbering stack if (kind, v) can follow ``stack``, else None: a first child of the
    deepest level, or the next sibling at some level."""
    d = len(stack)
    if d < len(LEVELS) and LEVELS[d] == kind and v == 1:
        return stack + [1]
    for k in range(d - 1, -1, -1):
        if LEVELS[k] == kind and v == stack[k] + 1:
            return stack[:k] + [v]
    return None


def render(stack: list[int]) -> str:
    return ".".join(str(v) if LEVELS[i] in ("num", "pnum") else chr(96 + v)
                    for i, v in enumerate(stack))


def slug(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9.\-]+", "-", s).strip("-")


# --- segmenter ----------------------------------------------------------------------------------

CHAPTER = re.compile(r"^\s*CHAPTER ([IVX]+)\s*$")
APPENDIX = re.compile(r"^\s*APPENDIX ([A-K])\s*$")
SECTION = re.compile(r"^\s*SECTION ([A-Z])\.\s+(.+?)\s*$")
CAPTION = re.compile(r"^\s*Figure ([IVX]+|[A-K])-(\d+)\.\s+(.+?)\s*$")
# An abbreviation may hold single spaces ("Navy TACC", "618 AOC (TACC)"); two or more end it.
GLOSS_ABBR = re.compile(r"^([A-Z0-9][A-Za-z0-9/&\-]*(?: [A-Za-z0-9/&\-()]+)*?)\s{2,}(\S.*)$")
GLOSS_TERM = re.compile(r"^([A-Za-z][^.]{0,90})\.\s+(\S.*)$")


def _join(lines: list[str]) -> str:
    return re.sub(r"\s+", " ", " ".join(ln.strip() for ln in lines)).strip()


def figure_regions(lines: list[str]) -> dict[int, tuple[int, str, str]]:
    """Map the first line of each figure on a page to (caption line index, figure number, title).
    JP figures carry their title at the top of the box and the caption below it, so the region
    runs from the title line down to the caption."""
    out = {}
    for k, ln in enumerate(lines):
        m = CAPTION.match(ln)
        if not m or not (ln.startswith(" ") or ln.strip() == ln):
            continue
        num, title = f"{m.group(1)}-{m.group(2)}", m.group(3)
        words = [w.lower() for w in re.findall(r"[A-Za-z]+", title)[:3]]
        start = None
        for j in range(k - 1, -1, -1):
            if [w.lower() for w in re.findall(r"[A-Za-z]+", lines[j])[:len(words)]] == words:
                start = j
                break
        out[start if start is not None else k] = (k, num, title)
    return out


def segment(pages: list[str], pub: Pub) -> tuple[list[Seg], dict]:
    segs: list[Seg] = []
    notes: dict = {"rejected_markers": [], "figures_without_box_title": [], "figure_ocr_lines_dropped": {}}
    used: set[str] = set()
    cur: Seg | None = None
    buf: list[str] = []

    def unique(a: str) -> str:
        n, b = 2, a
        while b in used:
            b, n = f"{a}-{n}", n + 1
        used.add(b)
        return b

    def flush():
        nonlocal cur, buf
        if cur is not None:
            body = _join(buf)
            cur.text = f"{cur.text} {body}".strip() if cur.text else body
            if cur.text:
                segs.append(cur)
        cur, buf = None, []

    def start(anchor: str, kind: str, page: int, first: str = "", text: str = ""):
        nonlocal cur, buf
        flush()
        cur, buf = Seg(unique(anchor), kind, page, text), ([first] if first else [])

    state = "front"          # front, summary, toc, exsum, body, glossary-abbr, glossary-term, back
    ctx = "preface"
    stack: list[int] = []
    vign = 0
    back = 0
    in_vignette = False
    title_pending = False
    prev_label: str | None = None

    extra = frequent_edge_lines(pages) if pub.frequent_headers else set()
    for pno, page in enumerate(pages, start=1):
        lines, label = page_lines(page, pub.short, extra)
        if label is None and prev_label and ROMAN_PAGE.match(prev_label):
            label = _roman(_unroman(prev_label) + 1)      # footer lost in the scan
        prev_label = label
        if state == "exsum":
            start(f"exsum-{label or f'p{pno}'}", "exec-summary", pno)
        regions = figure_regions(lines) if state in ("body",) else {}
        skip_to = -1
        for i, ln in enumerate(lines):
            if i <= skip_to:
                continue
            s = ln.strip()
            # --- structure changes ---------------------------------------------------------
            if state == "front" and s == "SUMMARY OF CHANGES":
                start("summary-of-changes", "front-matter", pno, s)
                state = "summary"
                continue
            if state in ("front", "summary") and s == "TABLE OF CONTENTS":
                flush()
                state = "toc"
                continue
            if state == "toc" and s == "EXECUTIVE SUMMARY":
                state = "exsum"
                start(f"exsum-{label or f'p{pno}'}", "exec-summary", pno, s)
                continue
            if state in ("toc",):
                continue
            if (m := CHAPTER.match(ln)) or (m2 := APPENDIX.match(ln)):
                key = m.group(1) if m else m2.group(1)
                ctx, stack, in_vignette = key, [], False
                state = "body"
                start(f"ch-{key}" if m else f"app-{key}", "heading", pno, text=s)
                title_pending = True
                regions = figure_regions(lines)
                continue
            if s == "GLOSSARY" and state == "body":
                state = "glossary"
                start("glossary", "heading", pno, s)
                continue
            if state.startswith("glossary") and s.startswith("PART I—"):
                state = "glossary-abbr"
                flush()
                continue
            if state.startswith("glossary") and s.startswith("PART II—"):
                state = "glossary-term"
                flush()
                continue
            if state.startswith("glossary") and re.fullmatch(r"[A-Z][A-Z ]{12,}", s):
                state = "back"
            if state == "back":
                if back != pno:      # one segment per back-cover page
                    back = pno
                    start(f"back-p{pno}", "back-matter", pno)
                buf.append(ln)
                continue
            # --- front matter --------------------------------------------------------------
            if state == "front":
                if s == "PREFACE":
                    continue
                mk = marker(ln)
                if mk and (new := next_stack(stack, *mk)) is not None:
                    stack = new
                    start(f"preface-{render(stack)}", "paragraph", pno, s)
                elif cur is not None:
                    buf.append(ln)
                continue
            if state in ("summary", "exsum"):
                buf.append(ln)
                continue
            # --- glossary ------------------------------------------------------------------
            if state == "glossary-abbr":
                if (m := GLOSS_ABBR.match(ln)):
                    start(f"abbr-{slug(m.group(1))}", "abbreviation", pno, f"{m.group(1)} — {m.group(2)}")
                elif s and cur is not None:
                    buf.append(ln)
                continue
            if state == "glossary-term":
                if not ln.startswith(" ") and (m := GLOSS_TERM.match(ln)):
                    start(f"term-{slug(m.group(1).lower())}", "term", pno, s)
                elif s and cur is not None:
                    buf.append(ln)
                continue
            if state == "glossary":
                continue
            # --- body ----------------------------------------------------------------------
            if i in regions:
                k, num, title = regions[i]
                dropped = [x.strip() for x in lines[i:k] if x.strip()]
                if pub.ocr:
                    notes["figure_ocr_lines_dropped"][f"fig-{num}"] = len(dropped)
                if i == k:
                    notes["figures_without_box_title"].append(f"fig-{num}")
                fig = Seg(unique(f"fig-{num}"), "figure", pno, f"Figure {num}. {title}"
                          + ("" if pub.ocr else (" " + _join(lines[i:k]))).rstrip())
                segs.append(fig)   # emitted in place; the paragraph in progress continues after it
                skip_to = k
                continue
            if title_pending:
                if s:
                    cur.text = f"{cur.text} — {s}"
                    title_pending = False
                continue
            if (m := SECTION.match(ln)):
                start(f"{ctx}-sec-{m.group(1)}", "heading", pno, s)
                continue
            if s in pub.vignettes:
                vign += 1
                in_vignette = True
                start(f"vignette-{ctx}-{vign}", "vignette", pno, s)
                continue
            mk = marker(ln)
            if mk:
                new = next_stack(stack, *mk)
                if new is not None and not (in_vignette and len(ln) - len(ln.lstrip()) >= 6
                                            and mk[0] != "num"):
                    stack, in_vignette = new, False
                    start(f"{ctx}-{render(stack)}", "paragraph", pno, s)
                    continue
                notes["rejected_markers"].append(f"p{pno}: {s[:40]}")
            if in_vignette and s and len(ln) - len(ln.lstrip()) < 5:
                # back to body text after a vignette: it continues the paragraph before it
                in_vignette = False
                prev = next((x for x in reversed(segs) if x.kind == "paragraph"), None)
                if prev is not None:
                    flush()
                    segs.remove(prev)        # flush() appends it again, after the vignette
                    cur, buf = prev, [ln]
                    continue
            if cur is not None:
                buf.append(ln)
    flush()
    return segs, notes


def add_transcriptions(segs: list[Seg], fig_dir: Path) -> list[str]:
    added, out = [], []
    for s in segs:
        out.append(s)
        path = fig_dir / f"{s.anchor}.md"
        if s.kind != "figure" or not path.exists():
            continue
        lines = path.read_text(encoding="utf-8").strip().splitlines()
        title = lines[0].lstrip("# ").strip()
        if not s.text.startswith(title):
            raise ValueError(f"{path.name}: heading {title!r} is not the caption of {s.anchor}")
        out.append(Seg(f"{s.anchor}-transcribed", "figure-transcription", s.page,
                       "\n".join([title, *lines[1:]]).strip()))
        added.append(s.anchor)
    segs[:] = out
    return added


def pdftotext_version() -> str:
    out = subprocess.run(["pdftotext", "-v"], capture_output=True, text=True)
    return (out.stderr or out.stdout).splitlines()[0].strip()


def build(pub: Pub, pdf: Path | None = None, out: Path | None = None) -> dict:
    pdf = pdf or pub.raw
    out = out or pub.out_dir
    got = sha256(pdf)
    if got != pub.sha256:
        raise ValueError(f"{pdf}: SHA-256 {got} is not the pinned {pub.sha256}")
    spec_path = pub.out_dir / "corrections.yaml"
    spec = yaml.safe_load(spec_path.read_text(encoding="utf-8")) if spec_path.exists() else {}
    pages, log = apply_corrections(raw_pages(pdf), spec)
    if log.problems:
        raise ValueError("corrections do not apply cleanly:\n  " + "\n  ".join(log.problems))
    segs, notes = segment(pages, pub)
    notes["figures_transcribed"] = add_transcriptions(segs, pub.out_dir / "figures")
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
        "extractor": f"{pdftotext_version()} -layout"
                     + (" (the PDF's own OCR text layer)" if pub.ocr else ""),
        "built": date.today().isoformat(),
        "corrections_applied": len(log.applied),
        "counts": dict(sorted(counts.items())),
        **notes,
    }
    (out / "MANIFEST.yaml").write_text(yaml.safe_dump(manifest, sort_keys=False, allow_unicode=True),
                                       encoding="utf-8")
    manifest["source_id"] = pub.source_id
    return manifest
