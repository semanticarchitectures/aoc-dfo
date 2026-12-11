"""Tasks 2.1 to 2.5: C2 nodes, positions, reporting lines, authority roles, doctrine processes, the air
tasking cycle, doctrinal products and decisions (Amendments 004 to 007), and the CQ suite (R10.3,
R10.4)."""

from rdflib import BNode, Graph, Literal
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS, XSD

from aoc_dfo import ONTOLOGY_DIR
from aoc_dfo.canonical import canonical_turtle
from aoc_dfo.cq import run
from aoc_dfo.doctrine import (
    AUTHORITY_ROLE,
    BEARER_OF,
    CCO,
    DFO,
    HAS_AGENT,
    HAS_OCCURRENT_PART,
    HAS_ORG_CONTEXT,
    HAS_OUTPUT,
    INFORMED_BY,
    IS_ARTIFACT_TYPE,
    PART_OF,
    PRECEDES,
    TYPICAL_DURATION,
    Decision,
    Process,
    Product,
    Row,
    Stage,
    check,
    check_products,
    check_stages,
    doctrine_graph,
    load,
    load_authorities,
    load_processes,
)
from aoc_dfo.modules import BY_NAME, header_graph

MODULE = ONTOLOGY_DIR / "aoc-doctrine.ttl"


def _module() -> Graph:
    return Graph().parse(MODULE, format="turtle")


def test_catalog_is_clean():
    assert check(*load(), load_processes(), load_authorities()) == []


def test_committed_module_is_generated_from_the_catalog():
    body = doctrine_graph()
    g = header_graph(BY_NAME["aoc-doctrine"]) + body
    for prefix, ns in body.namespaces():
        g.bind(prefix, ns)
    assert MODULE.read_text(encoding="utf-8") == canonical_turtle(g), "run `uv run aoc-dfo doctrine`"


def test_every_class_is_labelled_defined_cited_and_cq_gated():
    g = _module()
    classes = [c for c in g.subjects(RDF.type, OWL.Class) if str(c).startswith(str(DFO))]
    # upper + task 2.1 (nodes, positions) + task 2.2 (nodes, positions) + task 2.3 (processes,
    # authorities) + task 2.4 (stages) + task 2.5 (products, decisions) + A015 (nodes, processes)
    assert len(classes) == (11 + 9 + 3 + 2) + (44 + 33) + (41 + 8) + (77 + 6) + 6 + (27 + 12) + (4 + 4)
    for c in classes:
        assert g.value(c, RDFS.label) and g.value(c, SKOS.definition), c
        assert any(str(o).startswith("https://w3id.org/aoc-dfo/source/") and "#" in str(o)
                   for o in g.objects(c, DCTERMS.source)), c
        assert str(g.value(c, RDFS.comment)).startswith("CQ: CQ-D"), c


def _somes(g, cls, prop):
    return {g.value(r, OWL.someValuesFrom) for r in g.objects(cls, RDFS.subClassOf)
            if g.value(r, OWL.onProperty) == prop}


def _members(g, filler):
    """A named class, or the members of an owl:unionOf."""
    lst = g.value(filler, OWL.unionOf)
    return set(g.items(lst)) if lst is not None else {filler}


def _some_members(g, cls, prop):
    return set().union(*(_members(g, f) for f in _somes(g, cls, prop)))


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


