"""Doctrine layer: AOC C2 nodes and positions (task 2.1; design §3.1 as amended by Amendment 004).

Generated from ``catalog/doctrine/c2nodes.csv`` and ``roles.csv`` into ``ontology/aoc-doctrine.ttl``.
Doctrinal nodes and positions are classes (Amendment 004 C2): AFMAN 13-1AOC describes every AOC,
so "Combat Plans Division" is a kind of organization; a particular AOC's division is an instance.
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
AFMAN = SOURCE_BASE + "AFMAN-13-1AOCV3#"

KIND_CLASS = {"node": DFO.C2Node, "division": DFO.AOCDivision, "team": DFO.AOCTeam,
              "cell": DFO.AOCCell}
KIND_WORD = {"division": "AOC division", "team": "AOC team", "cell": "AOC cell"}

# The upper classes this layer adds: (local name, parent, label, definition, CQs, AFMAN anchors)
UPPER = [
    ("C2Node", ORGANIZATION, "C2 node",
     "An Organization that plans, directs, coordinates or executes operations as part of a "
     "command and control structure. ENSIM name (C2Node).", "CQ-D1 CQ-D2 CQ-D3", ("para-2.3",)),
    ("AOCDivision", DFO.C2Node, "AOC division",
     "A C2 node that is one of the divisions of an Air Operations Center.", "CQ-D1",
     ("para-2.3", "fig-2.3-transcribed")),
    ("AOCTeam", DFO.C2Node, "AOC team",
     "A C2 node that is a functional team of an Air Operations Center, within a division or as a "
     "specialty or support team.", "CQ-D2", ("para-2.3", "fig-2.3-transcribed")),
    ("AOCCell", DFO.C2Node, "AOC cell",
     "A C2 node that is a cell or element of an Air Operations Center, within or beside a team.",
     "CQ-D2", ("para-5.5.2.5", "para-6.5.5")),
    ("Role", ORG_MEMBER_ROLE, "role",
     "An Organization Member Role that a person bears by filling a position in a C2 node. ENSIM "
     "name (Role).", "CQ-D3", ("para-2.3.2", "para-2.3.3")),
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


def load(catalog: Path = CATALOG) -> tuple[list[Row], list[Row]]:
    with (catalog / "c2nodes.csv").open(encoding="utf-8", newline="") as f:
        nodes = [Row(r["id"], r["label"], r["alt_label"], r["part_of"], r["citation"], r["note"],
                     r["kind"]) for r in csv.DictReader(f)]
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
        if n.kind not in KIND_CLASS:
            problems.append(f"{n.id}: unknown kind {n.kind!r}")
        if n.parent and n.parent not in node_ids:
            problems.append(f"{n.id}: part_of {n.parent} is not a node")
    for r in roles:
        if r.parent not in node_ids:
            problems.append(f"{r.id}: context {r.parent} is not a node")
    for r in nodes + roles:
        if not r.citation.split():
            problems.append(f"{r.id}: no citation")
    return problems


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
        _annotate(g, cls, label, "", definition, [DESIGN] + [AFMAN + a for a in anchors], cqs)
        g.add((cls, RDFS.subClassOf, parent))
    labels = {n.id: n.label for n in nodes}
    for n in nodes:
        cls = DFO[n.id]
        if n.kind == "node":
            definition = ("A C2 node that is the COMAFFOR's C2 center, providing the C/JFACC the "
                          "capability to plan, direct, and assess the activities of assigned and "
                          "attached forces.")
        elif n.parent:
            definition = f"An {KIND_WORD[n.kind]} that is part of {_a(labels[n.parent])}."
        else:
            definition = (f"An {KIND_WORD[n.kind]} that is one of the AOC's specialty or support "
                          "functions (AFMAN 13-1AOC Vol 3 chapter 8).")
        _annotate(g, cls, n.label, n.alt_label, definition, n.citation.split(),
                  "CQ-D1 CQ-D2" if n.kind == "division" else "CQ-D2", n.note)
        g.add((cls, RDFS.subClassOf, KIND_CLASS[n.kind]))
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
