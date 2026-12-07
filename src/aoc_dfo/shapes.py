"""Message shapes (tasks 6.1 to 6.3; R8; design §5; Amendment 011).

``shapes/messages.ttl`` is generated from the message catalog, the element catalog and the NIEM facets
of the datatypes those elements name. It is never hand-edited (R8.5, D-5).

Instance pattern (Amendment 011 C1). A message instance is typed with its content class
(``dfo:<Id>``), names its standard with ``dfo:conformsToStandard``, and links its fields with
``dfo:hasField`` (or ``dfo:hasSegment`` then ``dfo:hasField``). A field is an ICE; its value sits on the
Information Bearing Entity that carries it, the CCO pattern: ``?ibe obo:BFO_0000101 ?field ;
cco:has_text_value "…"`` (or ``has_integer_value`` / ``has_decimal_value``, by the NIEM base type).

What the shapes enforce (Amendment 011 C2 to C4):

- one node shape per message type (R8.1): the format standard the catalog records (``sh:hasValue``)
  and that every ``dfo:hasField`` value is a ``dfo:MessageField``;
- the fields doctrine says a message carries, as **warnings**: no public source states their
  cardinality (every row of ``elements.csv`` says ``unknown``), so R8.2's minimum-count rule has no
  required element to apply to, and missing fields are reported without failing validation;
- one node shape per field class whose NIEM type is known (R8.3): the XSD base type, and only the
  facets NIEM publishes for that type (enumerations as ``sh:in``, patterns, ranges, lengths). Ranges
  that a type's name or definition implies but NIEM gives no facet for are not enforced;
- a ``sh:description`` on every message shape saying what it cannot check (R8.4).
"""

from __future__ import annotations

import csv
import html
from collections import defaultdict
from pathlib import Path

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS, RDF, RDFS, SH, XSD

from . import REPO_ROOT
from .doctrine import CCO, DFO, OBO
from .messages import camel, load as load_messages
from .provenance import SOURCE_BASE

ELEMENTS = REPO_ROOT / "catalog" / "elements" / "elements.csv"
DATATYPES = REPO_ROOT / "catalog" / "elements" / "datatypes.csv"
NIEM_TYPES = REPO_ROOT / "catalog" / "canonical" / "niem" / "types.csv"
OUT = REPO_ROOT / "shapes" / "messages.ttl"
DFOSH = "https://w3id.org/aoc-dfo/shapes/messages#"
NIEM = SOURCE_BASE + "NIEM-6.0#"
DESIGN = SOURCE_BASE + "AOC-DFO-DES-1.1#sec-6"

CARRIER_OF = OBO.BFO_0000101
VALUE = {  # XSD base of the NIEM simple type -> (CCO value property, literal datatype)
    "xs:string": (CCO.ont00001765, XSD.string), "xs:token": (CCO.ont00001765, XSD.string),
    "xs:normalizedString": (CCO.ont00001765, XSD.string),
    "xs:integer": (CCO.ont00001773, XSD.integer), "xs:decimal": (CCO.ont00001769, XSD.decimal),
}
FACET = {"pattern": SH.pattern, "minInclusive": SH.minInclusive, "maxInclusive": SH.maxInclusive,
         "minExclusive": SH.minExclusive, "maxExclusive": SH.maxExclusive,
         "minLength": SH.minLength, "maxLength": SH.maxLength}


def _elements(path: Path = ELEMENTS) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


# --- datatypes.csv: the NIEM facts the shapes rest on -----------------------------------------

def _niem_types(path: Path = NIEM_TYPES) -> dict[str, dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return {r["qname"]: r for r in csv.DictReader(f)}


def base_type(qname: str, types: dict[str, dict]) -> tuple[str, str]:
    """(simple type carrying the facets, its XSD base) for a NIEM type, following simple_type."""
    seen, t = [], qname
    while t in types and t not in seen:
        seen.append(t)
        nxt = types[t]["simple_type"] or types[t]["parent_type"]
        if nxt.startswith("xs:"):
            return t, nxt
        t = nxt
    raise ValueError(f"{qname}: no XSD base type in NIEM types.csv")


def build_datatypes(facets_csv: Path, out: Path = DATATYPES) -> int:
    """Write catalog/elements/datatypes.csv from the NIEM ingest cache (``aoc-dfo ingest niem``)."""
    types = _niem_types()
    wanted = sorted({e["datatype"] for e in _elements() if e["datatype"]})
    simple = {q: base_type(q, types) for q in wanted}
    with facets_csv.open(encoding="utf-8", newline="") as f:
        facets = defaultdict(list)
        for r in csv.DictReader(f):
            facets[r["type"]].append(r)
    rows = []
    for q in wanted:
        st, base = simple[q]
        rows.append([q, st, base, "", "", f"{st}"])
        for r in sorted(facets.get(st, []), key=lambda r: (r["facet"], r["value"])):
            rows.append([q, st, base, r["facet"], r["value"], r["anchor"]])
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["datatype", "simple_type", "xsd_base", "facet", "value", "anchor"])
        w.writerows(rows)
    return len(rows)


def load_datatypes(path: Path = DATATYPES) -> dict[str, dict]:
    out: dict[str, dict] = {}
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            d = out.setdefault(r["datatype"], {"simple": r["simple_type"], "base": r["xsd_base"],
                                               "facets": defaultdict(list)})
            if r["facet"]:
                d["facets"][r["facet"]].append(r["value"])
    return out


# --- shapes ----------------------------------------------------------------------------------

