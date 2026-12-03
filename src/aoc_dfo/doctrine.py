"""Doctrine layer: C2 nodes and positions in and around the AOC (tasks 2.1 and 2.2; design §3.1
as amended by Amendment 004).

Generated from ``catalog/doctrine/c2nodes.csv`` and ``roles.csv`` into ``ontology/aoc-doctrine.ttl``.
Doctrinal nodes and positions are classes (Amendment 004 C2): AFMAN 13-1AOC describes every AOC,
so "Combat Plans Division" is a kind of organization; a particular AOC's division is an instance.

A node's ``kind`` is one or more ``;``-separated tokens. Each is a key of ``KIND_CLASS`` (the node is
a subclass of that category) or another node's id (the node is a subclass of that node). Categories
overlap: the AOC is a TACS element, and the JACCE is both air component staff and a liaison element.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS

from . import DFO_NS, REPO_ROOT
from .provenance import SOURCE_BASE

DFO = Namespace(DFO_NS)
CCO = Namespace("https://www.commoncoreontologies.org/")
OBO = Namespace("http://purl.obolibrary.org/obo/")

ORGANIZATION = CCO.ont00001180                 # Organization
ORG_MEMBER_ROLE = CCO.ont00000175              # Organization Member Role
HAS_ORG_CONTEXT = CCO.ont00001992              # has organizational context
PART_OF = OBO.BFO_0000176                      # continuant part of

CATALOG = REPO_ROOT / "catalog" / "doctrine"
DESIGN = SOURCE_BASE + "AOC-DFO-DES-1.1#sec-3.1"

KIND_CLASS = {"node": DFO.C2Node, "division": DFO.AOCDivision, "team": DFO.AOCTeam,
              "cell": DFO.AOCCell, "joint": DFO.JointForceC2Node,
              "staff": DFO.AirComponentStaffElement, "liaison": DFO.LiaisonElement,
              "tacs": DFO.TACSElement, "isr": DFO.ISRNode, "component": DFO.ComponentAirC2Node}
KIND_WORD = {"division": "AOC division", "team": "AOC team", "cell": "AOC cell"}
# Categories of node outside the AOC (task 2.2); their members answer CQ-D4.
EXTERNAL = ("joint", "staff", "liaison", "tacs", "isr", "component")

# The upper classes this layer adds: (local name, parent, label, definition, CQs, anchors).
# Anchors are "<source id>#<anchor>".
UPPER = [
    ("C2Node", ORGANIZATION, "C2 node",
     "An Organization that plans, directs, coordinates or executes operations as part of a "
     "command and control structure. ENSIM name (C2Node).", "CQ-D1 CQ-D2 CQ-D3 CQ-D4", ("AFMAN-13-1AOCV3#para-2.3", "AFDP-3-0.1#ch2-executing-p10")),
    ("AOCDivision", DFO.C2Node, "AOC division",
     "A C2 node that is one of the divisions of an Air Operations Center.", "CQ-D1",
     ("AFMAN-13-1AOCV3#para-2.3", "AFMAN-13-1AOCV3#fig-2.3-transcribed")),
    ("AOCTeam", DFO.C2Node, "AOC team",
     "A C2 node that is a functional team of an Air Operations Center, within a division or as a "
     "specialty or support team.", "CQ-D2", ("AFMAN-13-1AOCV3#para-2.3", "AFMAN-13-1AOCV3#fig-2.3-transcribed")),
    ("AOCCell", DFO.C2Node, "AOC cell",
     "A C2 node that is a cell or element of an Air Operations Center, within or beside a team.",
     "CQ-D2", ("AFMAN-13-1AOCV3#para-5.5.2.5", "AFMAN-13-1AOCV3#para-6.5.5")),
    ("Role", ORG_MEMBER_ROLE, "role",
     "An Organization Member Role that a person bears by filling a position in a C2 node. ENSIM "
     "name (Role).", "CQ-D3", ("AFMAN-13-1AOCV3#para-2.3.2", "AFMAN-13-1AOCV3#para-2.3.3")),
    ("JointForceC2Node", DFO.C2Node, "joint force C2 node",
     "A C2 node of a joint force commander's headquarters, such as the joint force staff and the "
     "joint operations center from which it works.", "CQ-D4",
     ("JP-3-30-2019#II-7.a", "JP-3-30-2019#II-7.b")),
    ("AirComponentStaffElement", DFO.C2Node, "air component staff element",
     "A C2 node that serves an air component commander (COMAFFOR or JFACC) as staff outside the "
     "AOC's divisions and teams.", "CQ-D4",
     ("AFDP-3-0.1#ch3-affor-and-aoc-staff-p2", "AFMAN-13-1AOCV3#para-2.2.1", "JP-3-30-2019#II-6.c")),
    ("LiaisonElement", DFO.C2Node, "liaison element",
     "A C2 node that one commander provides to another commander's headquarters or C2 center to "
     "represent the providing commander and coordinate operations between them.", "CQ-D4",
     ("AFMAN-13-1AOCV3#para-8.2", "AFDP-3-52#ch3-tacs-ground-elements-p12", "JP-3-30-2019#II-8.b",
      "JP-3-30-2019#F-1")),
    ("TACSElement", DFO.C2Node, "TACS element",
     "A C2 node that is an element of the theater air control system (TACS), the component of the "
     "C2 system through which the air component commander executes operational employment of "
     "assigned and attached air forces.", "CQ-D4",
     ("AFDP-3-0.1#ch3-theater-air-control-system-p2", "AFDP-3-0.1#ch3-theater-air-control-system-p6",
      "AFDP-3-0.1#ch3-theater-air-control-system-p8", "AFDP-3-52#ch3-theater-air-control-system-p1",
      "AFDP-3-52#ch3-theater-air-control-system-p3", "JP-3-30-2019#II-5.b.1")),
    ("ISRNode", DFO.C2Node, "ISR node",
     "A C2 node outside the AOC that processes, exploits, analyzes or disseminates intelligence "
     "for air operations, or to which the AOC's ISR Division reaches back.", "CQ-D4",
     ("AFMAN-13-1AOCV3#para-6.5", "AFMAN-13-1AOCV3#para-6.5.5.5", "AFMAN-13-1AOCV3#para-6.5.2.1.7")),
    ("ComponentAirC2Node", DFO.C2Node, "component air C2 node",
     "A C2 node of another Service's or functional component's air C2 system (the Army air-ground "
     "system, the Navy's composite warfare commander structure and tactical air control system, the "
     "Marine air command and control system, or the special operations air-ground system), which "
     "together with the TACS make up the theater air-ground system.", "CQ-D4",
     ("JP-3-30-2019#II-5.a.1", "JP-3-30-2019#II-5.a.2", "AFDP-3-52#ch3-theater-air-ground-system-tags-p1",
      "AFDP-3-52#ch3-theater-air-ground-system-tags-p2")),
]


@dataclass(frozen=True)
class Row:
    id: str
    label: str
    alt_label: str
    parent: str        # part_of for nodes, context for roles
    citation: str
    note: str
    kind: str = "role"
    definition: str = ""


def load(catalog: Path = CATALOG) -> tuple[list[Row], list[Row]]:
    with (catalog / "c2nodes.csv").open(encoding="utf-8", newline="") as f:
        nodes = [Row(r["id"], r["label"], r["alt_label"], r["part_of"], r["citation"], r["note"],
                     r["kind"], r.get("definition", "")) for r in csv.DictReader(f)]
    with (catalog / "roles.csv").open(encoding="utf-8", newline="") as f:
        roles = [Row(r["id"], r["label"], r["alt_label"], r["context"], r["citation"], r["note"])
                 for r in csv.DictReader(f)]
    return nodes, roles


def check(nodes: list[Row], roles: list[Row]) -> list[str]:
    """Problems with the catalog: unknown parents or kinds, duplicate ids, missing citations."""
    problems = []
    ids = [r.id for r in nodes + roles]
    problems += [f"duplicate id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
    node_ids = {n.id for n in nodes}
    for n in nodes:
        for k in kinds(n):
            if k not in KIND_CLASS and k not in node_ids:
                problems.append(f"{n.id}: unknown kind {k!r}")
        if not kinds(n):
            problems.append(f"{n.id}: no kind")
        if not n.definition and not set(kinds(n)) & set(KIND_WORD):
            problems.append(f"{n.id}: no definition")
        if n.parent and n.parent not in node_ids:
            problems.append(f"{n.id}: part_of {n.parent} is not a node")
    for r in roles:
        if r.parent not in node_ids:
            problems.append(f"{r.id}: context {r.parent} is not a node")
    for r in nodes + roles:
        if not r.citation.split():
            problems.append(f"{r.id}: no citation")
    return problems


def kinds(n: Row) -> list[str]:
    return [k.strip() for k in n.kind.split(";") if k.strip()]


def _a(noun: str) -> str:
    return ("an " if noun[0] in "AEIOU" else "a ") + noun


def _some(g: Graph, cls: URIRef, prop: URIRef, filler: URIRef) -> None:
    b = BNode()
    g.add((b, RDF.type, OWL.Restriction))
    g.add((b, OWL.onProperty, prop))
    g.add((b, OWL.someValuesFrom, filler))
    g.add((cls, RDFS.subClassOf, b))


def _annotate(g: Graph, cls: URIRef, label: str, alt: str, definition: str, cites, cqs: str,
              note: str = "") -> None:
    g.add((cls, RDF.type, OWL.Class))
    g.add((cls, RDFS.label, Literal(label, lang="en")))
    for a in filter(None, (x.strip() for x in alt.split(";"))):
        g.add((cls, SKOS.altLabel, Literal(a, lang="en")))
    g.add((cls, SKOS.definition, Literal(definition, lang="en")))
    g.add((cls, RDFS.comment, Literal(f"CQ: {cqs}", lang="en")))
    if note:
        g.add((cls, SKOS.editorialNote, Literal(note, lang="en")))
    for c in cites:
        g.add((cls, DCTERMS.source, URIRef(c)))


def doctrine_graph(catalog: Path = CATALOG) -> Graph:
    nodes, roles = load(catalog)
    problems = check(nodes, roles)
    if problems:
        raise ValueError("doctrine catalog:\n  " + "\n  ".join(problems))
    g = Graph()
    for prefix, ns in (("dfo", DFO), ("cco", CCO), ("obo", OBO), ("skos", SKOS),
                       ("dcterms", DCTERMS)):
        g.bind(prefix, ns)
    for name, parent, label, definition, cqs, anchors in UPPER:
        cls = DFO[name]
        _annotate(g, cls, label, "", definition, [DESIGN] + [SOURCE_BASE + a for a in anchors], cqs)
        g.add((cls, RDFS.subClassOf, parent))
    labels = {n.id: n.label for n in nodes}
    for n in nodes:
        cls = DFO[n.id]
        ks = kinds(n)
        word = next((KIND_WORD[k] for k in ks if k in KIND_WORD), None)
        if n.definition:
            definition = n.definition
        elif n.parent:
            definition = f"An {word} that is part of {_a(labels[n.parent])}."
        else:
            definition = (f"An {word} that is one of the AOC's specialty or support "
                          "functions (AFMAN 13-1AOC Vol 3 chapter 8).")
        if "division" in ks:
            cqs = "CQ-D1 CQ-D2"
        elif word:
            cqs = "CQ-D2"
        else:
            cqs = "CQ-D4"
        _annotate(g, cls, n.label, n.alt_label, definition, n.citation.split(), cqs, n.note)
        for k in ks:
            g.add((cls, RDFS.subClassOf, KIND_CLASS[k] if k in KIND_CLASS else DFO[k]))
        if n.parent:
            _some(g, cls, PART_OF, DFO[n.parent])
    for r in roles:
        cls = DFO[r.id]
        _annotate(g, cls, r.label + " role", r.alt_label,
                  f"A role borne by the person who fills the {r.label} position in "
                  f"{_a(labels[r.parent])}.", r.citation.split(), "CQ-D3", r.note)
        g.add((cls, RDFS.subClassOf, DFO.Role))
        _some(g, cls, HAS_ORG_CONTEXT, DFO[r.parent])
    return g
