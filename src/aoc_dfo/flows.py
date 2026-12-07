"""Flow model (tasks 7.1 to 7.4; R9; design §3.5 as amended by Amendment 012).

``catalog/flows/`` holds the flows doctrine states, each backed by quotes that must occur in the cited
corpus segments:

- ``flows.csv``: one row per flow. A flow has a producer (a C2 node, a position or an authority role),
  one or more consumers (the same kinds, or ``C2Node`` for "C2 nodes" in general), the message types
  and/or doctrinal products it carries, and, where the sources say so, an air tasking cycle stage, the
  decision it follows, a trigger, a channel and a system;
- ``systems.csv``: C2 systems. ``modeled`` rows become ``dfo:C2System`` individuals; ``name-only``
  and ``not-in-corpus`` rows are gaps (Amendment 012 C5);
- ``channels.csv``: communication channel types, as ``dfo:CommunicationChannel`` subclasses;
- ``gaps.csv``: exchanges doctrine describes that cannot be modeled without guessing, with the reason.

Rules (Amendment 012 C2 to C4). Both ends of a flow are named in its quotes (a list heading such as
"TET will:" names the subject of its items). The stage comes from the stage whose parts include the
process that produces the flow's product; otherwise from ``stage_citation``, a paragraph that places
the exchange in that stage; otherwise it is unknown and the flow is listed in the gap report. A
trigger, channel or system appears in the flow's quotes.

``aoc-flows.ttl`` models each flow as a class under ``dfo:DataFlow`` ⊑ CCO Act of Communication with
``cco:has_agent`` (producer), ``cco:has_recipient`` (each consumer), ``cco:has_input`` (the carrier of
each message type, and an Information Bearing Entity carrying each product), ``dfo:viaChannel``,
``dfo:viaSystem`` (an individual), ``bfo:preceded_by`` (the decision), and ``dfo:trigger``. A stage has
the flow as an occurrent part, as it has its processes.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, fields
from pathlib import Path

from rdflib import BNode, Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, OWL, PROV, RDF, RDFS, SKOS, XSD

from . import REPO_ROOT
from .corpus import resolve
from .doctrine import (BEARER_OF, CCO, DFO, HAS_AGENT, HAS_OCCURRENT_PART, OBO, load,
                       load_authorities, load_decisions, load_processes, load_products, load_stages)
from .messages import IBE, _bind, _some, _term, _value, load as load_messages
from .provenance import SOURCE_BASE

CATALOG = REPO_ROOT / "catalog" / "flows"
DESIGN = SOURCE_BASE + "AOC-DFO-DES-1.1#sec-3.5"

ACT_OF_COMMUNICATION = CCO.ont00000402
HAS_RECIPIENT = CCO.ont00001922
HAS_INPUT = CCO.ont00001921
TELECOM_NETWORK = CCO.ont00000998
INFO_PROCESSING_ARTIFACT = CCO.ont00000117
CARRIER_OF = OBO.BFO_0000101
PRECEDED_BY = OBO.BFO_0000062
GENERIC_NODE = "C2Node"


@dataclass(frozen=True)
class Flow:
    id: str
    label: str
    producer: str
    consumers: str
    messages: str
    products: str
    stage: str
    stage_citation: str
    preceded_by: str
    trigger: str
    channel: str
    system: str
    quotes: str
    citations: str
    notes: str

    def ids(self, field: str) -> list[str]:
        return [x for x in (s.strip() for s in getattr(self, field).split(";")) if x]

    def quote_pairs(self) -> list[tuple[str, str]]:
        qs = [q.strip() for q in self.quotes.split(" | ")]
        cs = self.citations.split()
        return list(zip(qs, cs)) if len(qs) == len(cs) else []


def _rows(name: str, catalog: Path = CATALOG) -> list[dict]:
    with (catalog / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_flows(catalog: Path = CATALOG) -> list[Flow]:
    names = {f.name for f in fields(Flow)}
    return [Flow(**{k: v for k, v in r.items() if k in names}) for r in _rows("flows.csv", catalog)]


def load_systems(catalog: Path = CATALOG) -> list[dict]:
    return _rows("systems.csv", catalog)


def load_channels(catalog: Path = CATALOG) -> list[dict]:
    return _rows("channels.csv", catalog)


def load_gaps(catalog: Path = CATALOG) -> list[dict]:
    return _rows("gaps.csv", catalog)


def _norm(text: str) -> str:
    return " ".join(text.replace("’", "'").replace("‘", "'").split()).lower()


def _segment_text(citation: str) -> str | None:
    if not citation.startswith(SOURCE_BASE) or "#" not in citation:
        return None
    sid, anchor = citation.removeprefix(SOURCE_BASE).split("#", 1)
    try:
        return resolve(sid, anchor).text
    except (KeyError, ValueError, FileNotFoundError):
        return None


def _quote_problem(where: str, quote: str, citation: str) -> str | None:
    text = _segment_text(citation)
    if text is None:
        return f"{where}: citation {citation} does not resolve"
    if _norm(quote) not in _norm(text):
        return f"{where}: quote {quote!r} not found in {citation}"
    return None


def derived_stage(flow: Flow) -> str | None:
    """The stage whose parts include the process producing the flow's product(s), if one."""
    produced_by = {p.id: p.produced_by for p in load_products()}
    stage_of = {}
    for s in load_stages():
        for part in s.parts.split(";"):
            stage_of[part.strip()] = s.stage
    found = {stage_of[proc] for p in flow.ids("products")
             for proc in produced_by.get(p, "").split(";") if proc.strip() in stage_of}
    return found.pop() if len(found) == 1 else None


