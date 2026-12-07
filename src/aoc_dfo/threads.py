"""Mission-thread layer (tasks 9.1 to 9.3; R13; design §3.6; Amendment 014).

Three generated files:

- ``ontology/aoc-threads.ttl``: ``dfo:MissionThreadScenario`` and ``dfo:TransmissionStep`` (Descriptive
  ICEs, MD-1), ``dfo:EndpointRole`` (a BFO role) with one subclass per endpoint in
  ``catalog/threads/endpoints.csv`` (``inheres in some <bearer>``), ``dfo:Task`` (a Planned Act, MD-2),
  the ``dfo:step*`` and ``dfo:realizesFlow`` annotation properties, ``dfo:stepOrder``,
  ``dfo:fallbackFor`` and ``dfo:variantOf``. ``dfo:CommunicationChannel`` and its subclasses are in
  ``aoc-flows`` (Amendment 012 C6).
- ``data/threads/scenarios.ttl``: the scenarios in ``data/threads/scenarios.yaml``. Scenarios and steps
  are individuals (documents an analyst wrote); what a step is about is named by class, through the
  annotation properties (punning), so no hypothetical aircraft or ATO is asserted to exist. A step is a
  continuant part of its scenario (``obo:BFO_0000176``).
- ``shapes/threads.ttl``: the step and scenario shapes (task 9.2): required properties, one order per
  step and no two steps of a scenario with the same order, a fallback in its own scenario, and a
  SHACL-SPARQL check that each ``dfo:step*`` reference is a subclass of its root (R13.4).
"""

from __future__ import annotations

import csv
from pathlib import Path

import yaml
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SH, SKOS, XSD

from . import REPO_ROOT
from .doctrine import CCO, DFO, OBO, PLANNED_ACT, load, load_decisions
from .flows import load_channels, load_flows
from .messages import _bind, _some, _term, load as load_messages
from .provenance import SOURCE_BASE

ENDPOINTS = REPO_ROOT / "catalog" / "threads" / "endpoints.csv"
SCENARIOS = REPO_ROOT / "data" / "threads" / "scenarios.yaml"
DATA_OUT = REPO_ROOT / "data" / "threads" / "scenarios.ttl"
SHAPES_OUT = REPO_ROOT / "shapes" / "threads.ttl"
DESIGN = SOURCE_BASE + "AOC-DFO-DES-1.1#sec-3.6"
DESCRIPTIVE_ICE = CCO.ont00000853
ROLE = OBO.BFO_0000023
INHERES_IN = OBO.BFO_0000197
PART_OF = OBO.BFO_0000176
THR = Namespace("https://w3id.org/aoc-dfo/data/threads/")
DFOSH = "https://w3id.org/aoc-dfo/shapes/threads#"

MD4 = ("No public source describes an endpoint role for an unmanned platform or an unmanned "
       "mission-planning system exchanging with the AOC (open question MD-4). CQ-T6 reports this gap.")

CLASSES = [
    ("MissionThreadScenario", DESCRIPTIVE_ICE, "mission thread scenario",
     "A descriptive information content entity that describes a hypothetical mission thread: what "
     "would move, over what, between whom, in order. Not a plan (MD-1).", "CQ-T1 CQ-T3"),
    ("TransmissionStep", DESCRIPTIVE_ICE, "transmission step",
     "A descriptive information content entity, part of a mission thread scenario, that describes one "
     "hop: an information artifact type sent over a channel type from one endpoint role to another, "
     "following a decision.", "CQ-T1 CQ-T2 CQ-T3 CQ-T4 CQ-T5"),
    ("EndpointRole", ROLE, "endpoint role",
     "A role borne by a C2 node or a platform in virtue of which it sends or receives transmissions in "
     "a mission thread.", "CQ-T1 CQ-T4 CQ-T6"),
    ("Task", PLANNED_ACT, "task",
     "A planned act that is tasked to a unit or C2 node, from which a mission-thread step may follow "
     "(MD-2: the act tasked, not the tasking content).", "CQ-T4"),
]
ANNOTATIONS = [
    ("stepArtifactType", "step artifact type",
     "The information artifact type a transmission step carries: a class flagged "
     "dfo:isInformationArtifactType true.", "CQ-T1 CQ-T4"),
    ("stepChannelType", "step channel type",
     "The channel type a transmission step goes over: a subclass of dfo:CommunicationChannel.",
     "CQ-T1 CQ-T3"),
    ("stepFromDecision", "step from decision",
     "The decision or task a transmission step follows: a subclass of dfo:Decision or dfo:Task.",
     "CQ-T4"),
    ("stepSenderRole", "step sender role",
     "The endpoint role that sends in a transmission step: a subclass of dfo:EndpointRole.",
     "CQ-T1 CQ-T6"),
    ("stepReceiverRole", "step receiver role",
     "The endpoint role that receives in a transmission step: a subclass of dfo:EndpointRole.",
     "CQ-T1 CQ-T4 CQ-T6"),
    ("realizesFlow", "realizes flow",
     "The doctrinal data flow a transmission step realizes: a subclass of dfo:DataFlow.",
     "CQ-T2 CQ-T5"),
]


