"""Phase 8: synthetic dataset, gap report, deterministic build (tasks 8.1, 8.2, 8.4, 8.5; A013)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from functools import lru_cache

from rdflib import Graph, Literal
from rdflib.namespace import OWL, RDF, RDFS, SH

from aoc_dfo import REPO_ROOT
from aoc_dfo.build import differences
from aoc_dfo.canonical import canonical_turtle
from aoc_dfo.doctrine import DFO
from aoc_dfo.gaps import OUT as GAPS, report
from aoc_dfo.messages import load as load_messages
from aoc_dfo.synthetic import OUT, synthetic_graph
from aoc_dfo.validate import data_graph, run_shapes, validate_instances


@lru_cache(maxsize=1)
def _data() -> Graph:
    return Graph().parse(OUT)


def _messages(g: Graph) -> dict:
    types = {DFO[m.id] for m in load_messages()}
    return {s: o for s, o in g.subject_objects(RDF.type) if o in types}


# --- 8.1 / 8.2 -------------------------------------------------------------------------------

def test_dataset_is_current():
    assert OUT.read_text(encoding="utf-8") == canonical_turtle(synthetic_graph())


def test_at_least_50_messages_spanning_every_message_type():
    msgs = _messages(_data())
    assert len(msgs) >= 50                                     # R11.1
    assert set(msgs.values()) == {DFO[m.id] for m in load_messages()}


def test_every_individual_is_marked_synthetic():
    g = _data()
    for ind in g.subjects(RDF.type, OWL.NamedIndividual):
        assert (ind, DFO.isSynthetic, Literal(True)) in g, ind   # R11.2
        assert str(g.value(ind, RDFS.label)).startswith("NOTIONAL"), ind


def test_no_real_addresses():
    # IPv4 values come only from the documentation range (RFC 5737).
    for o in _data().objects():
        if isinstance(o, Literal) and str(o).count(".") == 3 and str(o).replace(".", "").isdigit():
            assert str(o).startswith("192.0.2."), o


def test_dataset_has_zero_shape_violations_or_warnings():
    conforms, results, text = validate_instances(_data())
    assert conforms, text                                      # R11.3
    assert not list(results.subjects(RDF.type, SH.ValidationResult)), text


def test_dataset_satisfies_the_provenance_shapes():
    conforms, _, text = run_shapes(data_graph(extra=_data()))
    assert conforms, text


# --- 8.4 -------------------------------------------------------------------------------------

def test_gap_report_is_current():
    assert GAPS.read_text(encoding="utf-8") == report()


def test_gap_report_lists_superseded_citations_and_placeholders():
    text = report()
    assert "| JP-3-30-2019 | JP-3-30 |" in text
    assert "Tier 2-unavailable (placeholders) | 18 |" in text


# --- 8.5 -------------------------------------------------------------------------------------

def _build_in_fresh_process(seed: str) -> dict:
    env = {**os.environ, "PYTHONHASHSEED": seed}
    out = subprocess.run([sys.executable, "-c",
                          "import json; from aoc_dfo.build import digests; print(json.dumps(digests()))"],
                         cwd=REPO_ROOT, env=env, capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def test_two_clean_builds_are_byte_identical():
    first, second = _build_in_fresh_process("1"), _build_in_fresh_process("2")
    assert first == second                                     # NFR-2
    assert len(first) >= 15


def test_committed_artifacts_equal_a_clean_build():
    assert differences() == []
