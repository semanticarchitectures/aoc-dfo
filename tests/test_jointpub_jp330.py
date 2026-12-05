"""JP 3-30 (2019, CSIS archived copy): the joint-publication segmenter on a born-digital pub."""

import json
from collections import Counter

import pytest
import yaml

from aoc_dfo.ingest import jointpub as jp
from aoc_dfo.registry import load_registry

PUB = jp.JP_3_30_2019
SEGS = PUB.out_dir / "segments.jsonl"


def _segs():
    return [json.loads(line) for line in SEGS.read_text(encoding="utf-8").splitlines()]


def test_pin_matches_registry_and_manifest():
    entry = {s["id"]: s for s in load_registry()["sources"]}[PUB.source_id]
    manifest = yaml.safe_load((PUB.out_dir / "MANIFEST.yaml").read_text(encoding="utf-8"))
    assert entry["sha256"] == PUB.sha256 == manifest["sha256"]
    assert entry["url"] == PUB.url == manifest["url"]
    assert entry["superseded_by"] == "JP-3-30"
    # The one rejected marker is "J-\n2. Assessment": a line-broken "J-2", not paragraph 2.
    assert [m.split(":")[0] for m in manifest["rejected_markers"]] == ["p78"]


def test_anchors_are_unique():
    dup = [a for a, n in Counter(s["anchor"] for s in _segs()).items() if n > 1]
    assert dup == []


def test_running_headers_are_dropped():
    text = SEGS.read_text(encoding="utf-8")
    for header in ("Command and Control of Joint Air Operations\n", "Planning and Executing Joint Air Operations\n"):
        assert header not in text


@pytest.mark.parametrize("anchor,kind,needle", [
    ("ch-II", "heading", "CHAPTER II — COMMAND AND CONTROL OF JOINT AIR OPERATIONS"),
    ("II-2.d.7", "paragraph", "airspace control authority (ACA)"),
    ("II-5.b.2", "paragraph", "senior C2 element of the TACS"),
    ("II-5.b.3.a", "paragraph", "tactical air control party (TACP)"),
    ("II-6.c", "paragraph", "joint air component coordination elements (JACCEs)"),
    ("II-7.b", "paragraph", "joint operations center (JOC)"),
    ("F-2", "paragraph", "Battlefield Coordination Detachment"),
    ("F-10", "paragraph", "multinational forces"),
    ("G-1", "paragraph", "small team of air operations experts"),
    ("app-K", "heading", "ADMINISTRATIVE INSTRUCTIONS"),
])
def test_known_anchors(anchor, kind, needle):
    seg = {s["anchor"]: s for s in _segs()}[anchor]
    assert seg["kind"] == kind
    assert needle in seg["text"]


def test_rejected_marker_text_stays_in_its_paragraph():
    seg = {s["anchor"]: s for s in _segs()}
    hits = [a for a, s in seg.items() if "Assessment is a continuous process that measures" in s["text"]]
    assert len(hits) == 1 and "J-\n2." not in seg[hits[0]]["text"]


def test_multiword_abbreviations_are_their_own_entries():
    seg = {s["anchor"]: s for s in _segs()}
    assert seg["abbr-NALE"]["text"] == "NALE — naval and amphibious liaison element"
    assert seg["abbr-Navy-TACC"]["text"] == "Navy TACC — Navy tactical air control center"
    assert seg["abbr-618-AOC-TACC"]["text"].startswith("618 AOC (TACC) — 618th Air Operations Center")