def _literal(value: str, facet: str, datatype: URIRef) -> Literal:
    if facet in ("minLength", "maxLength"):
        return Literal(int(value))
    if facet == "pattern":
        # XSD patterns match the whole value and may hold XML character references (NIEM exports
        # "&#x20;" for a space); sh:pattern is a search, so anchor it.
        return Literal("^(?:" + html.unescape(value) + ")$")
    return Literal(value, datatype=datatype)


def _property(g: Graph, shape: URIRef, path, **kw) -> BNode:
    p = BNode()
    g.add((shape, SH.property, p))
    g.add((p, SH.path, path))
    for k, v in kw.items():
        g.add((p, getattr(SH, k), v))
    return p


def _seq(g: Graph, *steps) -> BNode:
    head = BNode()
    Collection(g, head, list(steps))
    return head


def _value_path(g: Graph, value_prop: URIRef) -> BNode:
    inv = BNode()
    g.add((inv, SH.inversePath, CARRIER_OF))
    return _seq(g, inv, value_prop)


def _field_shape(g: Graph, cls: URIRef, label: str, dt_name: str, dt: dict) -> None:
    shape = URIRef(DFOSH + cls.removeprefix(str(DFO)) + "Shape")
    g.add((shape, RDF.type, SH.NodeShape))
    g.add((shape, SH.targetClass, cls))
    g.add((shape, RDFS.label, Literal(f"{label}: value shape", lang="en")))
    g.add((shape, DCTERMS.source, URIRef(NIEM + dt_name)))
    g.add((shape, DCTERMS.source, URIRef(NIEM + dt["simple"])))
    prop, datatype = VALUE[dt["base"]]
    p = _property(g, shape, _value_path(g, prop), datatype=datatype,
                  name=Literal(f"{label} value", lang="en"),
                  message=Literal(f"Value of {label} does not match NIEM {dt_name}.", lang="en"))
    facets = dt["facets"]
    if facets.get("enumeration"):
        g.add((p, SH["in"], _seq(g, *(Literal(v) if datatype == XSD.string
                                      else Literal(v, datatype=datatype)
                                      for v in sorted(facets["enumeration"])))))
    for facet, pred in FACET.items():
        for v in facets.get(facet, []):
            g.add((p, pred, _literal(v, facet, datatype)))
    enforced = sorted(k for k in facets if k in FACET or k == "enumeration")
    g.add((shape, SH.description, Literal(
        f"Enforces the XSD base of NIEM {dt_name} ({dt['base']})"
        + (f" and its published facets: {', '.join(enforced)}." if enforced else
           "; NIEM publishes no facet for it, so no range, length or code list is enforced."),
        lang="en")))


def shapes_graph() -> Graph:
    g = Graph()
    for prefix, ns in (("sh", str(SH)), ("dfo", str(DFO)), ("cco", str(CCO)), ("obo", str(OBO)),
                       ("dfosh", DFOSH), ("dcterms", str(DCTERMS)), ("xsd", str(XSD))):
        g.bind(prefix, ns)
    datatypes = load_datatypes()
    elements = defaultdict(list)
    for e in _elements():
        elements[e["message_type"]].append(e)
    for m in load_messages():
        cls, shape = DFO[m.id], URIRef(DFOSH + m.id + "Shape")
        g.add((shape, RDF.type, SH.NodeShape))
        g.add((shape, SH.targetClass, cls))
        g.add((shape, RDFS.label, Literal(f"{m.label} shape", lang="en")))
        g.add((shape, DCTERMS.source, URIRef(DESIGN)))
        for c in m.citation.split():
            g.add((shape, DCTERMS.source, URIRef(c)))
        if m.standard:
            _property(g, shape, DFO.conformsToStandard, hasValue=DFO[m.standard],
                      message=Literal(f"The {m.label} conforms to {m.standard}.", lang="en"))
        _property(g, shape, DFO.hasField, **{"class": DFO.MessageField},
                  message=Literal("A message field is a dfo:MessageField.", lang="en"))
        rows = elements.get(m.id, [])
        fields = [e for e in rows if e["gap_status"] != "placeholder"]
        placeholders = [e for e in rows if e["gap_status"] == "placeholder"]
        for e in fields:
            fcls = DFO[m.id + camel(e["name"])]
            path = (_seq(g, DFO.hasSegment, DFO.hasField) if e["segment"] else DFO.hasField)
            q = BNode()
            g.add((q, SH["class"], fcls))
            _property(g, shape, path, qualifiedValueShape=q, qualifiedMinCount=Literal(1),
                      severity=SH.Warning, name=Literal(e["name"], lang="en"),
                      message=Literal(f"Doctrine says the {m.label} carries a field for {e['name']}; none "
                                      "is present. Its cardinality is not public, so this is a warning.",
                                      lang="en"))
            if e["datatype"]:
                _field_shape(g, fcls, f"{m.label}: {e['name']}", e["datatype"], datatypes[e["datatype"]])
        notes = []
        if placeholders:
            notes.append("Its message-set structure is not public (Tier 2, unavailable), so field order, "
                         "full field list, cardinality and most values cannot be checked.")
        if fields:
            notes.append(f"It checks for the {len(fields)} field(s) doctrine names as warnings only: no "
                         "public source states their cardinality.")
        else:
            notes.append("No field is named in public sources, so no field is checked.")
        if not m.standard:
            notes.append("No public source names its format standard, so none is enforced.")
        g.add((shape, SH.description, Literal(
            "Constrains only facts public (Tier 1a) sources support. " + " ".join(notes), lang="en")))
    return g
