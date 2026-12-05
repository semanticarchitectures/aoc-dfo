"""Tasks 3.1 to 3.6: message structure vocabulary and the message catalog (Amendment 008)."""

import re

import yaml
from rdflib import Graph, Literal
from rdflib.namespace import DCTERMS, OWL, PROV, RDF, RDFS, SKOS

from aoc_dfo import ONTOLOGY_DIR, REPO_ROOT
from aoc_dfo.canonical import canonical_turtle
from aoc_dfo.doctrine import DFO, IS_ARTIFACT_TYPE, load_products
from aoc_dfo.messages import (
    CARRIER_OF,
    CONFORMS_TO,
    CONVEYS,
    IBE,
    MEDIA_CONTENT,
    MESSAGE,
    MessageType,
    check,
    load,
    load_unmapped,
    messages_graph,
    msgstruct_graph,
)
from aoc_dfo.modules import BY_NAME, header_graph


def _module(name: str) -> Graph:
    return Graph().parse(ONTOLOGY_DIR / f"{name}.ttl", format="turtle")


def test_catalog_is_clean():
    assert check(load(), load_unmapped(), {p.id for p in load_products()}) == []


def test_committed_modules_are_generated_from_the_catalog():
    for name, build in (("aoc-msgstruct", msgstruct_graph), ("aoc-messages", messages_graph)):
        body = build()
        g = header_graph(BY_NAME[name]) + body
        for prefix, ns in body.namespaces():
            g.bind(prefix, ns)
        assert (ONTOLOGY_DIR / f"{name}.ttl").read_text(encoding="utf-8") == canonical_turtle(g), \
            "run `uv run aoc-dfo messages`"


def test_structure_vocabulary():
    g = _module("aoc-msgstruct")
    # content side of CCO 2.2, not Information Bearing Entity (Amendment 008 C1)
    for name in ("MessageSet", "MessageSegment", "MessageField", "RepeatableGroup"):
        assert g.value(DFO[name], RDFS.subClassOf) == MEDIA_CONTENT
    standards = set(g.subjects(RDF.type, DFO.FormatStandard))
    assert {s.split("#")[-1] for s in standards} == {"USMTF", "Link16", "VMF", "MTFXML", "NIEMMilOps",
                                                       "Unstructured"}
    for s in standards:   # individuals cite with prov:wasDerivedFrom (Amendment 002 B1)
        assert any(str(o).startswith("https://w3id.org/aoc-dfo/source/") for o in g.objects(s, PROV.wasDerivedFrom))
    assert (DFO.fieldOrder, RDF.type, OWL.AnnotationProperty) in g


def test_message_types():
    g = _module("aoc-messages")
    contents = [m.id for m in load()]
    assert len(contents) == 24
    for mid in contents:
        content, carrier = DFO[mid], DFO[mid + "Carrier"]
        assert g.value(content, IS_ARTIFACT_TYPE) == Literal(True)
        assert g.value(content, DCTERMS.source) is not None and g.value(content, SKOS.definition)
        assert IBE in set(g.objects(carrier, RDFS.subClassOf))
        assert any(g.value(r, OWL.onProperty) == CARRIER_OF and g.value(r, OWL.someValuesFrom) == content
                   for r in g.objects(carrier, RDFS.subClassOf))
    ato = DFO.AirTaskingOrderMessage
    assert MESSAGE in set(g.objects(ato, RDFS.subClassOf))
    restr = list(g.objects(ato, RDFS.subClassOf))
    assert any(g.value(r, OWL.onProperty) == CONFORMS_TO and g.value(r, OWL.hasValue) == DFO.USMTF for r in restr)
    conveyed = {g.value(r, OWL.someValuesFrom) for r in restr if g.value(r, OWL.onProperty) == CONVEYS}
    assert conveyed == {DFO.AirTaskingOrder, DFO.SpecialInstructions, DFO.RSTAAnnex, DFO.RulesOfEngagement}
    # no standard is guessed: MISREP's is not stated in the ingested sources
    assert not any(g.value(r, OWL.onProperty) == CONFORMS_TO
                   for r in g.objects(DFO.MissionReportMessage, RDFS.subClassOf))


def test_every_product_is_conveyed_or_logged():
    messages, unmapped = load(), load_unmapped()
    products = {p.id for p in load_products()}
    conveyed = {p for m in messages for p in m.conveys.split(";") if p}
    assert conveyed | set(unmapped) == products and not conveyed & set(unmapped)


def test_check_reports_bad_rows():
    rows = [MessageType("A", "a", "", "Morse", "", "", "scroll", "Ghost", "", "", "", ""),
            MessageType("B", "b", "", "Unstructured", "", "", "message", "", "1a", "p", "x", "")]
    problems = check(rows, {"Nothing": "", "P2": "r"}, {"P1", "P2"})
    assert "A: unknown standard 'Morse'" in problems and "A: unknown form 'scroll'" in problems
    assert "A: conveys Ghost, which is not a doctrinal product" in problems and "A: no purpose" in problems
    assert "B: unstructured but no medium named (R4.2)" in problems
    assert "P1: conveyed by no message and not logged as unmapped (task 3.5)" in problems
    assert "unmapped Nothing is not a doctrinal product" in problems and "unmapped Nothing: no reason" in problems


def test_every_cq_named_by_the_message_and_domain_layers_is_registered():
    """R6.4 / MR-4 for aoc-msgstruct, aoc-messages and aoc-domain: every class and property names
    registered CQs, and every messages- and mapping-layer CQ is needed by some term (task 5.6: at
    least ten mapping/domain CQs)."""
    register = yaml.safe_load((REPO_ROOT / "cq" / "register.yaml").read_text(encoding="utf-8"))
    by_layer = {}
    for q in register["questions"]:
        by_layer.setdefault(q["layer"], set()).add(q["id"])
    named = set()
    for name in ("aoc-msgstruct", "aoc-messages", "aoc-domain"):
        g = _module(name)
        for s, o in g.subject_objects(RDFS.comment):
            if str(s).startswith(str(DFO)) and str(o).startswith("CQ:"):
                named |= set(re.findall(r"CQ-[A-Z]+\d+", str(o)))
    registered = set().union(*by_layer.values())
    assert named <= registered
    assert len(by_layer["mapping"]) >= 10
    # every message/mapping CQ is needed by a term in these modules, or queries their terms
    needed_or_querying = named | {"CQ-X4", "CQ-X5", "CQ-X6", "CQ-X7", "CQ-X8", "CQ-X9"}
    assert (by_layer["messages"] | by_layer["mapping"]) <= needed_or_querying
