"""aoc-align (task 5.3; AKS ADR 0016): ENSIM terms aligned with SKOS, pinned, never imported."""

from pathlib import Path

from rdflib import Graph, URIRef
from rdflib.namespace import OWL, SKOS

from aoc_dfo.align import ALIGNMENTS, ENSIM, align_graph

ROOT = Path(__file__).resolve().parents[1]
ONT = ROOT / "ontology"
ENSIM_TTL = ROOT.parent / "ensim" / "packages" / "org-doctrine-model" / "jsonld" / "ensim.ttl"
MAPPINGS = {SKOS.exactMatch, SKOS.closeMatch, SKOS.broadMatch, SKOS.narrowMatch, SKOS.relatedMatch}


def test_generated_module_is_current():
    on_disk = Graph().parse(ONT / "aoc-align.ttl")
    for triple in align_graph():
        assert triple in on_disk


def test_only_skos_mappings_on_ensim_terms():
    g = align_graph()
    for s, p, _ in g:
        if str(s).startswith(str(ENSIM)):
            assert p in MAPPINGS | {SKOS.scopeNote}, (s, p)


def test_every_alignment_has_a_scope_note():
    g = align_graph()
    for term, *_ in ALIGNMENTS:
        assert (ENSIM[term], SKOS.scopeNote, None) in g


def test_no_module_imports_align():
    target = URIRef("https://w3id.org/aoc-dfo/aoc-align")
    for ttl in ONT.glob("*.ttl"):
        assert (None, OWL.imports, target) not in Graph().parse(ttl), ttl.name


def test_targets_exist_in_aoc_dfo_or_cco():
    local = Graph()
    for ttl in ONT.glob("aoc-*.ttl"):
        local.parse(ttl)
    for _, _, target, _ in ALIGNMENTS:
        if "aoc-dfo" in str(target):
            assert (target, None, None) in local, target
        else:
            assert str(target).startswith("https://www.commoncoreontologies.org/")


def test_ensim_terms_exist_in_published_vocabulary():
    if not ENSIM_TTL.exists():
        import pytest
        pytest.skip("ENSIM checkout not alongside aoc-dfo")
    vocab = Graph().parse(ENSIM_TTL)
    for term, *_ in ALIGNMENTS:
        assert (ENSIM[term], None, None) in vocab, term
