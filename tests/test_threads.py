"""Mission-thread layer (tasks 9.1 to 9.3; R11.5, R13; Amendment 014)."""

from __future__ import annotations

from functools import lru_cache

import pytest
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH, XSD

from aoc_dfo.build import _module
from aoc_dfo.canonical import canonical_turtle
from aoc_dfo.doctrine import DFO, OBO
from aoc_dfo.threads import (DATA_OUT, SHAPES_OUT, THR, load_scenarios, scenarios_graph, shapes_graph,
                             threads_graph)
from aoc_dfo.validate import ontology_graph, validate_instances


@lru_cache(maxsize=1)
def _ontology() -> Graph:
    return ontology_graph()


def _results(data: Graph) -> tuple[bool, list[str]]:
    conforms, res, _ = validate_instances(data, _ontology(), shapes="threads.ttl")
    return conforms, [str(res.value(r, SH.resultMessage)) for r in res.subjects(RDF.type, SH.ValidationResult)]


def test_generated_files_are_current():
    path, text = _module("aoc-threads", threads_graph())
    assert path.read_text(encoding="utf-8") == text
    assert DATA_OUT.read_text(encoding="utf-8") == canonical_turtle(scenarios_graph())
    assert SHAPES_OUT.read_text(encoding="utf-8") == canonical_turtle(shapes_graph())


def test_r13_1_classes_and_parents():
    g = threads_graph()
    assert (DFO.MissionThreadScenario, RDFS.subClassOf, URIRef("https://www.commoncoreontologies.org/ont00000853")) in g
    assert (DFO.TransmissionStep, RDFS.subClassOf, URIRef("https://www.commoncoreontologies.org/ont00000853")) in g
    assert (DFO.EndpointRole, RDFS.subClassOf, OBO.BFO_0000023) in g
    assert (DFO.Task, RDFS.subClassOf, URIRef("https://www.commoncoreontologies.org/ont00000228")) in g


def test_three_required_scenarios():
    kinds = {s["kind"] for s in load_scenarios()}               # R11.5
    assert "nominal" in kinds
    assert "degraded channel with fallback steps" in kinds
    assert "crosses the AOC boundary to a TACS node" in kinds


def test_scenarios_conform_to_the_thread_shapes():
    conforms, messages = _results(Graph().parse(DATA_OUT))
    assert conforms and not messages, messages


def test_every_scenario_and_step_is_synthetic():
    g = Graph().parse(DATA_OUT)
    for ind in g.subjects(RDF.type, OWL.NamedIndividual):
        assert (ind, DFO.isSynthetic, Literal(True)) in g, ind


def test_guardrail_no_timing_capacity_or_nets():
    """R13.7: scenarios stay at artifact type over channel type."""
    text = DATA_OUT.read_text(encoding="utf-8").lower()
    for word in ("hz", "khz", "mhz", "kbps", "mbps", "zulu", " net 1", "frequency", "capacity", "latency"):
        assert word not in text, word


# --- R13.4: references outside their root are violations --------------------------------------

STEP = THR["cas-dynamic-tasking-nominal-s1"]


@pytest.mark.parametrize("prop,bad,expect", [
    (DFO.stepArtifactType, DFO.CombatPlansDivision, "information artifact type"),
    (DFO.stepChannelType, DFO.AirTaskingOrderMessage, "CommunicationChannel"),
    (DFO.stepFromDecision, DFO.Link16Network, "Decision or dfo:Task"),
    (DFO.stepSenderRole, DFO.ControlAndReportingCenter, "EndpointRole"),
    (DFO.stepReceiverRole, DFO.Decision, "EndpointRole"),
    (DFO.realizesFlow, DFO.AirTaskingOrder, "DataFlow"),
])
def test_wrong_reference_is_a_violation(prop, bad, expect):
    g = Graph().parse(DATA_OUT)
    g.remove((STEP, prop, None))
    g.add((STEP, prop, bad))
    conforms, messages = _results(g)
    assert not conforms and any(expect in m for m in messages), messages


def test_missing_reference_is_a_violation():
    g = Graph().parse(DATA_OUT)
    g.remove((STEP, DFO.stepChannelType, None))
    conforms, _ = _results(g)
    assert not conforms


def test_duplicate_step_order_is_a_violation():
    g = Graph().parse(DATA_OUT)
    s2 = THR["cas-dynamic-tasking-nominal-s2"]
    g.remove((s2, DFO.stepOrder, None))
    g.add((s2, DFO.stepOrder, Literal(1, datatype=XSD.positiveInteger)))
    conforms, messages = _results(g)
    assert not conforms and any("same scenario has order" in m for m in messages), messages


def test_fallback_in_another_scenario_is_a_violation():
    g = Graph().parse(DATA_OUT)
    s2 = THR["cas-dynamic-tasking-link16-degraded-s2"]
    g.remove((s2, DFO.fallbackFor, None))
    g.add((s2, DFO.fallbackFor, THR["ato-dissemination-nominal-s1"]))
    conforms, messages = _results(g)
    assert not conforms and any("not in the same scenario" in m for m in messages), messages
