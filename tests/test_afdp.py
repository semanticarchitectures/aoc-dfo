"""AFDP ingest (heading-anchored) and AFMAN 13-1AOC Vol 2 (task 2.1 sources)."""

import json
import shutil

import pytest
import yaml

from aoc_dfo import corpus
from aoc_dfo.ingest import afdp, afman
from aoc_dfo.registry import load_registry

REG = {s["id"]: s for s in load_registry()["sources"]}


@pytest.mark.parametrize("sid", sorted(afdp.PUBS))
def test_afdp_pins_match_registry_and_manifest(sid):
    pub = afdp.PUBS[sid]
    manifest = yaml.safe_load((pub.out_dir / "MANIFEST.yaml").read_text(encoding="utf-8"))
    assert REG[sid]["sha256"] == pub.sha256 == manifest["sha256"]
    assert REG[sid]["url"] == pub.url == manifest["url"]


@pytest.mark.parametrize("sid", sorted(afdp.PUBS))
def test_afdp_segments_are_well_formed(sid):
    segs = [json.loads(x) for x in (afdp.PUBS[sid].out_dir / "segments.jsonl").read_text(
        encoding="utf-8").splitlines()]
    anchors = [s["anchor"] for s in segs]
    assert len(anchors) == len(set(anchors))
    # no paragraph starts mid-sentence: page and column breaks were rejoined
    assert not [s for s in segs if s["kind"] in ("paragraph", "bullet") and s["text"][:1].islower()]
    # footnotes are numbered in sequence; any gap is a gap in the publication itself
    fns = sorted(int(s["anchor"][3:]) for s in segs if s["kind"] == "footnote")
    manifest = yaml.safe_load((afdp.PUBS[sid].out_dir / "MANIFEST.yaml").read_text(encoding="utf-8"))
    assert sorted(set(range(1, fns[-1] + 1)) - set(fns)) == manifest.get("footnote_numbers_missing", [])


@pytest.mark.parametrize("sid,anchor,kind,needle", [
    ("AFDP-3-0.1", "ch3-aoc-organization-p4", "paragraph",
     "Intelligence, Surveillance, & Reconnaissance Division/A32 (ISRD)"),
    ("AFDP-3-0.1", "ch3-aoc-organization", "heading", "AOC ORGANIZATION"),
    ("AFDP-3-0.1", "fn-13", "footnote", "The AOC is considered part of the TACS."),
    ("AFDP-3-60", "ch3-stage-3-weaponeering-and-allocation", "heading", "STAGE 3"),
    ("AFDP-3-60", "fn-5", "footnote", "estimative intelligence"),
    ("AFDP-3-03", "ch2", "heading", "COMMAND AND CONTROL OF COUNTERLAND OPERATIONS"),
    ("AFMAN-13-1AOCV2", "para-1.1", "paragraph", "Intelligence, Surveillance, and Reconnaissance Division (IRD)"),
    ("AFMAN-13-1AOCV2", "tbl-9.1", "table", "Required Volumes"),
])
def test_known_anchors_resolve(sid, anchor, kind, needle):
    seg = corpus.resolve(sid, anchor)
    assert seg.kind == kind and needle in seg.text


def test_heading_detection():
    b = afdp.Block(1, 72, 100, 1, "AOC ORGANIZATION 13", 17.0)
    assert afdp.is_heading(b)
    assert not afdp.is_heading(afdp.Block(1, 72, 100, 1, "The AOC commander leads.", 16.4))
    assert not afdp.is_heading(afdp.Block(1, 72, 100, 4, "LONG ALL CAPS BLOCK", 16.4))
    assert afdp.slug("Stage 3: Weaponeering & Allocation") == "stage-3-weaponeering-allocation"


def test_afman_v2_pin():
    manifest = yaml.safe_load((afman.V2.out_dir / "MANIFEST.yaml").read_text(encoding="utf-8"))
    assert REG[afman.V2.source_id]["sha256"] == afman.V2.sha256 == manifest["sha256"]
    assert manifest["rejected_paragraph_numbers"] == ["p48: 9.1"]   # a wrapped "Table 9.1" reference


@pytest.mark.parametrize("sid", sorted(afdp.PUBS))
def test_afdp_rebuild_reproduces_committed_segments(sid, tmp_path):
    pub = afdp.PUBS[sid]
    if not pub.raw.exists() or not shutil.which("pdftotext"):
        pytest.skip("pinned PDF not present (corpus/raw is not committed)")
    afdp.build(pub, out=tmp_path)
    assert (tmp_path / "segments.jsonl").read_bytes() == (pub.out_dir / "segments.jsonl").read_bytes()


def test_afman_v2_rebuild_reproduces_committed_segments(tmp_path):
    if not afman.V2.raw.exists() or not shutil.which("pdftotext"):
        pytest.skip("pinned PDF not present (corpus/raw is not committed)")
    afman.build(afman.fetch(afman.V2), tmp_path, afman.V2)
    assert (tmp_path / "segments.jsonl").read_bytes() == (afman.V2.out_dir / "segments.jsonl").read_bytes()
