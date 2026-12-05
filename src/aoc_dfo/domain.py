"""Domain layer: what message elements are about (task 5.2; design §3.4; Amendment 010).

CCO 2.2 already has nearly every class the elements need (Target, Aircraft, Weapon, Effect, Radio
Frequency, Geospatial Region, Communication Instrument, Organization, Agent) and BFO has temporal
interval. AOC-DFO adds a class only when a competency question needs it (R6.4): so far, ``dfo:Sortie``.

``ABOUT`` resolves the short names that ``catalog/elements/extracted.csv`` uses for ``is about``
targets. ``dfo:`` names not listed here must be doctrinal products (reference fields, MR-3).
"""

from __future__ import annotations

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS

from .doctrine import CCO, DFO, OBO, PLANNED_ACT
from .provenance import SOURCE_BASE

ABOUT = {
    "cco:Target": CCO.ont00000544,
    "cco:Weapon": CCO.ont00000445,
    "cco:Aircraft": CCO.ont00001043,
    "cco:GeospatialRegion": CCO.ont00000472,
    "cco:Organization": CCO.ont00001180,
    "cco:CommunicationInstrument": CCO.ont00000346,
    "cco:Agent": CCO.ont00001017,
    "cco:RadioFrequency": CCO.ont00000150,
    "cco:Effect": CCO.ont00000660,
    "bfo:TemporalInterval": OBO.BFO_0000202,
    "dfo:Sortie": DFO.Sortie,
}

# (local name, parent, label, definition, CQs, anchors)
DOMAIN = [
    ("Sortie", PLANNED_ACT, "sortie",
     "A Planned Act that is an operational flight by one aircraft, as tasked by an air tasking order.",
     "CQ-X3", ("JP-3-30-2019#term-sortie", "JP-3-30-2019#term-air-tasking-order")),
]


def domain_graph() -> Graph:
    g = Graph()
    for prefix, ns in (("dfo", DFO), ("cco", CCO), ("obo", OBO), ("skos", SKOS), ("dcterms", DCTERMS)):
        g.bind(prefix, ns)
    for name, parent, label, definition, cqs, anchors in DOMAIN:
        cls = DFO[name]
        g.add((cls, RDF.type, OWL.Class))
        g.add((cls, RDFS.label, Literal(label, lang="en")))
        g.add((cls, SKOS.definition, Literal(definition, lang="en")))
        g.add((cls, RDFS.comment, Literal(f"CQ: {cqs}", lang="en")))
        g.add((cls, RDFS.subClassOf, parent))
        for a in anchors:
            g.add((cls, DCTERMS.source, URIRef(SOURCE_BASE + a)))
    return g
