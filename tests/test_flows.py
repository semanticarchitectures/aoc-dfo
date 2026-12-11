"""Flow model (tasks 7.1 to 7.5; R9; Amendment 012)."""

from __future__ import annotations

import dataclasses

from rdflib import Graph
from rdflib.namespace import OWL, RDFS

from aoc_dfo import REPO_ROOT
from aoc_dfo.canonical import canonical_turtle
from aoc_dfo.diagrams import OUT_DIR, diagrams
from aoc_dfo.doctrine import DFO, HAS_AGENT
from aoc_dfo.flows import (HAS_RECIPIENT, check, flows_graph, load_channels, load_flows, load_gaps,
                           load_systems, stage_of)
from aoc_dfo.modules import BY_NAME, header_graph


def _catalog():
    return load_flows(), load_systems(), load_channels(), load_gaps()


def test_catalog_verifies():
    assert check(*_catalog()) == []


def test_generated_module_is_current():
    m = BY_NAME["aoc-flows"]
    body = flows_graph()
    g = header_graph(m) + body
    for prefix, ns in body.namespaces():
        g.bind(prefix, ns)
    assert m.path.read_text(encoding="utf-8") == canonical_turtle(g)


def test_diagrams_are_current():
    for name, text in diagrams().items():
        assert (OUT_DIR / name).read_text(encoding="utf-8") == text, name


def test_every_flow_has_an_agent_and_a_recipient():
    g = flows_graph()
    for f in load_flows():
        restrictions = list(g.objects(DFO[f.id], RDFS.subClassOf))
        props = {g.value(r, OWL.onProperty) for r in restrictions}
        assert HAS_AGENT in props and HAS_RECIPIENT in props, f.id


def test_stage_is_derived_or_cited_never_guessed():
    for f in load_flows():
        if f.stage:
            assert f.stage_citation, f.id
    # Flows with no stated stage stay without one (CQ-F10 lists them).
    assert any(stage_of(f) is None for f in load_flows())


def test_systems_not_in_corpus_are_not_modeled():
    g = flows_graph()
    for s in load_systems():
        modeled = (DFO[s["id"]], None, None) in g
        assert modeled == (s["status"] == "modeled"), s["id"]


# --- the verifier catches what it should ------------------------------------------------------

def _broken(**change):
    flows, systems, channels, gaps = _catalog()
    flows = [dataclasses.replace(flows[0], **change)] + flows[1:]
    return check(flows, systems, channels, gaps)


def test_rejects_a_quote_not_in_its_source():
    assert any("not found" in p for p in _broken(quotes="The SRD sends the ATO to the moon."))


def test_rejects_an_uncatalogued_end():
    assert any("not a catalogued" in p for p in _broken(consumers="NotACataloguedNode"))


def test_rejects_a_trigger_not_quoted():
    assert any("trigger" in p for p in _broken(trigger="when the moon is full"))


def test_rejects_a_system_not_named_in_the_quotes():
    assert any("not named" in p for p in _broken(system="TBMCS"))


def test_rejects_an_explicit_stage_without_a_citation():
    assert any("stage_citation" in p for p in _broken(stage="2", stage_citation=""))


def test_rejects_a_name_only_system_on_a_flow():
    assert any("not a modeled system" in p for p in _broken(system="Triton"))


def test_rejects_a_flow_that_carries_nothing():
    assert any("neither" in p for p in _broken(products="", messages=""))


def test_gap_register_entries_are_quoted():
    assert all(g["quote"] and g["reason"] for g in load_gaps())