def test_processes_reporting_lines_and_authorities():
    g = _module()
    sub = DFO.subordinateTo
    assert (sub, RDF.type, OWL.ObjectProperty) in g and g.value(sub, DCTERMS.source) is not None
    assert _some_members(g, DFO.AirSupportOperationsCenter, sub) == {
        DFO.AirOperationsCenter, DFO.JointAirOperationsCenter}
    assert _some_members(g, DFO.TacticalAirControlParty, sub) == {DFO.AirSupportOperationsCenter}
    assert _somes(g, DFO.CombatPlansDivision, sub) == set()
    # a process names its agent; several agents form one union
    assert _some_members(g, DFO.DevelopMasterAirAttackPlan, HAS_AGENT) == {DFO.MasterAirAttackPlanTeam}
    assert _some_members(g, DFO.ControlAirOperationsSupportingGroundForces, HAS_AGENT) == {
        DFO.AirSupportOperationsCenter, DFO.DirectAirSupportCenter}
    assert set(g.objects(DFO.PlanDirectAssessAirOperations, RDFS.subClassOf)) >= {
        DFO.PlanningProcess, DFO.ExecutionMonitoringProcess, DFO.AssessmentProcess}
    authorities = set(g.subjects(RDFS.subClassOf, AUTHORITY_ROLE))
    assert authorities == {DFO.JointForceCommanderRole, DFO.JFACCRole, DFO.COMAFFORRole,
                           DFO.AirspaceControlAuthorityRole, DFO.AreaAirDefenseCommanderRole,
                           DFO.SpaceCoordinatingAuthorityRole}


STAGES = [DFO.ObjectivesEffectsAndGuidanceStage, DFO.TargetDevelopmentStage,
          DFO.WeaponeeringAndAllocationStage, DFO.ATOProductionAndDisseminationStage,
          DFO.ExecutionPlanningAndForceExecutionStage, DFO.AssessmentStage]


def test_air_tasking_cycle():
    g = _module()
    assert _somes(g, DFO.AirTaskingCycle, HAS_OCCURRENT_PART) == set(STAGES)
    for earlier, later in zip(STAGES, STAGES[1:]):
        assert _somes(g, earlier, PRECEDES) == {later}
    assert _somes(g, DFO.AssessmentStage, PRECEDES) == set()  # the loop back to stage 1 is a note
    assert _somes(g, DFO.WeaponeeringAndAllocationStage, HAS_OCCURRENT_PART) == {
        DFO.ConductWeaponeering, DFO.DevelopMasterAirAttackPlan}
    assert DFO.ForceExecution in _somes(g, DFO.ExecutionPlanningAndForceExecutionStage, HAS_OCCURRENT_PART)
    # the stated duration is an annotation, not an axiom (Amendment 006)
    assert g.value(DFO.ForceExecution, TYPICAL_DURATION) == Literal("PT24H", datatype=XSD.duration)
    assert (TYPICAL_DURATION, RDF.type, OWL.AnnotationProperty) in g


def test_products_and_decisions():
    g = _module()
    products = set(g.subjects(RDFS.subClassOf, DFO.DoctrinalProduct))
    assert len(products) == 27
    assert all(g.value(p, IS_ARTIFACT_TYPE) == Literal(True) for p in products)
    assert all(str(g.value(p, SKOS.scopeNote)).startswith("CCO category: ") for p in products)
    supers = lambda c: set(g.objects(c, RDFS.subClassOf))
    assert CCO.ont00000974 in supers(DFO.MasterAirAttackPlan)                     # Plan
    assert {CCO.ont00000553, CCO.ont00002007} <= supers(DFO.NoStrikeList)          # Process Prohibition, List
    assert {CCO.ont00000686, CCO.ont00002007} <= supers(DFO.JointIntegratedPrioritizedTargetList)
    assert {CCO.ont00000853, CCO.ont00002043} <= supers(DFO.MissionReport)         # Descriptive, Report
    assert CCO.ont00001069 in supers(DFO.CommonTacticalPicture)                    # Representational
    # R3.3: the producing process has the product as output
    assert DFO.AirTaskingOrder in _somes(g, DFO.ProduceAirTaskingOrder, HAS_OUTPUT)
    assert DFO.AirspaceControlPlan in _somes(g, DFO.ManageAirspace, HAS_OUTPUT)
    # a decision's agent is a node, or a bearer of a role
    [bearer] = _somes(g, DFO.ApproveJIPTL, HAS_AGENT)
    assert g.value(bearer, OWL.onProperty) == BEARER_OF
    assert g.value(bearer, OWL.someValuesFrom) == DFO.JointForceCommanderRole
    assert _somes(g, DFO.ApproveAirspaceControlOrder, HAS_AGENT) == {DFO.C2PlanningTeam}
    assert _somes(g, DFO.ApproveMasterAirAttackPlan, INFORMED_BY) == {
        DFO.MasterAirAttackPlan, DFO.JointIntegratedPrioritizedTargetList, DFO.AirOperationsDirective}