def load_endpoints(path: Path = ENDPOINTS) -> list[dict]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_scenarios(path: Path = SCENARIOS) -> list[dict]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))["scenarios"]


def _bearer(b: str) -> URIRef:
    return CCO[b.removeprefix("cco:")] if b.startswith("cco:") else DFO[b]


def threads_graph() -> Graph:
    g = Graph()
    _bind(g)
    for name, parent, label, definition, cq in CLASSES:
        _term(g, DFO[name], OWL.Class, label, definition, [DESIGN], cq)
        g.add((DFO[name], RDFS.subClassOf, parent))
    g.add((DFO.EndpointRole, SKOS.editorialNote, Literal(MD4, lang="en")))
    for name, label, definition, cq in ANNOTATIONS:
        _term(g, DFO[name], OWL.AnnotationProperty, label, definition, [DESIGN], cq)
    _term(g, DFO.stepOrder, OWL.DatatypeProperty, "step order",
          "The position of a transmission step within its scenario, from 1.", [DESIGN], "CQ-T1")
    g.add((DFO.stepOrder, RDFS.domain, DFO.TransmissionStep))
    g.add((DFO.stepOrder, RDFS.range, XSD.positiveInteger))
    _term(g, DFO.fallbackFor, OWL.ObjectProperty, "fallback for",
          "Relates a transmission step to the step it replaces when that step's channel is degraded.",
          [DESIGN], "CQ-T3")
    g.add((DFO.fallbackFor, RDFS.domain, DFO.TransmissionStep))
    g.add((DFO.fallbackFor, RDFS.range, DFO.TransmissionStep))
    _term(g, DFO.variantOf, OWL.ObjectProperty, "variant of",
          "Relates a mission thread scenario to the scenario it varies, such as a degraded variant of a "
          "nominal thread.", [DESIGN], "CQ-T3")
    g.add((DFO.variantOf, RDFS.domain, DFO.MissionThreadScenario))
    g.add((DFO.variantOf, RDFS.range, DFO.MissionThreadScenario))
    for e in load_endpoints():
        cls = DFO[e["id"]]
        _term(g, cls, OWL.Class, e["label"], e["definition"], [DESIGN], "CQ-T1 CQ-T4")
        g.add((cls, RDFS.subClassOf, DFO.EndpointRole))
        _some(g, cls, INHERES_IN, _bearer(e["bearer"]))
    return g


def check(scenarios: list[dict]) -> list[str]:
    nodes, _ = load()
    node_ids = {n.id for n in nodes}
    artifacts = {m.id for m in load_messages()}
    from .doctrine import load_products
    artifacts |= {p.id for p in load_products()}
    channels = {c["id"] for c in load_channels()}
    decisions = {d.id for d in load_decisions()}
    endpoints = {e["id"] for e in load_endpoints()}
    flows = {f.id for f in load_flows()}
    problems = []
    for e in load_endpoints():
        if not e["bearer"].startswith("cco:") and e["bearer"] not in node_ids:
            problems.append(f"endpoints.csv {e['id']}: unknown bearer {e['bearer']}")
    ids = {s["id"] for s in scenarios}
    for s in scenarios:
        if s.get("variant_of") and s["variant_of"] not in ids:
            problems.append(f"{s['id']}: variant of unknown scenario {s['variant_of']}")
        steps = {st["id"] for st in s["steps"]}
        for st in s["steps"]:
            w = f"{s['id']}/{st['id']}"
            for key, known in (("artifact", artifacts), ("channel", channels), ("decision", decisions),
                               ("from", endpoints), ("to", endpoints)):
                if st.get(key) not in known:
                    problems.append(f"{w}: unknown {key} {st.get(key)}")
            if st.get("realizes") and st["realizes"] not in flows:
                problems.append(f"{w}: unknown flow {st['realizes']}")
            if st.get("fallback_for") and st["fallback_for"] not in steps:
                problems.append(f"{w}: fallback for unknown step {st['fallback_for']}")
    return problems


