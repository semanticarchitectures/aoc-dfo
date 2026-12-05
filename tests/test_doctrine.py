"""Tasks 2.1 and 2.2: C2 nodes and positions in and around the AOC (Amendment 004), and the CQ suite
(R10.3, R10.4)."""

from rdflib import BNode, Graph, Literal
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS

from aoc_dfo import ONTOLOGY_DIR
from aoc_dfo.canonical import canonical_turtle
from aoc_dfo.cq import run
from aoc_dfo.doctrine import (
    DFO,
    HAS_ORG_CONTEXT,
    PART_OF,
    Row,
    check,
    doctrine_graph,
    load,
)
from aoc_dfo.modules import BY_NAME, header_graph

MODULE = ONTOLOGY_DIR / "aoc-doctrine.ttl"


def _module() -> Graph:
    return Graph().parse(MODULE, format="turtle")


def test_catalog_is_clean():
    assert check(*load()) == []


def test_committed_module_is_generated_from_the_catalog():
    body = doctrine_graph()
    g = header_graph(BY_NAME["aoc-doctrine"]) + body
    for prefix, ns in body.namespaces():
        g.bind(prefix, ns)
    assert MODULE.read_text(encoding="utf-8") == canonical_turtle(g), "run `uv run aoc-dfo doctrine`"


def test_every_class_is_labelled_defined_cited_and_cq_gated():
    g = _module()
    classes = [c for c in g.subjects(RDF.type, OWL.Class) if str(c).startswith(str(DFO))]
    assert len(classes) == 11 + (44 + 33) + (41 + 8)  # upper + task 2.1 + task 2.2
    for c in classes:
        assert g.value(c, RDFS.label) and g.value(c, SKOS.definition), c
        assert any(str(o).startswith("https://w3id.org/aoc-dfo/source/") and "#" in str(o)
                   for o in g.objects(c, DCTERMS.source)), c
        assert str(g.value(c, RDFS.comment)).startswith("CQ: CQ-D"), c


def _somes(g, cls, prop):
    return {g.value(r, OWL.someValuesFrom) for r in g.objects(cls, RDFS.subClassOf)
            if g.value(r, OWL.onProperty) == prop}


def test_structure_axioms():
    g = _module()
    divisions = set(g.subjects(RDFS.subClassOf, DFO.AOCDivision))
    assert {str(d).split("#")[1] for d in divisions} == {
        "StrategyDivision", "CombatPlansDivision", "CombatOperationsDivision", "ISRDivision",
        "AirMobilityDivision"}
    assert all(_somes(g, d, PART_OF) == {DFO.AirOperationsCenter} for d in divisions)
    assert _somes(g, DFO.TargetingEffectsTeam, PART_OF) == {DFO.CombatPlansDivision}
    assert _somes(g, DFO.SeniorAirDefenseOfficerRole, HAS_ORG_CONTEXT) == {DFO.DefensiveOperationsTeam}
    # chapter 8 specialty teams carry no part-of axiom (Amendment 004 C4)
    assert _somes(g, DFO.WeatherSpecialtyTeam, PART_OF) == set()
    assert (DFO.Role, RDFS.label, Literal("role", lang="en")) in g


def _supers(g, cls):
    return {o for o in g.objects(cls, RDFS.subClassOf) if not isinstance(o, BNode)}


def test_external_node_axioms():
    g = _module()
    # the AOC is the senior TACS element (AFDP 3-0.1 fn-13); categories overlap
    assert _supers(g, DFO.AirOperationsCenter) == {DFO.TACSElement}
    assert _supers(g, DFO.JointAirComponentCoordinationElement) == {
        DFO.AirComponentStaffElement, DFO.LiaisonElement, DFO.TACSElement}
    assert _supers(g, DFO.JointIntelligenceOperationsCenter) == {DFO.ISRNode, DFO.JointForceC2Node}
    # a kind token naming another node makes a subclass of it
    assert _supers(g, DFO.DCGSUnit) == {DFO.PEDUnit}
    assert _somes(g, DFO.AFFORA2Directorate, PART_OF) == {DFO.AFFORStaff}
    assert _somes(g, DFO.IntegratedSensingEffectsTeam, PART_OF) == {DFO.TacticalAirControlParty}
    # liaison elements work within the AOC but belong to their own components: no part-of axiom
    assert _somes(g, DFO.BattlefieldCoordinationDetachment, PART_OF) == set()
    # JAOC and CAOC are not modeled as kinds of the Air Force AOC
    for c in (DFO.JointAirOperationsCenter, DFO.CombinedAirOperationsCenter):
        assert _supers(g, c) == {DFO.C2Node}
    assert _supers(g, DFO.DirectAirSupportCenter) == {DFO.ComponentAirC2Node}
    assert _somes(g, DFO.AirLiaisonOfficerRole, HAS_ORG_CONTEXT) == {DFO.TacticalAirControlParty}


def test_check_reports_bad_rows():
    nodes = [Row("A", "A", "", "", "x", "", "division"), Row("B", "B", "", "Nope", "", "", "blob"),
             Row("C", "C", "", "", "x", "", "tacs;A")]
    roles = [Row("A", "R", "", "Ghost", "x", "")]
    problems = check(nodes, roles)
    assert "duplicate id A" in problems
    assert "B: unknown kind 'blob'" in problems and "B: part_of Nope is not a node" in problems
    assert "A: context Ghost is not a node" in problems and "B: no citation" in problems
    assert "C: no definition" in problems and not any(p.startswith("C: unknown") for p in problems)


def test_competency_questions_match_golden_answers():
    assert run() == []
