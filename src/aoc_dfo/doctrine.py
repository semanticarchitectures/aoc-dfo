"""Doctrine layer: C2 nodes, positions, reporting lines, authority roles, doctrine processes, the air
tasking cycle, doctrinal products and decisions (tasks 2.1 to 2.5; design §3.1 as amended by
Amendments 004 to 007).

Generated from ``catalog/doctrine/c2nodes.csv``, ``roles.csv``, ``authorities.csv``,
``processes.csv``, ``air_tasking_cycle.csv``, ``products.csv`` and ``decisions.csv`` into
``ontology/aoc-doctrine.ttl``.
Doctrinal nodes and positions are classes (Amendment 004 C2): AFMAN 13-1AOC describes every AOC,
so "Combat Plans Division" is a kind of organization; a particular AOC's division is an instance.

A node's ``kind`` is one or more ``;``-separated tokens. Each is a key of ``KIND_CLASS`` (the node is
a subclass of that category) or another node's id (the node is a subclass of that node). Categories
overlap: the AOC is a TACS element, and the JACCE is both air component staff and a liaison element.

A node's ``subordinate_to`` and a process's ``agent`` are ``;``-separated node ids. Several ids make
one union: the ASOC is subordinate to some AOC or JAOC; conducting air surveillance and control has
a CRC or a TAOC as agent. Every node is the agent of at least one process (R2.3), directly or through
a node it is a kind of. Process ``kind`` tokens are keys of ``PROCESS_KIND``.

The six air tasking cycle stages (AFDP 3-60) are ordered by ``bfo:precedes``, stage n to stage n+1,
and each has the processes that happen in it as occurrent parts. The one duration doctrine states
for a part of the cycle (force execution, typically 24 hours) is a ``dfo:typicalDuration``
annotation, not an axiom (Amendment 006).

Each doctrinal product sits under one CCO 2.2 information category by what it does (R3.2; the
rationale is a ``skos:scopeNote``), optionally a more specific CCO class (Plan, Process Regulation,
Process Prohibition), and, where doctrine makes the form plain, a CCO form class (Report, List). The
processes that produce it have it as ``cco:has_output`` (R3.3). Decisions have as agent a C2 node or
a bearer of a role, and ``dfo:informedBy`` the products that feed them (Amendment 007).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SKOS, XSD

from . import DFO_NS, REPO_ROOT
from .provenance import SOURCE_BASE

DFO = Namespace(DFO_NS)
CCO = Namespace("https://www.commoncoreontologies.org/")
OBO = Namespace("http://purl.obolibrary.org/obo/")

ORGANIZATION = CCO.ont00001180                 # Organization
ORG_MEMBER_ROLE = CCO.ont00000175              # Organization Member Role
HAS_ORG_CONTEXT = CCO.ont00001992              # has organizational context
PART_OF = OBO.BFO_0000176                      # continuant part of
PLANNED_ACT = CCO.ont00000228                  # Planned Act
HAS_AGENT = CCO.ont00001833                    # has agent
AUTHORITY_ROLE = CCO.ont00000187               # Authority Role
SUBORDINATE_TO = DFO.subordinateTo
HAS_OCCURRENT_PART = OBO.BFO_0000117           # has occurrent part
PRECEDES = OBO.BFO_0000063                     # precedes
TYPICAL_DURATION = DFO.typicalDuration
ICE = CCO.ont00000958                          # Information Content Entity
HAS_OUTPUT = CCO.ont00001986                   # has output
BEARER_OF = OBO.BFO_0000196                    # bearer of
INFORMED_BY = DFO.informedBy
IS_ARTIFACT_TYPE = DFO.isInformationArtifactType
PRODUCT_CATEGORY = {"prescriptive": CCO.ont00000965, "descriptive": CCO.ont00000853,
                    "designative": CCO.ont00000686, "representational": CCO.ont00001069}
PRODUCT_CCO_CLASS = {"plan": CCO.ont00000974, "regulation": CCO.ont00001324,
                     "prohibition": CCO.ont00000553}
PRODUCT_FORM = {"report": CCO.ont00002043, "list": CCO.ont00002007}

CATALOG = REPO_ROOT / "catalog" / "doctrine"
DESIGN = SOURCE_BASE + "AOC-DFO-DES-1.1#sec-3.1"

KIND_CLASS = {"node": DFO.C2Node, "division": DFO.AOCDivision, "team": DFO.AOCTeam,
              "cell": DFO.AOCCell, "joint": DFO.JointForceC2Node,
              "staff": DFO.AirComponentStaffElement, "liaison": DFO.LiaisonElement,
              "tacs": DFO.TACSElement, "isr": DFO.ISRNode, "component": DFO.ComponentAirC2Node}
KIND_WORD = {"division": "AOC division", "team": "AOC team", "cell": "AOC cell"}
# Categories of node outside the AOC (task 2.2); their members answer CQ-D4.
EXTERNAL = ("joint", "staff", "liaison", "tacs", "isr", "component")

PROCESS_KIND = {"planning": DFO.PlanningProcess, "tasking": DFO.TaskingProcess,
                "execution": DFO.ExecutionMonitoringProcess, "coordination": DFO.CoordinationProcess,
                "assessment": DFO.AssessmentProcess, "reporting": DFO.ReportingProcess,
                "intelligence": DFO.IntelligenceProcess, "support": DFO.SupportProcess}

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
    ("DoctrineProcess", PLANNED_ACT, "doctrine process",
     "A Planned Act that doctrine prescribes for the command and control of air operations: part of "
     "a C2 node's mission, with the node as its agent, or a stage or part of the air tasking cycle. "
     "ENSIM name (DoctrineProcess).", "CQ-D5 CQ-D8",
     ("AFMAN-13-1AOCV3#para-2.1", "AFMAN-13-1AOCV3#para-2.3", "AFDP-3-60#ch3-targeting-and-the-air-tasking-cycle-p1")),
    ("PlanningProcess", DFO.DoctrineProcess, "planning process",
     "A doctrine process that develops strategy, plans, guidance or schemes of maneuver for future "
     "operations.", "CQ-D5", ("AFMAN-13-1AOCV3#para-2.1", "JP-3-30-2019#III-3.b")),
    ("TaskingProcess", DFO.DoctrineProcess, "tasking process",
     "A doctrine process that produces or disseminates orders assigning missions, assets or airspace "
     "to forces. ENSIM function Tasking.", "CQ-D5", ("AFMAN-13-1AOCV3#para-4.5.5", "AFMAN-13-1AOCV3#para-2.3.8")),
    ("ExecutionMonitoringProcess", DFO.DoctrineProcess, "execution monitoring process",
     "A doctrine process that monitors operations as they are executed and directs, controls or "
     "adjusts forces during execution. ENSIM function ExecutionMonitoring.", "CQ-D5",
     ("AFMAN-13-1AOCV3#para-2.3.6", "AFDP-3-0.1#ch3-aoc-organization-p5")),
    ("CoordinationProcess", DFO.DoctrineProcess, "coordination process",
     "A doctrine process that integrates, synchronizes or deconflicts one node's or component's "
     "operations with another's. ENSIM function Coordination.", "CQ-D5",
     ("AFMAN-13-1AOCV3#para-8.2", "JP-3-30-2019#II-8.b")),
    ("AssessmentProcess", DFO.DoctrineProcess, "assessment process",
     "A doctrine process that measures the effects or progress of operations against objectives.",
     "CQ-D5", ("AFMAN-13-1AOCV3#para-3.5.4", "AFMAN-13-1AOCV3#para-2.1")),
    ("ReportingProcess", DFO.DoctrineProcess, "reporting process",
     "A doctrine process that collects, manages or disseminates reports on operations. ENSIM "
     "function Reporting.", "CQ-D5", ("AFMAN-13-1AOCV3#para-8.4", "AFMAN-13-1AOCV3#para-6.5.2.8")),
    ("IntelligenceProcess", DFO.DoctrineProcess, "intelligence process",
     "A doctrine process that plans collection, or analyzes, produces or disseminates intelligence.",
     "CQ-D5", ("AFMAN-13-1AOCV3#para-2.3.7", "AFDP-3-0.1#ch3-aoc-organization-p4")),
    ("SupportProcess", DFO.DoctrineProcess, "support process",
     "A doctrine process that provides personnel, logistics, communications, weather, information "
     "management or other support that other processes depend on.", "CQ-D5",
     ("AFMAN-13-1AOCV3#para-8.1", "AFDP-3-0.1#ch3-affor-and-aoc-staff-p3")),
    ("AirTaskingCycle", DFO.DoctrineProcess, "air tasking cycle",
     "A doctrine process, constrained by time, that focuses air efforts on operational requirements "
     "through six stages, from objectives, effects, and guidance to assessment, and produces one ATO "
     "for an execution period.", "CQ-D8",
     ("AFDP-3-60#ch3-targeting-and-the-air-tasking-cycle-p1", "AFDP-3-60#ch3-targeting-and-the-air-tasking-cycle-p2",
      "JP-3-30-2019#III-6.b", "JP-3-30-2019#III-6.e", "AFMAN-13-1AOCV3#fig-2.1-transcribed")),
    ("AirTaskingCycleStage", DFO.DoctrineProcess, "air tasking cycle stage",
     "A doctrine process that is one of the six stages of an air tasking cycle.", "CQ-D8",
     ("AFDP-3-60#ch3-targeting-and-the-air-tasking-cycle-p2", "JP-3-30-2019#III-6.e")),
    ("ForceExecution", DFO.DoctrineProcess, "force execution",
     "A doctrine process in which combat units execute an ATO during its execution period, engaging "
     "targets and creating effects; the second part of stage 5 of the air tasking cycle.", "CQ-D8",
     ("AFDP-3-60#ch3-stage-5-execution-planning-and-force-execution-p1", "JP-3-30-2019#III-6.b")),
    ("DoctrinalProduct", ICE, "doctrinal product",
     "An Information Content Entity that doctrine names as a product of air operations planning, "
     "execution or assessment, such as an order, plan, target list or report.", "CQ-D9 CQ-D10",
     ("AFMAN-13-1AOCV3#para-2.3.5", "AFDP-3-0.1#ch3-aoc-organization-p6", "AFMAN-13-1AOCV3#fig-2.1-transcribed")),
    ("Decision", PLANNED_ACT, "decision",
     "A Planned Act in which an agent with the authority to do so chooses or approves a course of "
     "action or a product, informed by the products that feed it. ENSIM name (Decision).", "CQ-D11",
     ("AFDP-3-60#ch3-stage-2-target-development-p2", "AFMAN-13-1AOCV3#para-3.4.2",
      "AFMAN-13-1AOCV3#para-4.5.1.11")),
]

# Notes on upper classes: what doctrine says about timing that is not an axiom (Amendment 006 C2).
UPPER_NOTES = {
    "AirTaskingCycle": (
        "JP 3-30 (2019) III-6.c: a 72-hour cycle from objectives, effects, and guidance to the start of "
        "ATO execution is 'fairly standard'; precise time frames are set in the JFC's OPLAN or the "
        "JFACC's JAOP. AFMAN 13-1AOC Vol 3 para 2.3.3.10.7 and AFDP 3-60: five ATOs are in planning, "
        "execution or assessment at any time. AFMAN Figure 2.4 gives a representative timeline from "
        "H-108 to H-0."),
    "ForceExecution": "Typically 24 hours (AFDP 3-60); normally 24 hours (JP 3-30 III-6.b).",
}
# dfo:typicalDuration values (Amendment 006 C1): class -> (xsd:duration, anchors)
TYPICAL_DURATIONS = {
    "ForceExecution": ("PT24H", ("AFDP-3-60#ch3-stage-5-execution-planning-and-force-execution-p1",
                                 "JP-3-30-2019#III-6.b")),
}
INFORMED_BY_DEF = (
    "x informed by y: x is a decision and y is an information content entity that the decision's "
    "agent takes into account in making it. Mirrors ENSIM's informedBy, which lists participants.")
INFORMED_BY_SOURCES = ("AFDP-3-60#ch3-stage-2-target-development-p2", "AFMAN-13-1AOCV3#para-5.5.1")
IS_ARTIFACT_TYPE_DEF = (
    "True of a class of information content entity whose instances can be carried in a mission-thread "
    "transmission step (design §3.6). A flag, not a metaclass (R13.2).")
TYPICAL_DURATION_DEF = (
    "The length of time that doctrine says a process of this kind typically or normally takes. A "
    "doctrinal norm, not a constraint on every instance; actual time frames are set in plans and "
    "orders.")

# dfo:subordinateTo (Amendment 005 C2): CCO 2.2 relates roles, not organizations, by subordination.
SUBORDINATE_TO_DEF = (
    "x subordinate to y: x is a C2 node that doctrine places under the direction of the C2 node y. "
    "Shorthand for the CCO pattern in which a role borne by x is subordinate role to a role borne by y.")
SUBORDINATE_TO_SOURCES = ("JP-3-30-2019#II-5.b.3", "JP-3-30-2019#II-5.b.3.a",
                          "AFDP-3-0.1#ch3-theater-air-control-system-ground-elements-p13",
                          "JP-3-30-2019#II-5.e.2")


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
    subordinate_to: str = ""


@dataclass(frozen=True)
class Process:
    id: str
    kind: str
    label: str
    agent: str
    citation: str
    note: str
    definition: str


@dataclass(frozen=True)
class Stage:
    id: str
    stage: str
    label: str
    parts: str
    citation: str
    note: str
    definition: str


@dataclass(frozen=True)
class Product:
    id: str
    category: str
    cco_class: str
    form: str
    label: str
    alt_label: str
    produced_by: str
    citation: str
    rationale: str
    note: str
    definition: str


@dataclass(frozen=True)
class Decision:
    id: str
    label: str
    agent_role: str
    agent_node: str
    informed_by: str
    citation: str
    note: str
    definition: str


@dataclass(frozen=True)
class Authority:
    id: str
    label: str
    alt_label: str
    citation: str
    note: str
    definition: str


def load(catalog: Path = CATALOG) -> tuple[list[Row], list[Row]]:
    with (catalog / "c2nodes.csv").open(encoding="utf-8", newline="") as f:
        nodes = [Row(r["id"], r["label"], r["alt_label"], r["part_of"], r["citation"], r["note"],
                     r["kind"], r.get("definition", ""), r.get("subordinate_to", ""))
                 for r in csv.DictReader(f)]
    with (catalog / "roles.csv").open(encoding="utf-8", newline="") as f:
        roles = [Row(r["id"], r["label"], r["alt_label"], r["context"], r["citation"], r["note"])
                 for r in csv.DictReader(f)]
    return nodes, roles


def load_processes(catalog: Path = CATALOG) -> list[Process]:
    with (catalog / "processes.csv").open(encoding="utf-8", newline="") as f:
        return [Process(**r) for r in csv.DictReader(f)]


def load_authorities(catalog: Path = CATALOG) -> list[Authority]:
    with (catalog / "authorities.csv").open(encoding="utf-8", newline="") as f:
        return [Authority(**r) for r in csv.DictReader(f)]


def load_stages(catalog: Path = CATALOG) -> list[Stage]:
    with (catalog / "air_tasking_cycle.csv").open(encoding="utf-8", newline="") as f:
        return sorted((Stage(**r) for r in csv.DictReader(f)), key=lambda s: int(s.stage))


def load_products(catalog: Path = CATALOG) -> list[Product]:
    with (catalog / "products.csv").open(encoding="utf-8", newline="") as f:
        return [Product(**r) for r in csv.DictReader(f)]


def load_decisions(catalog: Path = CATALOG) -> list[Decision]:
    with (catalog / "decisions.csv").open(encoding="utf-8", newline="") as f:
        return [Decision(**r) for r in csv.DictReader(f)]


def check_products(products: list[Product], decisions: list[Decision], processes: list[Process],
                   nodes: list[Row], roles: list[Row], authorities: list[Authority]) -> list[str]:
    """Each product has a known category, specific class and form, a rationale, a definition and
    citations, and known producing processes; each decision has one or more known agents and the
    products that inform it."""
    problems = []
    process_ids, product_ids = {p.id for p in processes}, {p.id for p in products}
    node_ids = {n.id for n in nodes}
    role_ids = {r.id for r in roles} | {a.id for a in authorities}
    for p in products:
        if p.category not in PRODUCT_CATEGORY:
            problems.append(f"{p.id}: unknown category {p.category!r}")
        if p.cco_class and p.cco_class not in PRODUCT_CCO_CLASS:
            problems.append(f"{p.id}: unknown CCO class {p.cco_class!r}")
        if p.cco_class and p.category != "prescriptive":
            problems.append(f"{p.id}: {p.cco_class} is prescriptive, not {p.category}")
        if p.form and p.form not in PRODUCT_FORM:
            problems.append(f"{p.id}: unknown form {p.form!r}")
        problems += [f"{p.id}: produced_by {x} is not a process" for x in ids_of(p.produced_by)
                     if x not in process_ids]
        for field in ("rationale", "definition", "citation"):
            if not getattr(p, field).split():
                problems.append(f"{p.id}: no {field}")
    for d in decisions:
        agents = ids_of(d.agent_role) + ids_of(d.agent_node)
        if not agents:
            problems.append(f"{d.id}: no agent")
        problems += [f"{d.id}: agent_role {x} is not a role" for x in ids_of(d.agent_role)
                     if x not in role_ids]
        problems += [f"{d.id}: agent_node {x} is not a node" for x in ids_of(d.agent_node)
                     if x not in node_ids]
        if not ids_of(d.informed_by):
            problems.append(f"{d.id}: informed by nothing")
        problems += [f"{d.id}: informed_by {x} is not a product" for x in ids_of(d.informed_by)
                     if x not in product_ids]
        for field in ("definition", "citation"):
            if not getattr(d, field).split():
                problems.append(f"{d.id}: no {field}")
    return problems


def check_stages(stages: list[Stage], processes: list[Process]) -> list[str]:
    """Six stages numbered 1 to 6, each cited and defined, whose parts are known processes."""
    problems = []
    if [s.stage for s in stages] != [str(i) for i in range(1, 7)]:
        problems.append("air tasking cycle: stages must be numbered 1 to 6")
    known = {p.id for p in processes} | {name for name, *_ in UPPER}
    for s in stages:
        for part in ids_of(s.parts) or ["(none)"]:
            if part not in known:
                problems.append(f"{s.id}: part {part} is not a process")
        if not s.definition:
            problems.append(f"{s.id}: no definition")
        if not s.citation.split():
            problems.append(f"{s.id}: no citation")
    return problems


def ids_of(field: str) -> list[str]:
    return [x.strip() for x in field.split(";") if x.strip()]


def check(nodes: list[Row], roles: list[Row], processes: list[Process] = (),
          authorities: list[Authority] = ()) -> list[str]:
    """Problems with the catalog: unknown parents, kinds or agents, duplicate ids, missing citations,
    and (when processes are given) nodes that are the agent of no process (R2.3)."""
    problems = []
    ids = [r.id for r in nodes + roles] + [p.id for p in processes] + [a.id for a in authorities]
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
        for s in ids_of(n.subordinate_to):
            if s not in node_ids:
                problems.append(f"{n.id}: subordinate_to {s} is not a node")
    for r in roles:
        if r.parent not in node_ids:
            problems.append(f"{r.id}: context {r.parent} is not a node")
    for p in processes:
        for k in ids_of(p.kind) or ["(none)"]:
            if k not in PROCESS_KIND:
                problems.append(f"{p.id}: unknown process kind {k!r}")
        for a in ids_of(p.agent) or ["(none)"]:
            if a not in node_ids:
                problems.append(f"{p.id}: agent {a} is not a node")
        if not p.definition:
            problems.append(f"{p.id}: no definition")
    for a in authorities:
        if not a.definition:
            problems.append(f"{a.id}: no definition")
    for r in [*nodes, *roles, *processes, *authorities]:
        if not r.citation.split():
            problems.append(f"{r.id}: no citation")
    if processes:
        agents = {a for p in processes for a in ids_of(p.agent)}
        by_id = {n.id: n for n in nodes}

        def covered(nid: str, seen=()) -> bool:
            return nid in agents or any(k in by_id and k not in seen and covered(k, (*seen, nid))
                                        for k in kinds(by_id[nid]))
        problems += [f"{n.id}: agent of no doctrine process (R2.3)" for n in nodes if not covered(n.id)]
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


def _union(g: Graph, members: list[URIRef]) -> URIRef | BNode:
    if len(members) == 1:
        return members[0]
    u = BNode()
    g.add((u, RDF.type, OWL.Class))
    lst = BNode()
    Collection(g, lst, members)
    g.add((u, OWL.unionOf, lst))
    return u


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
    processes, authorities = load_processes(catalog), load_authorities(catalog)
    stages = load_stages(catalog)
    products, decisions = load_products(catalog), load_decisions(catalog)
    problems = (check(nodes, roles, processes, authorities) + check_stages(stages, processes)
                + check_products(products, decisions, processes, nodes, roles, authorities))
    if problems:
        raise ValueError("doctrine catalog:\n  " + "\n  ".join(problems))
    g = Graph()
    for prefix, ns in (("dfo", DFO), ("cco", CCO), ("obo", OBO), ("skos", SKOS),
                       ("dcterms", DCTERMS)):
        g.bind(prefix, ns)
    for name, parent, label, definition, cqs, anchors in UPPER:
        cls = DFO[name]
        _annotate(g, cls, label, "", definition, [DESIGN] + [SOURCE_BASE + a for a in anchors], cqs,
                  UPPER_NOTES.get(name, ""))
        g.add((cls, RDFS.subClassOf, parent))
    g.add((TYPICAL_DURATION, RDF.type, OWL.AnnotationProperty))
    g.add((TYPICAL_DURATION, RDFS.label, Literal("typical duration", lang="en")))
    g.add((TYPICAL_DURATION, SKOS.definition, Literal(TYPICAL_DURATION_DEF, lang="en")))
    g.add((TYPICAL_DURATION, RDFS.comment, Literal("CQ: CQ-D8", lang="en")))
    g.add((TYPICAL_DURATION, RDFS.range, XSD.duration))
    for name, (value, anchors) in TYPICAL_DURATIONS.items():
        g.add((DFO[name], TYPICAL_DURATION, Literal(value, datatype=XSD.duration)))
        for a in anchors:
            g.add((TYPICAL_DURATION, DCTERMS.source, URIRef(SOURCE_BASE + a)))
    g.add((TYPICAL_DURATION, DCTERMS.source, URIRef(DESIGN)))
    g.add((INFORMED_BY, RDF.type, OWL.ObjectProperty))
    g.add((INFORMED_BY, RDFS.label, Literal("informed by", lang="en")))
    g.add((INFORMED_BY, SKOS.definition, Literal(INFORMED_BY_DEF, lang="en")))
    g.add((INFORMED_BY, RDFS.comment, Literal("CQ: CQ-D11", lang="en")))
    g.add((INFORMED_BY, RDFS.domain, DFO.Decision))
    g.add((INFORMED_BY, RDFS.range, ICE))
    for c in [DESIGN] + [SOURCE_BASE + a for a in INFORMED_BY_SOURCES]:
        g.add((INFORMED_BY, DCTERMS.source, URIRef(c)))
    g.add((IS_ARTIFACT_TYPE, RDF.type, OWL.AnnotationProperty))
    g.add((IS_ARTIFACT_TYPE, RDFS.label, Literal("is information artifact type", lang="en")))
    g.add((IS_ARTIFACT_TYPE, SKOS.definition, Literal(IS_ARTIFACT_TYPE_DEF, lang="en")))
    g.add((IS_ARTIFACT_TYPE, RDFS.comment, Literal("CQ: CQ-D9", lang="en")))
    g.add((IS_ARTIFACT_TYPE, RDFS.range, XSD.boolean))
    g.add((IS_ARTIFACT_TYPE, DCTERMS.source, URIRef(SOURCE_BASE + "AOC-DFO-DES-1.1#sec-3.6")))
    g.add((SUBORDINATE_TO, RDF.type, OWL.ObjectProperty))
    g.add((SUBORDINATE_TO, RDFS.label, Literal("subordinate to", lang="en")))
    g.add((SUBORDINATE_TO, SKOS.definition, Literal(SUBORDINATE_TO_DEF, lang="en")))
    g.add((SUBORDINATE_TO, RDFS.comment, Literal("CQ: CQ-D6", lang="en")))
    g.add((SUBORDINATE_TO, RDFS.domain, DFO.C2Node))
    g.add((SUBORDINATE_TO, RDFS.range, DFO.C2Node))
    for c in [DESIGN] + [SOURCE_BASE + a for a in SUBORDINATE_TO_SOURCES]:
        g.add((SUBORDINATE_TO, DCTERMS.source, URIRef(c)))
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
        if n.subordinate_to:
            _some(g, cls, SUBORDINATE_TO, _union(g, [DFO[s] for s in ids_of(n.subordinate_to)]))
    for r in roles:
        cls = DFO[r.id]
        _annotate(g, cls, r.label + " role", r.alt_label,
                  f"A role borne by the person who fills the {r.label} position in "
                  f"{_a(labels[r.parent])}.", r.citation.split(), "CQ-D3", r.note)
        g.add((cls, RDFS.subClassOf, DFO.Role))
        _some(g, cls, HAS_ORG_CONTEXT, DFO[r.parent])
    for a in authorities:
        cls = DFO[a.id]
        _annotate(g, cls, a.label + " role", a.alt_label, a.definition, a.citation.split(), "CQ-D7",
                  a.note)
        g.add((cls, RDFS.subClassOf, AUTHORITY_ROLE))
    for p in processes:
        cls = DFO[p.id]
        _annotate(g, cls, p.label, "", p.definition, p.citation.split(), "CQ-D5", p.note)
        for k in ids_of(p.kind):
            g.add((cls, RDFS.subClassOf, PROCESS_KIND[k]))
        _some(g, cls, HAS_AGENT, _union(g, [DFO[a] for a in ids_of(p.agent)]))
    for i, s in enumerate(stages):
        cls = DFO[s.id]
        _annotate(g, cls, s.label, "", s.definition, s.citation.split(), "CQ-D8", s.note)
        g.add((cls, RDFS.subClassOf, DFO.AirTaskingCycleStage))
        _some(g, DFO.AirTaskingCycle, HAS_OCCURRENT_PART, cls)
        for part in ids_of(s.parts):
            _some(g, cls, HAS_OCCURRENT_PART, DFO[part])
        if i + 1 < len(stages):
            _some(g, cls, PRECEDES, DFO[stages[i + 1].id])
    for p in products:
        cls = DFO[p.id]
        _annotate(g, cls, p.label, p.alt_label, p.definition, p.citation.split(), "CQ-D9 CQ-D10",
                  p.note)
        g.add((cls, SKOS.scopeNote, Literal("CCO category: " + p.rationale, lang="en")))
        g.add((cls, IS_ARTIFACT_TYPE, Literal(True)))
        g.add((cls, RDFS.subClassOf, DFO.DoctrinalProduct))
        g.add((cls, RDFS.subClassOf, PRODUCT_CCO_CLASS.get(p.cco_class, PRODUCT_CATEGORY[p.category])))
        if p.form:
            g.add((cls, RDFS.subClassOf, PRODUCT_FORM[p.form]))
        for producer in ids_of(p.produced_by):
            _some(g, DFO[producer], HAS_OUTPUT, cls)
    for d in decisions:
        cls = DFO[d.id]
        _annotate(g, cls, d.label, "", d.definition, d.citation.split(), "CQ-D11", d.note)
        g.add((cls, RDFS.subClassOf, DFO.Decision))
        agents = [DFO[n] for n in ids_of(d.agent_node)]
        for role in ids_of(d.agent_role):
            bearer = BNode()
            g.add((bearer, RDF.type, OWL.Restriction))
            g.add((bearer, OWL.onProperty, BEARER_OF))
            g.add((bearer, OWL.someValuesFrom, DFO[role]))
            agents.append(bearer)
        _some(g, cls, HAS_AGENT, _union(g, agents))
        for product in ids_of(d.informed_by):
            _some(g, cls, INFORMED_BY, DFO[product])
    return g