def scenarios_graph(path: Path = SCENARIOS) -> Graph:
    scenarios = load_scenarios(path)
    problems = check(scenarios)
    if problems:
        raise ValueError("thread scenarios:\n  " + "\n  ".join(problems))
    g = Graph()
    for prefix, ns in (("thr", THR), ("dfo", DFO), ("obo", OBO), ("skos", SKOS)):
        g.bind(prefix, ns)
    for s in scenarios:
        sc = THR[s["id"]]
        g.add((sc, RDF.type, OWL.NamedIndividual))
        g.add((sc, RDF.type, DFO.MissionThreadScenario))
        g.add((sc, RDFS.label, Literal(f"SYNTHETIC {s['label']}", lang="en")))
        g.add((sc, SKOS.scopeNote, Literal(s["kind"], lang="en")))
        g.add((sc, DFO.isSynthetic, Literal(True)))
        if s.get("variant_of"):
            g.add((sc, DFO.variantOf, THR[s["variant_of"]]))
        for n, st in enumerate(s["steps"], start=1):
            step = THR[f"{s['id']}-{st['id']}"]
            g.add((step, RDF.type, OWL.NamedIndividual))
            g.add((step, RDF.type, DFO.TransmissionStep))
            g.add((step, RDFS.label, Literal(f"SYNTHETIC {s['label']}, step {n}", lang="en")))
            g.add((step, DFO.isSynthetic, Literal(True)))
            g.add((step, PART_OF, sc))
            g.add((step, DFO.stepOrder, Literal(n, datatype=XSD.positiveInteger)))
            g.add((step, DFO.stepFromDecision, DFO[st["decision"]]))
            g.add((step, DFO.stepArtifactType, DFO[st["artifact"]]))
            g.add((step, DFO.stepChannelType, DFO[st["channel"]]))
            g.add((step, DFO.stepSenderRole, DFO[st["from"]]))
            g.add((step, DFO.stepReceiverRole, DFO[st["to"]]))
            if st.get("realizes"):
                g.add((step, DFO.realizesFlow, DFO[st["realizes"]]))
            if st.get("fallback_for"):
                g.add((step, DFO.fallbackFor, THR[f"{s['id']}-{st['fallback_for']}"]))
    return g


# --- shapes (task 9.2) -------------------------------------------------------------------------

REFERENCE_CHECKS = [  # (annotation property, SPARQL test the value must pass, message)
    ("stepArtifactType", "?value dfo:isInformationArtifactType true",
     "is not an information artifact type (a class flagged dfo:isInformationArtifactType true)"),
    ("stepChannelType", "?value rdfs:subClassOf* dfo:CommunicationChannel",
     "is not a subclass of dfo:CommunicationChannel"),
    ("stepFromDecision", "{ ?value rdfs:subClassOf* dfo:Decision } UNION { ?value rdfs:subClassOf* dfo:Task }",
     "is not a subclass of dfo:Decision or dfo:Task"),
    ("stepSenderRole", "?value rdfs:subClassOf* dfo:EndpointRole", "is not a subclass of dfo:EndpointRole"),
    ("stepReceiverRole", "?value rdfs:subClassOf* dfo:EndpointRole", "is not a subclass of dfo:EndpointRole"),
    ("realizesFlow", "?value rdfs:subClassOf+ dfo:DataFlow", "is not a subclass of dfo:DataFlow"),
]


def _prop(g: Graph, shape, path, **kw) -> BNode:
    p = BNode()
    g.add((shape, SH.property, p))
    g.add((p, SH.path, path))
    for k, v in kw.items():
        g.add((p, SH[k] if k in ("class", "in") else getattr(SH, k), v))
    return p


def _sparql(g: Graph, shape, prefixes, select: str, message: str) -> None:
    c = BNode()
    g.add((shape, SH.sparql, c))
    g.add((c, RDF.type, SH.SPARQLConstraint))
    g.add((c, SH.prefixes, prefixes))
    g.add((c, SH.select, Literal(select)))
    g.add((c, SH.message, Literal(message, lang="en")))


