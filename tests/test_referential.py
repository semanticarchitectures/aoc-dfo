"""Conformance C15 (from GMNS's conformance spec): every CCO and BFO IRI used in an AOC-DFO module is
defined in the pinned release, so a typo or a term from another CCO version cannot slip in."""

from functools import lru_cache

from rdflib import Graph, URIRef

from aoc_dfo import ONTOLOGY_DIR

CCO_NS = "https://www.commoncoreontologies.org/ont"
BFO_NS = "http://purl.obolibrary.org/obo/BFO_"


@lru_cache(maxsize=1)
def _pinned_terms() -> set[URIRef]:
    g = Graph()
    for name in ("CommonCoreOntologiesMerged.ttl", "bfo-core.ttl"):
        g.parse(ONTOLOGY_DIR / "imports" / name, format="turtle")
    return {s for s in g.subjects() if isinstance(s, URIRef)}


def test_every_cco_and_bfo_iri_resolves_in_the_pin():
    defined = _pinned_terms()
    missing = set()
    for path in sorted(ONTOLOGY_DIR.glob("aoc-*.ttl")):
        g = Graph().parse(path, format="turtle")
        for triple in g:
            for term in triple:
                if isinstance(term, URIRef) and str(term).startswith((CCO_NS, BFO_NS)) and term not in defined:
                    missing.add((path.name, str(term)))
    assert not missing, sorted(missing)
