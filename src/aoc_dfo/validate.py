"""SHACL validation of the ontology modules against the provenance shapes (R8.6, R1.6 gate)."""

from __future__ import annotations

from pathlib import Path

from pyshacl import validate
from rdflib import Dataset, Graph

from . import ONTOLOGY_DIR, REPO_ROOT
from .provenance import SOURCES_PATH

SHAPES_DIR = REPO_ROOT / "shapes"


def data_graph(extra: Graph | None = None, sources: Path = SOURCES_PATH) -> Graph:
    """All AOC-DFO modules (not the vendored imports) plus every source-version graph."""
    g = Graph()
    for path in sorted(ONTOLOGY_DIR.glob("*.ttl")):
        g.parse(path, format="turtle")
    ds = Dataset()
    ds.parse(sources, format="trig")
    for s, p, o, _ in ds.quads((None, None, None, None)):
        g.add((s, p, o))
    if extra is not None:
        g += extra
    return g


def run_shapes(data: Graph, shapes: str = "provenance.ttl") -> tuple[bool, Graph, str]:
    sg = Graph().parse(SHAPES_DIR / shapes, format="turtle")
    conforms, results, text = validate(data, shacl_graph=sg, inference="none",
                                       advanced=True, allow_warnings=False)
    return conforms, results, text


def ontology_graph() -> Graph:
    """The AOC-DFO modules alone: the class hierarchy instance validation needs (sh:class)."""
    g = Graph()
    for path in sorted(ONTOLOGY_DIR.glob("*.ttl")):
        g.parse(path, format="turtle")
    return g


def validate_instances(data: Graph, ontology: Graph | None = None,
                       shapes: str = "messages.ttl") -> tuple[bool, Graph, str]:
    """Validate instance data against the generated message shapes (R8, R11.3). Missing doctrinal
    fields are warnings (Amendment 011 C3), so they do not make the data non-conforming.

    The ontology is merged into the data graph here (pyshacl's ont_graph mixing drops annotation
    triples such as dfo:isInformationArtifactType, Amendment 014 C5), without inference: sh:class and sh:targetClass already follow
    rdfs:subClassOf in the data graph, and RDFS range inference would type every dfo:hasField value
    as a dfo:MessageField, making that check vacuous."""
    sg = Graph().parse(SHAPES_DIR / shapes, format="turtle")
    merged = Graph()
    merged += ontology if ontology is not None else ontology_graph()
    merged += data
    conforms, results, text = validate(merged, shacl_graph=sg, inference="none", advanced=True,
                                       allow_warnings=True)
    return conforms, results, text
