"""JP 3-60 (2018): joint-publication segmenter, OCR corrections, figure transcriptions."""

import json
import re
import shutil

import pytest
import yaml

from aoc_dfo import corpus
from aoc_dfo.ingest import jointpub as jp
from aoc_dfo.registry import load_registry

PUB = jp.JP_3_60_2018
SEGS = PUB.out_dir / "segments.jsonl"
CORR = PUB.out_dir / "corrections.yaml"


def _segs():
    return [json.loads(line) for line in SEGS.read_text(encoding="utf-8").splitlines()]


def test_pin_matches_registry_and_manifest():
    entry = {s["id"]: s for s in load_registry()["sources"]}[PUB.source_id]
    manifest = yaml.safe_load((PUB.out_dir / "MANIFEST.yaml").read_text(encoding="utf-8"))
    assert entry["sha256"] == PUB.sha256 == manifest["sha256"]
    assert entry["url"] == PUB.url == manifest["url"]
    assert manifest["rejected_markers"] == []


def test_every_correction_says_how_it_was_found():
    spec = yaml.safe_load(CORR.read_text(encoding="utf-8"))
    entries = spec["rules"] + spec["fixes"]
    assert len(entries) > 70
    for e in entries:
        assert re.match(r"\[(2-engine|lexicon|glossary|pattern)\]", e["why"]), e
        assert e["find"] != e["replace"]


def test_corrected_text_has_no_known_ocr_residue():
    text = SEGS.read_text(encoding="utf-8")
    for bad in ("A0s", "JI0C", "JA0C", "NT7'P", "AF77'P", "Figure 11-", "wwvv.", "Clements",
                "minors the traditional", "lead a ent", "CONIMUNCATKUS"):
        assert bad not in text, bad


@pytest.mark.parametrize("anchor,kind,needle", [
    ("ch-II", "heading", "CHAPTER II — THE JOINT TARGETING CYCLE"),
    ("I-1.a", "paragraph", "Targeting is the process of selecting and prioritizing targets"),
    ("II-3.b.7.a.1", "paragraph", "TDN list"),
    ("III-2.c.1.f", "paragraph", "Nominate to the JFACC"),
    ("C-10.a", "paragraph", "IO are the integrated employment"),
    ("vignette-I-1", "vignette", "COMBINED JOINT TASK FORCE 180"),
    ("exsum-xiii", "exec-summary", "J-3"),
    ("abbr-AFTTP", "abbreviation", "Air Force tactics, techniques, and procedures"),
    ("abbr-JIOC", "abbreviation", "joint intelligence operations center"),
    ("term-reattack-recommendation", "term", "reattack recommendation."),
    ("fig-II-2", "figure", "Figure II-2. Joint Targeting Cycle"),
    ("fig-II-2-transcribed", "figure-transcription", "Phase 6. Combat Assessment"),
    ("fig-C-3-transcribed", "figure-transcription", "| ATO E |"),
])
def test_known_anchors_resolve(anchor, kind, needle):
    seg = corpus.resolve(PUB.source_id, anchor)
    assert seg.kind == kind and needle in seg.text


def test_anchors_unique_and_every_figure_transcribed():
    segs = _segs()
    anchors = [s["anchor"] for s in segs]
    assert len(anchors) == len(set(anchors))
    figs = [s["anchor"] for s in segs if s["kind"] == "figure"]
    assert len(figs) == 23
    assert {f + "-transcribed" for f in figs} <= set(anchors)


def test_paragraph_tree_has_no_orphans():
    anchors = {s["anchor"] for s in _segs()}
    for a in anchors:
        ctx, _, num = a.partition("-")
        if ctx in ("I", "II", "III", "A", "B", "C", "D", "E", "F", "preface") and "." in num:
            assert f"{ctx}-{num.rsplit('.', 1)[0]}" in anchors, a


# --- units ------------------------------------------------------------------------------------

def test_numbering_rules():
    assert jp.marker("     a. Text") == ("alpha", 1)
    assert jp.marker("  (12) Text") == ("pnum", 12)
    assert jp.marker("e.g., not a paragraph") is None
    assert jp.next_stack([3], "alpha", 1) == [3, 1]
    assert jp.next_stack([3, 2, 4], "num", 4) == [4]
    assert jp.next_stack([3, 2, 4, 1], "num", 1) == [3, 2, 4, 1, 1]     # level-5 "1."
    assert jp.next_stack([3, 2], "num", 7) is None                     # a skipped number
    assert jp.render([2, 1, 3, 2]) == "2.a.3.b"


def test_corrections_must_match_exactly():
    pages = ["A0s and A0s", "x"]
    _, log = jp.apply_corrections(pages, {"fixes": [{"page": 1, "find": "A0s", "replace": "AOs"}]})
    assert log.problems == ["p1 'A0s': found 2, expected 1"]
    out, log = jp.apply_corrections(pages, {"rules": [{"find": "A0", "replace": "AO", "count": 2}]})
    assert out[0] == "AOs and AOs" and not log.problems


def test_figure_region_runs_from_box_title_to_caption():
    lines = ["prose before", "  Find", "  box text", "   Figure II-11. Find", "prose after"]
    assert jp.figure_regions(lines) == {1: (3, "II-11", "Find")}


@pytest.mark.skipif(not PUB.raw.exists() or not shutil.which("pdftotext"),
                    reason="pinned PDF not present (corpus/raw is not committed)")
def test_rebuild_reproduces_committed_segments(tmp_path):
    jp.build(PUB, out=tmp_path)
    assert (tmp_path / "segments.jsonl").read_bytes() == SEGS.read_bytes()