def shapes_graph() -> Graph:
    g = Graph()
    for prefix, ns in (("sh", str(SH)), ("dfo", str(DFO)), ("obo", str(OBO)), ("dfosh", DFOSH),
                       ("dcterms", str(DCTERMS)), ("xsd", str(XSD))):
        g.bind(prefix, ns)
    prefixes = URIRef(DFOSH + "prefixes")
    for pfx, ns in (("dfo", str(DFO)), ("obo", str(OBO)), ("rdfs", str(RDFS))):
        d = BNode()
        g.add((prefixes, SH.declare, d))
        g.add((d, SH.prefix, Literal(pfx)))
        g.add((d, SH.namespace, Literal(ns, datatype=XSD.anyURI)))

    step = URIRef(DFOSH + "TransmissionStepShape")
    g.add((step, RDF.type, SH.NodeShape))
    g.add((step, SH.targetClass, DFO.TransmissionStep))
    g.add((step, RDFS.label, Literal("transmission step shape", lang="en")))
    g.add((step, DCTERMS.source, URIRef(DESIGN)))
    g.add((step, SH.description, Literal(
        "R13.3: a step states its order, scenario, artifact type, channel type, decision, and sender and "
        "receiver endpoint roles, by reference to classes. R13.4: each reference is checked against its "
        "root class.", lang="en")))
    one = {"minCount": Literal(1), "maxCount": Literal(1)}
    _prop(g, step, DFO.stepOrder, datatype=XSD.positiveInteger, **one,
          message=Literal("A step has exactly one positive integer order.", lang="en"))
    _prop(g, step, PART_OF, **{"class": DFO.MissionThreadScenario}, **one,
          message=Literal("A step is part of exactly one mission thread scenario.", lang="en"))
    for name, *_ in ANNOTATIONS:
        kw = {"maxCount": Literal(1)} if name == "realizesFlow" else one
        _prop(g, step, DFO[name], nodeKind=SH.IRI, **kw,
              message=Literal(f"A step has {'at most' if name == 'realizesFlow' else 'exactly'} one "
                              f"dfo:{name}, an IRI.", lang="en"))
    _prop(g, step, DFO.fallbackFor, **{"class": DFO.TransmissionStep}, maxCount=Literal(1),
          message=Literal("A fallback step replaces at most one other step.", lang="en"))
    for name, test, problem in REFERENCE_CHECKS:
        _sparql(g, step, prefixes,
                f"SELECT $this ?value WHERE {{ $this dfo:{name} ?value . FILTER NOT EXISTS {{ {test} }} }}",
                f"dfo:{name} value {{?value}} {problem}.")
    _sparql(g, step, prefixes,
            "SELECT $this ?value WHERE { $this obo:BFO_0000176 ?s ; dfo:stepOrder ?value . "
            "?other obo:BFO_0000176 ?s ; dfo:stepOrder ?value . FILTER(?other != $this) }",
            "Another step of the same scenario has order {?value}.")
    _sparql(g, step, prefixes,
            "SELECT $this ?value WHERE { $this dfo:fallbackFor ?value ; obo:BFO_0000176 ?s . "
            "FILTER NOT EXISTS { ?value obo:BFO_0000176 ?s } }",
            "Fallback step {?value} is not in the same scenario.")

    sc = URIRef(DFOSH + "MissionThreadScenarioShape")
    g.add((sc, RDF.type, SH.NodeShape))
    g.add((sc, SH.targetClass, DFO.MissionThreadScenario))
    g.add((sc, RDFS.label, Literal("mission thread scenario shape", lang="en")))
    g.add((sc, DCTERMS.source, URIRef(DESIGN)))
    _prop(g, sc, RDFS.label, minCount=Literal(1),
          message=Literal("A scenario has a label.", lang="en"))
    _prop(g, sc, DFO.isSynthetic, hasValue=Literal(True),
          message=Literal("A scenario is marked dfo:isSynthetic true (R11.2).", lang="en"))
    _prop(g, sc, DFO.variantOf, **{"class": DFO.MissionThreadScenario}, maxCount=Literal(1),
          message=Literal("A scenario varies at most one other scenario.", lang="en"))
    return g
