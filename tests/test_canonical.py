"""NFR-2: committed ontology files are in canonical Turtle, and serialization is stable."""

import pytest
from rdflib import Graph

from aoc_dfo import ONTOLOGY_DIR
from aoc_dfo.canonical import canonical_turtle, canonicalize_file, is_canonical

FILES = sorted(ONTOLOGY_DIR.glob("*.ttl"))


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_file_is_canonical(path):
    assert is_canonical(path), f"{path.name} is not canonical; run `uv run aoc-dfo fmt`"


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.name)
def test_serialization_is_idempotent(path):
    once = canonicalize_file(path)
    twice = canonical_turtle(Graph().parse(data=once, format="turtle"))
    assert once == twice


def test_blank_node_order_is_stable_across_parses():
    """Several restrictions on one class: the serializer sorts blank nodes by label, so labels must
    come from content, not from the parser (found with the air tasking cycle, task 2.4)."""
    from rdflib import Graph

    from aoc_dfo.canonical import canonical_turtle

    ttl = """@prefix owl: <http://www.w3.org/2002/07/owl#> .
    @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
    @prefix ex: <http://example.org/> .
    ex:Cycle rdfs:subClassOf """ + ", ".join(
        f"[ a owl:Restriction ; owl:onProperty ex:part ; owl:someValuesFrom ex:S{i} ]" for i in range(8)
    ) + " .\n ex:Other rdfs:subClassOf [ a owl:Restriction ; owl:onProperty ex:part ; owl:someValuesFrom ex:S0 ] ."
    # the same nested filler under restrictions on two classes (as decision agents are written)
    ttl += "".join(
        f"\n ex:D{i} rdfs:subClassOf [ a owl:Restriction ; owl:onProperty ex:agent ; owl:someValuesFrom "
        f"[ a owl:Restriction ; owl:onProperty ex:bearer ; owl:someValuesFrom ex:Role ] ] ." for i in range(3))
    outputs = {canonical_turtle(Graph().parse(data=ttl, format="turtle")) for _ in range(5)}
    assert len(outputs) == 1
    # the same restriction on two classes stays two blank nodes
    assert len(Graph().parse(data=outputs.pop(), format="turtle")) == len(Graph().parse(data=ttl, format="turtle"))
