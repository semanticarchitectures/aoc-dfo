"""Message elements (tasks 4.1 to 4.5; requirement 5; Amendment 009).

Canonical vocabulary (4.1): NIEM 6.0 ``mo`` and ``usmtf`` in ``catalog/canonical/niem/``. A
canonical element's stable ID is its NIEM qualified name; its provenance is
``…/source/NIEM-6.0#<qname>``. MIM is not ingested (its site is unreachable; Amendment 002 B5).

Pipeline (4.3, R5.4): ``catalog/elements/extracted.csv`` holds the elements an extraction agent found
in the corpus, each with a quote, the anchor it came from, and a NIEM mapping (exact, close, partial)
or ``none``. This module checks every row against the corpus (the quote must occur in the cited
segment, the canonical qualified name must exist in NIEM) and generates:

* ``catalog/elements/elements.csv`` (4.2): one row per element, plus one placeholder per message type
  whose structure is defined in a non-public standard (4.5: ``tier 2-unavailable``, no definition);
* ``catalog/elements/gaps.csv``: the gap register entries, ``no-canonical-equivalent`` (R5.3) and
  ``structure-unavailable`` (R5.5).

Cardinality within a message is not public for any catalogued message type, so it is ``unknown``.

Each element also has its MR-2 category (designative, descriptive or prescriptive, by the field's
function) and what it is about (MR-3): a domain class, or for a reference field (a designative field
that identifies a product, such as the ATO number) the doctrinal product it refers to (Amendment 010).
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path

from . import REPO_ROOT, corpus
from .messages import load as load_messages
from .provenance import SOURCE_BASE

CATALOG = REPO_ROOT / "catalog" / "elements"
NIEM_PROPERTIES = REPO_ROOT / "catalog" / "canonical" / "niem" / "properties.csv"
MATCHES = ("exact", "close", "partial", "none")
CATEGORIES = ("designative", "descriptive", "prescriptive")
ELEMENT_COLUMNS = ["element_id", "message_type", "segment", "name", "category", "about", "datatype",
                   "cardinality", "definition_ref", "canonical", "match", "tier", "gap_status",
                   "citation", "notes"]
GAP_COLUMNS = ["element_id", "message_type", "gap", "detail"]


@dataclass(frozen=True)
class Extracted:
    message_type: str
    segment: str
    name: str
    quote: str
    citation: str
    canonical: str
    match: str
    category: str
    about: str
    notes: str


def load_extracted(catalog: Path = CATALOG) -> list[Extracted]:
    with (catalog / "extracted.csv").open(encoding="utf-8", newline="") as f:
        return [Extracted(**r) for r in csv.DictReader(f)]


def niem_properties() -> dict[str, dict]:
    with NIEM_PROPERTIES.open(encoding="utf-8", newline="") as f:
        return {r["qname"]: r for r in csv.DictReader(f)}


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def check(rows: list[Extracted], message_ids: set[str], niem: dict[str, dict],
          product_ids: set[str] = frozenset()) -> list[str]:
    """Every row names a catalogued message type, cites one resolvable anchor whose text contains the
    quote, maps to an existing NIEM element (or ``none`` with no canonical), has an MR-2 category, and
    is about a domain class or, if a designative reference field, a doctrinal product (MR-3)."""
    from .domain import ABOUT

    problems = []
    seen = set()
    for n, r in enumerate(rows, start=2):
        where = f"extracted.csv:{n} {r.name}"
        eid = f"{r.message_type}/{slug(r.name)}"
        if eid in seen:
            problems.append(f"{where}: duplicate element {eid}")
        seen.add(eid)
        if r.message_type not in message_ids:
            problems.append(f"{where}: {r.message_type} is not a catalogued message type")
        if r.match not in MATCHES:
            problems.append(f"{where}: unknown match {r.match!r}")
        if (r.match == "none") != (not r.canonical):
            problems.append(f"{where}: match 'none' if and only if no canonical element")
        if r.canonical and r.canonical not in niem:
            problems.append(f"{where}: {r.canonical} is not a NIEM element")
        if r.category not in CATEGORIES:
            problems.append(f"{where}: unknown MR-2 category {r.category!r}")
        product = r.about.removeprefix("dfo:") if r.about.startswith("dfo:") else None
        if r.about not in ABOUT and product not in product_ids:
            problems.append(f"{where}: about {r.about!r} is neither a domain class nor a product")
        elif product in product_ids and r.category != "designative":
            problems.append(f"{where}: only a designative reference field may be about a product (MR-3)")
        if not r.citation.startswith(SOURCE_BASE) or "#" not in r.citation:
            problems.append(f"{where}: citation is not <{SOURCE_BASE}<id>#<anchor>>")
            continue
        sid, anchor = r.citation[len(SOURCE_BASE):].split("#", 1)
        try:
            text = corpus.resolve(sid, anchor).text
        except KeyError:
            problems.append(f"{where}: no anchor {anchor!r} in {sid}")
            continue
        if r.quote.lower() not in " ".join(text.split()).lower():
            problems.append(f"{where}: quote {r.quote!r} not found in {sid}#{anchor}")
    return problems


def build(catalog: Path = CATALOG) -> tuple[list[dict], list[dict]]:
    from .doctrine import load_products

    rows, messages, niem = load_extracted(catalog), load_messages(), niem_properties()
    problems = check(rows, {m.id for m in messages}, niem, {p.id for p in load_products()})
    if problems:
        raise ValueError("element extraction:\n  " + "\n  ".join(problems))
    elements, gaps = [], []
    for r in rows:
        eid = f"{r.message_type}/{slug(r.name)}"
        prop = niem.get(r.canonical)
        elements.append({
            "element_id": eid, "message_type": r.message_type, "segment": r.segment, "name": r.name,
            "category": r.category, "about": r.about,
            "datatype": prop["type"] if prop else "", "cardinality": "unknown",
            "definition_ref": SOURCE_BASE + "NIEM-6.0#" + r.canonical if prop else "",
            "canonical": r.canonical, "match": r.match, "tier": "1a",
            "gap_status": "no-canonical-equivalent" if r.match == "none" else "mapped",
            "citation": r.citation, "notes": r.notes})
        if r.match == "none":
            gaps.append({"element_id": eid, "message_type": r.message_type, "gap": "no-canonical-equivalent",
                         "detail": r.notes or "No NIEM 6.0 element with this meaning."})
    for m in messages:
        if m.standard == "Unstructured":
            continue
        eid = f"{m.id}/message-set-structure"
        basis = (f"defined in the {m.standard} standard, which is not public" if m.standard
                 else "defined in a standard that no ingested public source names")
        elements.append({
            "element_id": eid, "message_type": m.id, "segment": "", "name": "message set structure",
            "category": "", "about": "", "datatype": "", "cardinality": "unknown", "definition_ref": "", "canonical": "", "match": "",
            "tier": "2-unavailable", "gap_status": "placeholder", "citation": m.citation.split()[0],
            "notes": f"Fields, their order and cardinality are {basis}. No definition is invented (R5.5)."})
        gaps.append({"element_id": eid, "message_type": m.id, "gap": "structure-unavailable",
                     "detail": f"Message set structure {basis}."})
    return elements, gaps


def _csv(rows: list[dict], columns: list[str]) -> str:
    import io

    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=columns, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def rendered(catalog: Path = CATALOG) -> dict[Path, str]:
    elements, gaps = build(catalog)
    return {catalog / "elements.csv": _csv(elements, ELEMENT_COLUMNS),
            catalog / "gaps.csv": _csv(gaps, GAP_COLUMNS)}


def write(catalog: Path = CATALOG) -> list[Path]:
    out = rendered(catalog)
    for path, text in out.items():
        path.write_text(text, encoding="utf-8")
    return list(out)
