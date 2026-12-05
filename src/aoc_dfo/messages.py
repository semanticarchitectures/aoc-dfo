"""Message layer: message structure vocabulary and the message catalog (tasks 3.1 to 3.6; design §3.2
and §3.3 as amended by Amendment 008).

``aoc-msgstruct.ttl`` is the structural vocabulary: message, segment, field, repeatable group, format
standard, and the structural properties. It has no domain semantics (MR-6). Its classes sit on the
content side of CCO 2.2 (Media Content Entity), not under Information Bearing Entity (Amendment 008
C1). The format standards are individuals.

``aoc-messages.ttl`` is generated from ``catalog/messages/messages.csv``. Each message type is two
classes (design §3.3): ``dfo:<Id>`` for its content, under CCO Message, Document Content Entity, Form
Document or Media Content Entity, and ``dfo:<Id>Carrier``, a CCO Information Bearing Entity that
carries it. The content class conforms to its format standard (an ``owl:hasValue`` restriction),
conveys the doctrinal products it carries, and is flagged as an information artifact type.

Every doctrinal product is either conveyed by a catalogued message or listed with a reason in
``catalog/messages/unmapped-products.csv`` (task 3.5).

Message elements (task 5.4) come from ``catalog/elements/elements.csv``. Each is a class under
``dfo:MessageField`` and its MR-2 CCO category, ``is about`` its domain class or referenced product
(MR-3), matched to its NIEM element with ``skos:exactMatch``, ``closeMatch`` or ``relatedMatch``
(exact, close, partial), and a field of its message content, directly or through a named segment.
Placeholders (structure not public) stay in the catalog and gap register (Amendment 010 C4).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, OWL, PROV, RDF, RDFS, SKOS, XSD

from . import REPO_ROOT
from .doctrine import CCO, DFO, IS_ARTIFACT_TYPE, OBO, ids_of, load_products
from .provenance import SOURCE_BASE

CATALOG = REPO_ROOT / "catalog" / "messages"
DESIGN = SOURCE_BASE + "AOC-DFO-DES-1.1#sec-"

PRESCRIPTIVE_ICE = CCO.ont00000965
MEDIA_CONTENT = CCO.ont00002001                # Media Content Entity
MESSAGE = CCO.ont00002010                      # Message
DOCUMENT = CCO.ont00002039                     # Document Content Entity
FORM_DOCUMENT = CCO.ont00002044                # Form Document
IBE = CCO.ont00000253                          # Information Bearing Entity
ICE = CCO.ont00000958
CARRIER_OF = OBO.BFO_0000101                   # is carrier of
HAS_CONTINUANT_PART = OBO.BFO_0000178          # has continuant part
IS_ABOUT = CCO.ont00001808                     # is about
CATEGORY = {"designative": CCO.ont00000686, "descriptive": CCO.ont00000853,
            "prescriptive": CCO.ont00000965}
CATEGORY_VERB = {"designative": "designates", "descriptive": "describes", "prescriptive": "prescribes"}
NIEM_MATCH = {"exact": SKOS.exactMatch, "close": SKOS.closeMatch, "partial": SKOS.relatedMatch}
ELEMENTS = REPO_ROOT / "catalog" / "elements" / "elements.csv"
NIEM_MANIFEST = REPO_ROOT / "catalog" / "canonical" / "niem" / "MANIFEST.yaml"
CONFORMS_TO = DFO.conformsToStandard
CONVEYS = DFO.conveysProduct

FORM = {"message": MESSAGE, "document": DOCUMENT, "form": FORM_DOCUMENT, "media": MEDIA_CONTENT}

# Structural classes (design §3.2; Amendment 008 C1): (name, parent, label, definition)
STRUCT_CLASSES = [
    ("MessageSet", MEDIA_CONTENT, "message set",
     "A Media Content Entity that is a whole message as structured by a format standard: the "
     "top-level unit that has segments and fields as parts."),
    ("MessageSegment", MEDIA_CONTENT, "message segment",
     "A Media Content Entity that is an ordered part of a message set, grouping fields (in USMTF, a "
     "set or segment; in a data link, a word)."),
    ("MessageField", MEDIA_CONTENT, "message field",
     "A Media Content Entity that is the smallest named part of a message that carries one value."),
    ("RepeatableGroup", MEDIA_CONTENT, "repeatable group",
     "A Media Content Entity that is a group of segments or fields that may occur more than once in a "
     "message set."),
    ("FormatStandard", PRESCRIPTIVE_ICE, "format standard",
     "A Prescriptive Information Content Entity that prescribes how messages are to be formed: their "
     "structure, fields and permitted values."),
]

# Object properties: (name, label, definition, domain, range, superproperty)
STRUCT_OBJECT_PROPERTIES = [
    ("conformsToStandard", "conforms to standard",
     "x conforms to standard y: x is information content formed according to the format standard y.",
     ICE, DFO.FormatStandard, None),
    ("hasSegment", "has segment", "x has segment y: y is a message segment that is part of message x.",
     DFO.MessageSet, DFO.MessageSegment, HAS_CONTINUANT_PART),
    ("hasField", "has field", "x has field y: y is a message field that is part of message or segment x.",
     MEDIA_CONTENT, DFO.MessageField, HAS_CONTINUANT_PART),
    ("conveysProduct", "conveys product",
     "x conveys product y: x is message content that carries the doctrinal product y, in whole or in "
     "part.", ICE, DFO.DoctrinalProduct, None),
]

# Annotation properties for element-level structure (Phase 4): (name, label, definition, range)
STRUCT_ANNOTATIONS = [
    ("fieldOrder", "field order",
     "The position of a field or segment within its message, counting from 1, as the format standard "
     "gives it. An annotation, because message types are classes (Amendment 008 C5).", XSD.positiveInteger),
    ("minOccurs", "minimum occurrences",
     "The fewest times a field, segment or group may occur in its message, as the format standard "
     "gives it.", XSD.nonNegativeInteger),
    ("maxOccurs", "maximum occurrences",
     "The most times a field, segment or group may occur in its message, as the format standard gives "
     "it; the string 'unbounded' for no limit.", XSD.string),
]

M3 = "AFMAN-13-1AOCV3#"
# Format standards (individuals, cited with prov:wasDerivedFrom): (name, label, definition, anchors)
STANDARDS = [
    ("USMTF", "US Message Text Format",
     "The format standard for character-oriented military messages (MIL-STD-6040 series), in which "
     "orders such as the ATO and ACO are formatted.",
     (M3 + "para-8.5.2", "AFDP-3-52#appA-section-hotel-coordination-measures-p5",
      "NIEM-6.0#usmtf:MessageTextFormatVersionType")),
    ("Link16", "Link 16",
     "The format standard for the Link 16 tactical data link (MIL-STD-6016), whose J-series messages "
     "exchange the tactical picture in near-real time.",
     (M3 + "term-Link-16", "AFDP-3-0.1#ch3-key-networks-p4", M3 + "para-5.5.5")),
    ("VMF", "Variable Message Format",
     "The format standard for variable-format bit-oriented messages (K-series), used over combat net "
     "radio for digitally aided close air support.",
     ("AFDP-3-03#ch6-digitally-aided-cas-considerations-p1", M3 + "para-5.1")),
    ("MTFXML", "MTF XML",
     "The XML representation of US Message Text Format messages. Named in design §3.2; not mentioned "
     "in the ingested doctrine.", ()),
    ("NIEMMilOps", "NIEM Military Operations",
     "The NIEM 6.0 Military Operations domain, a public XML vocabulary for military information "
     "exchange, including the USMTF-based subdomain.", ("NIEM-6.0#usmtf:MessageTextFormatIDType",)),
    ("Unstructured", "unstructured",
     "No format standard: content exchanged as free text, speech, presentation or document, such as "
     "chat, voice, briefings and email. The medium is named on each message type.",
     (M3 + "para-5.5.1.7", "AFDP-3-52#ch4-communications-planning-p2")),
]


@dataclass(frozen=True)
class MessageType:
    id: str
    label: str
    alt_label: str
    standard: str
    version: str
    medium: str
    cco_form: str
    conveys: str
    tier: str
    purpose: str
    citation: str
    notes: str


def load(catalog: Path = CATALOG) -> list[MessageType]:
    with (catalog / "messages.csv").open(encoding="utf-8", newline="") as f:
        return [MessageType(**r) for r in csv.DictReader(f)]


def load_unmapped(catalog: Path = CATALOG) -> dict[str, str]:
    with (catalog / "unmapped-products.csv").open(encoding="utf-8", newline="") as f:
        return {r["product"]: r["reason"] for r in csv.DictReader(f)}


def check(messages: list[MessageType], unmapped: dict[str, str], product_ids: set[str]) -> list[str]:
    """Problems: unknown standards, forms or products; missing purpose or citation; a product neither
    conveyed nor logged as unmapped, or both (task 3.5)."""
    problems = []
    ids = [m.id for m in messages]
    problems += [f"duplicate id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    standards = {name for name, *_ in STANDARDS}
    for m in messages:
        if m.standard and m.standard not in standards:
            problems.append(f"{m.id}: unknown standard {m.standard!r}")
        if m.standard == "Unstructured" and not m.medium:
            problems.append(f"{m.id}: unstructured but no medium named (R4.2)")
        if m.cco_form not in FORM:
            problems.append(f"{m.id}: unknown form {m.cco_form!r}")
        problems += [f"{m.id}: conveys {p}, which is not a doctrinal product" for p in ids_of(m.conveys)
                     if p not in product_ids]
        for field in ("purpose", "citation", "tier"):
            if not getattr(m, field).split():
                problems.append(f"{m.id}: no {field}")
    conveyed = {p for m in messages for p in ids_of(m.conveys)}
    for p in sorted(product_ids):
        if p not in conveyed and p not in unmapped:
            problems.append(f"{p}: conveyed by no message and not logged as unmapped (task 3.5)")
        if p in conveyed and p in unmapped:
            problems.append(f"{p}: conveyed by a message but also logged as unmapped")
    problems += [f"unmapped {p} is not a doctrinal product" for p in unmapped if p not in product_ids]
    problems += [f"unmapped {p}: no reason" for p, r in unmapped.items() if not r.strip()]
    return problems


def _bind(g: Graph) -> None:
    for prefix, ns in (("dfo", DFO), ("cco", CCO), ("obo", OBO), ("skos", SKOS), ("dcterms", DCTERMS),
                       ("prov", PROV)):
        g.bind(prefix, ns)


def _term(g: Graph, iri: URIRef, kind: URIRef, label: str, definition: str, cites, cq: str) -> None:
    g.add((iri, RDF.type, kind))
    g.add((iri, RDFS.label, Literal(label, lang="en")))
    g.add((iri, SKOS.definition, Literal(definition, lang="en")))
    g.add((iri, RDFS.comment, Literal(f"CQ: {cq}", lang="en")))
    for c in cites:
        g.add((iri, DCTERMS.source, URIRef(c)))


def msgstruct_graph() -> Graph:
    g = Graph()
    _bind(g)
    sec32 = [DESIGN + "3.2"]
    for name, parent, label, definition in STRUCT_CLASSES:
        _term(g, DFO[name], OWL.Class, label, definition, sec32, "CQ-M1 CQ-M3")
        g.add((DFO[name], RDFS.subClassOf, parent))
    for name, label, definition, domain, rng, sup in STRUCT_OBJECT_PROPERTIES:
        cq = "CQ-M1" if name == "conveysProduct" else "CQ-M3"
        _term(g, DFO[name], OWL.ObjectProperty, label, definition,
              [DESIGN + ("3.3" if name == "conveysProduct" else "3.2")], cq)
        g.add((DFO[name], RDFS.domain, domain))
        g.add((DFO[name], RDFS.range, rng))
        if sup is not None:
            g.add((DFO[name], RDFS.subPropertyOf, sup))
    for name, label, definition, rng in STRUCT_ANNOTATIONS:
        _term(g, DFO[name], OWL.AnnotationProperty, label, definition, sec32, "CQ-M3")
        g.add((DFO[name], RDFS.range, rng))
    for name, label, definition, anchors in STANDARDS:
        ind = DFO[name]
        g.add((ind, RDF.type, OWL.NamedIndividual))
        g.add((ind, RDF.type, DFO.FormatStandard))
        g.add((ind, RDFS.label, Literal(label, lang="en")))
        g.add((ind, SKOS.definition, Literal(definition, lang="en")))
        for a in (DESIGN + "3.2", *(SOURCE_BASE + a for a in anchors)):
            g.add((ind, PROV.wasDerivedFrom, URIRef(a)))
    return g


def _value(g: Graph, cls: URIRef, prop: URIRef, ind: URIRef) -> None:
    b = BNode()
    g.add((b, RDF.type, OWL.Restriction))
    g.add((b, OWL.onProperty, prop))
    g.add((b, OWL.hasValue, ind))
    g.add((cls, RDFS.subClassOf, b))


def _some(g: Graph, cls: URIRef, prop: URIRef, filler: URIRef) -> None:
    b = BNode()
    g.add((b, RDF.type, OWL.Restriction))
    g.add((b, OWL.onProperty, prop))
    g.add((b, OWL.someValuesFrom, filler))
    g.add((cls, RDFS.subClassOf, b))


def camel(text: str) -> str:
    import re

    return "".join(w[:1].upper() + w[1:] for w in re.findall(r"[A-Za-z0-9]+", text))


def niem_iri(qname: str) -> URIRef:
    import yaml

    namespaces = yaml.safe_load(NIEM_MANIFEST.read_text(encoding="utf-8"))["namespaces"]
    prefix, name = qname.split(":", 1)
    return URIRef(namespaces[prefix]["uri"] + name)


def load_elements(path: Path = ELEMENTS) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return [r for r in csv.DictReader(f) if r["gap_status"] != "placeholder"]


def _element_classes(g: Graph, messages: list[MessageType]) -> None:
    from .domain import ABOUT

    labels = {m.id: m.label for m in messages}
    segments: dict[tuple[str, str], URIRef] = {}
    for e in load_elements():
        msg, content = e["message_type"], DFO[e["message_type"]]
        cls = DFO[msg + camel(e["name"])]
        _term(g, cls, OWL.Class, f"{labels[msg]}: {e['name']}",
              f"A message field of the {labels[msg]} that {CATEGORY_VERB[e['category']]} the {e['name']}.",
              e["citation"].split(), "CQ-X1 CQ-X2")
        g.add((cls, RDFS.subClassOf, DFO.MessageField))
        g.add((cls, RDFS.subClassOf, CATEGORY[e["category"]]))
        about = ABOUT.get(e["about"]) or DFO[e["about"].removeprefix("dfo:")]
        _some(g, cls, IS_ABOUT, about)
        if e["canonical"]:
            g.add((cls, NIEM_MATCH[e["match"]], niem_iri(e["canonical"])))
        if e["notes"]:
            g.add((cls, SKOS.editorialNote, Literal(e["notes"], lang="en")))
        if e["segment"]:
            key = (msg, e["segment"])
            if key not in segments:
                seg = segments[key] = DFO[msg + camel(e["segment"])]
                _term(g, seg, OWL.Class, f"{labels[msg]}: {e['segment']}",
                      f"A message segment of the {labels[msg]} named {e['segment']}.",
                      e["citation"].split(), "CQ-X10")
                g.add((seg, RDFS.subClassOf, DFO.MessageSegment))
                _some(g, content, DFO.hasSegment, seg)
            _some(g, segments[key], DFO.hasField, cls)
        else:
            _some(g, content, DFO.hasField, cls)


def messages_graph(catalog: Path = CATALOG) -> Graph:
    messages, unmapped = load(catalog), load_unmapped(catalog)
    product_ids = {p.id for p in load_products()}
    problems = check(messages, unmapped, product_ids)
    if problems:
        raise ValueError("message catalog:\n  " + "\n  ".join(problems))
    g = Graph()
    _bind(g)
    for m in messages:
        content, carrier = DFO[m.id], DFO[m.id + "Carrier"]
        cites = m.citation.split()
        _term(g, content, OWL.Class, m.label, f"Information content that {m.purpose[0].lower()}"
              f"{m.purpose[1:]}", cites, "CQ-M1 CQ-M2")
        for a in filter(None, (x.strip() for x in m.alt_label.split(";"))):
            g.add((content, SKOS.altLabel, Literal(a, lang="en")))
        if m.notes:
            g.add((content, SKOS.editorialNote, Literal(m.notes, lang="en")))
        if m.medium:
            g.add((content, SKOS.scopeNote, Literal(f"Medium: {m.medium}.", lang="en")))
        g.add((content, RDFS.subClassOf, FORM[m.cco_form]))
        g.add((content, IS_ARTIFACT_TYPE, Literal(True)))
        if m.standard:
            _value(g, content, CONFORMS_TO, DFO[m.standard])
        for p in ids_of(m.conveys):
            _some(g, content, CONVEYS, DFO[p])
        _term(g, carrier, OWL.Class, f"{m.label} carrier",
              f"An Information Bearing Entity that carries {m.label} content.", cites, "CQ-M1")
        g.add((carrier, RDFS.subClassOf, IBE))
        _some(g, carrier, CARRIER_OF, content)
    _element_classes(g, messages)
    return g