def stage_of(flow: Flow) -> str | None:
    return flow.stage or derived_stage(flow)


def check(flows: list[Flow], systems: list[dict], channels: list[dict], gaps: list[dict]) -> list[str]:
    nodes, roles = load()
    agents = {r.id for r in nodes} | {r.id for r in roles} | {a.id for a in load_authorities()}
    agents.add(GENERIC_NODE)
    messages = {m.id for m in load_messages()}
    products = {p.id for p in load_products()}
    decisions = {d.id for d in load_decisions()}
    stages = {s.stage for s in load_stages()}
    modeled = {s["id"] for s in systems if s["status"] == "modeled"}
    channel_ids = {c["id"] for c in channels}
    problems: list[str] = []
    seen: set[str] = set()
    for f in flows:
        w = f"flows.csv {f.id}"
        if f.id in seen:
            problems.append(f"{w}: duplicate id")
        seen.add(f.id)
        pairs = f.quote_pairs()
        if not pairs:
            problems.append(f"{w}: quotes and citations differ in number")
        for q, c in pairs:
            if p := _quote_problem(w, q, c):
                problems.append(p)
        quoted = " ".join(_norm(q) for q, _ in pairs)
        for a in [f.producer, *f.ids("consumers")]:
            if a not in agents:
                problems.append(f"{w}: {a} is not a catalogued node, position or authority role")
        if not f.ids("consumers"):
            problems.append(f"{w}: no consumer")
        if not (f.ids("messages") or f.ids("products")):
            problems.append(f"{w}: carries neither a message type nor a product")
        problems += [f"{w}: unknown message type {m}" for m in f.ids("messages") if m not in messages]
        problems += [f"{w}: unknown product {p}" for p in f.ids("products") if p not in products]
        if f.stage:
            if f.stage not in stages:
                problems.append(f"{w}: unknown stage {f.stage}")
            if not f.stage_citation:
                problems.append(f"{w}: an explicit stage needs a stage_citation")
            elif _segment_text(f.stage_citation) is None:
                problems.append(f"{w}: stage_citation {f.stage_citation} does not resolve")
        if f.preceded_by and f.preceded_by not in decisions:
            problems.append(f"{w}: unknown decision {f.preceded_by}")
        if f.trigger and _norm(f.trigger) not in quoted:
            problems.append(f"{w}: trigger {f.trigger!r} is not in the flow's quotes")
        if f.channel:
            if f.channel not in channel_ids:
                problems.append(f"{w}: unknown channel {f.channel}")
        if f.system:
            if f.system not in modeled:
                problems.append(f"{w}: system {f.system} is not a modeled system")
            else:
                label = next(s for s in systems if s["id"] == f.system)
                names = {_norm(label["label"]), _norm(label["alt_label"])} - {""}
                if not any(n in quoted for n in names):
                    problems.append(f"{w}: system {f.system} is not named in the flow's quotes")
    for s in systems:
        if s["status"] in ("modeled", "name-only"):
            if p := _quote_problem(f"systems.csv {s['id']}", s["quote"], s["citation"]):
                problems.append(p)
        elif s["status"] != "not-in-corpus":
            problems.append(f"systems.csv {s['id']}: unknown status {s['status']}")
    for c in channels:
        if p := _quote_problem(f"channels.csv {c['id']}", c["quote"], c["citation"]):
            problems.append(p)
    for g in gaps:
        if p := _quote_problem(f"gaps.csv {g['id']}", g["quote"], g["citation"]):
            problems.append(p)
    return problems


# --- vocabulary --------------------------------------------------------------------------------

CLASSES = [
    ("DataFlow", ACT_OF_COMMUNICATION, "data flow",
     "An act of communication in which a producer transmits a message or doctrinal product to one or "
     "more consumers, as doctrine describes it.", "CQ-F1 CQ-F2 CQ-F3"),
    ("CommunicationChannel", TELECOM_NETWORK, "communication channel",
     "A telecommunication network type over which data flows are transmitted.", "CQ-F4"),
    ("C2System", INFO_PROCESSING_ARTIFACT, "C2 system",
     "An information processing artifact that supports command and control and through which data "
     "flows may run.", "CQ-F5"),
]
OBJECT_PROPERTIES = [
    ("viaChannel", "via channel", "Relates a data flow to the communication channel it is transmitted "
     "over.", "CommunicationChannel", "CQ-F4"),
    ("viaSystem", "via system", "Relates a data flow to a C2 system it runs through.", "C2System",
     "CQ-F5"),
]
TRIGGER_DEF = ("The doctrinal condition, in the source's words, under which a data flow takes place. "
               "The flow's sources quote it.")


