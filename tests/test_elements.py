"""Tasks 4.1 to 4.5: element extraction against NIEM 6.0 (requirement 5; Amendment 009)."""

import csv

from aoc_dfo.elements import CATALOG, Extracted, check, niem_properties, rendered
from aoc_dfo.messages import load as load_messages
from aoc_dfo.provenance import SOURCE_BASE


def _rows(name: str) -> list[dict]:
    with (CATALOG / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_generated_files_are_current():
    for path, text in rendered().items():
        assert path.read_text(encoding="utf-8") == text, "run `uv run aoc-dfo elements`"


def test_elements_and_placeholders():
    elements = _rows("elements.csv")
    messages = load_messages()
    structured = {m.id for m in messages if m.standard != "Unstructured"}
    placeholders = {e["message_type"] for e in elements if e["gap_status"] == "placeholder"}
    assert placeholders == structured                      # R5.5: one per non-public structure
    for e in elements:
        if e["gap_status"] == "placeholder":
            assert e["tier"] == "2-unavailable" and not e["definition_ref"] and not e["canonical"]
        else:
            assert e["tier"] == "1a" and e["citation"].startswith(SOURCE_BASE)
        if e["gap_status"] == "mapped":
            assert e["definition_ref"].endswith("#" + e["canonical"]) and e["datatype"]
    gaps = _rows("gaps.csv")
    assert {g["gap"] for g in gaps} == {"no-canonical-equivalent", "structure-unavailable"}
    unmapped = {e["element_id"] for e in elements if e["gap_status"] == "no-canonical-equivalent"}
    assert unmapped == {g["element_id"] for g in gaps if g["gap"] == "no-canonical-equivalent"}  # R5.3


def test_check_catches_bad_rows():
    niem = niem_properties()
    cite = SOURCE_BASE + "AFDP-3-03#ch4-close-air-support-requests-p1"
    rows = [Extracted("Nope", "", "a", "nowhere in the text", cite, "usmtf:Fictional", "close", "musing",
                      "cco:Unicorn", ""),
            Extracted("MissionReportMessage", "", "b", "weapons load", cite, "", "close", "descriptive",
                      "cco:Weapon", ""),
            Extracted("MissionReportMessage", "", "b", "weapons load", cite, "", "none", "prescriptive",
                      "dfo:AirTaskingOrder", "")]
    problems = check(rows, {m.id for m in load_messages()}, niem, {"AirTaskingOrder"})
    assert any("Nope is not a catalogued message type" in p for p in problems)
    assert any("not found in AFDP-3-03" in p for p in problems)          # quote must be in the source
    assert any("usmtf:Fictional is not a NIEM element" in p for p in problems)
    assert any("match 'none' if and only if" in p for p in problems)
    assert any("duplicate element MissionReportMessage/b" in p for p in problems)
    assert any("unknown MR-2 category 'musing'" in p for p in problems)
    assert any("'cco:Unicorn' is neither a domain class nor a product" in p for p in problems)
    assert any("only a designative reference field may be about a product" in p for p in problems)