def test_check_reports_bad_products():
    products = [Product("P", "musing", "plan", "scroll", "p", "", "Nowhere", "", "", "", ""),
                Product("Q", "descriptive", "plan", "", "q", "", "", "x", "r", "", "d")]
    decisions = [Decision("D", "d", "Ghost", "", "Nothing", "x", "", "d"),
                 Decision("E", "e", "", "", "", "x", "", "e")]
    problems = check_products(products, decisions, [], [], [], [])
    assert "P: unknown category 'musing'" in problems and "P: unknown form 'scroll'" in problems
    assert "P: produced_by Nowhere is not a process" in problems and "P: no rationale" in problems
    assert "Q: plan is prescriptive, not descriptive" in problems
    assert "D: agent_role Ghost is not a role" in problems and "D: informed_by Nothing is not a product" in problems
    assert "E: no agent" in problems and "E: informed by nothing" in problems


def test_check_reports_bad_stages():
    stages = [Stage("S", "2", "s", "Nothing", "", "", "")]
    problems = check_stages(stages, [])
    assert "air tasking cycle: stages must be numbered 1 to 6" in problems
    assert "S: part Nothing is not a process" in problems
    assert "S: no definition" in problems and "S: no citation" in problems


def test_every_node_is_the_agent_of_a_process():
    """R2.3, through the catalog check: drop the only process of a node and the check names it."""
    nodes, roles = load()
    processes = [p for p in load_processes() if p.id != "DevelopMasterAirAttackPlan"]
    problems = check(nodes, roles, processes, load_authorities())
    assert problems == ["MasterAirAttackPlanTeam: agent of no doctrine process (R2.3)"]
    # a DCGS unit is covered through PED unit, the node it is a kind of
    assert not any(p.startswith("DCGSUnit") for p in problems)


def test_check_reports_bad_process_rows():
    nodes = [Row("A", "A", "", "", "x", "", "division", "", "Ghost")]
    procs = [Process("P", "dreaming", "p", "A;Nobody", "", "", "")]
    problems = check(nodes, [], procs)
    assert "A: subordinate_to Ghost is not a node" in problems
    assert "P: unknown process kind 'dreaming'" in problems and "P: agent Nobody is not a node" in problems
    assert "P: no definition" in problems and "P: no citation" in problems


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


def test_every_cq_named_by_the_doctrine_layer_is_registered():
    """Task 2.6 / R6.4: each dfo: class and property names CQs that exist in cq/register.yaml, and the
    doctrine layer has at least eight CQs (R10.1)."""
    import re

    import yaml

    from aoc_dfo import REPO_ROOT

    register = yaml.safe_load((REPO_ROOT / "cq" / "register.yaml").read_text(encoding="utf-8"))
    doctrine_cqs = {q["id"] for q in register["questions"] if q["layer"] == "doctrine"}
    assert len(doctrine_cqs) >= 8
    g = _module()
    named = set()
    for s, o in g.subject_objects(RDFS.comment):
        if str(s).startswith(str(DFO)) and str(o).startswith("CQ:"):
            named |= set(re.findall(r"CQ-[A-Z]+\d+", str(o)))
    assert named - doctrine_cqs == set()      # no class names an unregistered CQ
    assert doctrine_cqs - named == set()      # every doctrine CQ is needed by some class or property