def _agent(g: Graph, aid: str, roles: set[str]) -> URIRef | BNode:
    """A node class, or 'bearer of some <role>' for a position or authority role."""
    if aid in roles:
        b = BNode()
        g.add((b, RDF.type, OWL.Restriction))
        g.add((b, OWL.onProperty, BEARER_OF))
        g.add((b, OWL.someValuesFrom, DFO[aid]))
        return b
    return DFO[aid]


def _carrier_of(g: Graph, product: str) -> BNode:
    inner = BNode()
    g.add((inner, RDF.type, OWL.Restriction))
    g.add((inner, OWL.onProperty, CARRIER_OF))
    g.add((inner, OWL.someValuesFrom, DFO[product]))
    both = BNode()
    g.add((both, RDF.type, OWL.Class))
    members = BNode()
    from rdflib.collection import Collection
    Collection(g, members, [IBE, inner])
    g.add((both, OWL.intersectionOf, members))
    return both


def flows_graph(catalog: Path = CATALOG) -> Graph:
    flows, systems, channels, gaps = (load_flows(catalog), load_systems(catalog),
                                      load_channels(catalog), load_gaps(catalog))
    problems = check(flows, systems, channels, gaps)
    if problems:
        raise ValueError("flow catalog:\n  " + "\n  ".join(problems))
    g = Graph()
    _bind(g)
    for name, parent, label, definition, cq in CLASSES:
        _term(g, DFO[name], OWL.Class, label, definition, [DESIGN], cq)
        g.add((DFO[name], RDFS.subClassOf, parent))
    for name, label, definition, rng, cq in OBJECT_PROPERTIES:
        _term(g, DFO[name], OWL.ObjectProperty, label, definition, [DESIGN], cq)
        g.add((DFO[name], RDFS.domain, DFO.DataFlow))
        g.add((DFO[name], RDFS.range, DFO[rng]))
    _term(g, DFO.trigger, OWL.AnnotationProperty, "trigger", TRIGGER_DEF, [DESIGN], "CQ-F6")
    g.add((DFO.trigger, RDFS.range, XSD.string))

    for c in channels:
        cls = DFO[c["id"]]
        _term(g, cls, OWL.Class, c["label"], c["definition"], [c["citation"]], "CQ-F4")
        g.add((cls, RDFS.subClassOf, DFO[c["parent"]] if c["parent"] else DFO.CommunicationChannel))
    for s in systems:
        if s["status"] != "modeled":
            continue
        ind = DFO[s["id"]]
        g.add((ind, RDF.type, OWL.NamedIndividual))
        g.add((ind, RDF.type, DFO.C2System))
        g.add((ind, RDFS.label, Literal(s["label"], lang="en")))
        if s["alt_label"]:
            g.add((ind, SKOS.altLabel, Literal(s["alt_label"], lang="en")))
        g.add((ind, SKOS.definition, Literal(s["definition"], lang="en")))
        g.add((ind, PROV.wasDerivedFrom, URIRef(s["citation"])))

    nodes, roles = load()
    labels = {r.id: r.label for r in nodes} | {r.id: r.label for r in roles}
    labels |= {a.id: a.label for a in load_authorities()}
    labels[GENERIC_NODE] = "C2 nodes"
    role_ids = {r.id for r in roles} | {a.id for a in load_authorities()}
    stage_class = {s.stage: DFO[s.id] for s in load_stages()}
    for f in flows:
        cls = DFO[f.id]
        to = ", ".join(labels[c] for c in f.ids("consumers"))
        cites = sorted({c for c in f.citations.split()} | ({f.stage_citation} if f.stage_citation else set()))
        _term(g, cls, OWL.Class, f.label,
              f"A data flow from the {labels[f.producer]} to the {to}: {f.label}.", cites,
              "CQ-F1 CQ-F2 CQ-F3")
        g.add((cls, RDFS.subClassOf, DFO.DataFlow))
        _some(g, cls, HAS_AGENT, _agent(g, f.producer, role_ids))
        for c in f.ids("consumers"):
            _some(g, cls, HAS_RECIPIENT, _agent(g, c, role_ids))
        for m in f.ids("messages"):
            _some(g, cls, HAS_INPUT, DFO[m + "Carrier"])
        for p in f.ids("products"):
            _some(g, cls, HAS_INPUT, _carrier_of(g, p))
        if f.channel:
            _some(g, cls, DFO.viaChannel, DFO[f.channel])
        if f.system:
            _value(g, cls, DFO.viaSystem, DFO[f.system])
        if f.preceded_by:
            _some(g, cls, PRECEDED_BY, DFO[f.preceded_by])
        if f.trigger:
            g.add((cls, DFO.trigger, Literal(f.trigger, lang="en")))
        if f.notes:
            g.add((cls, SKOS.editorialNote, Literal(f.notes, lang="en")))
        st = stage_of(f)
        if st:
            _some(g, stage_class[st], HAS_OCCURRENT_PART, cls)
    return g
