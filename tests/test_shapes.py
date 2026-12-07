"""Message shapes (tasks 6.1 to 6.3; R8; Amendment 011).

Hand-built positive and negative instances for one message type per major standard: the ATO message
(USMTF), the Link 16 J-series message and the VMF K-series message. Instances follow the pattern of
Amendment 011 C1: fields hang off the message with dfo:hasField; a field's value sits on the
Information Bearing Entity that carries it (obo:BFO_0000101, cco:has_*_value).
"""

from __future__ import annotations

from functools import lru_cache

import pytest
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, SH, XSD

from aoc_dfo.canonical import canonical_turtle
from aoc_dfo.doctrine import CCO, DFO, OBO
from aoc_dfo.messages import load as load_messages
from aoc_dfo.shapes import DFOSH, OUT, base_type, load_datatypes, shapes_graph, _niem_types
from aoc_dfo.validate import ontology_graph, validate_instances

EX = Namespace("https://example.org/aoc-dfo-test/")
TEXT, INTEGER = CCO.ont00001765, CCO.ont00001773


@lru_cache(maxsize=1)
def _ontology() -> Graph:
    return ontology_graph()


def _validate(g: Graph) -> tuple[bool, list[tuple[URIRef, URIRef]]]:
    """(conforms, [(severity, source shape or focus class)])."""
    conforms, results, _ = validate_instances(g, _ontology())
    found = []
    for r in results.subjects(RDF.type, SH.ValidationResult):
        found.append((results.value(r, SH.resultSeverity), results.value(r, SH.focusNode),
                      str(results.value(r, SH.resultMessage))))
    return conforms, found


def _field(g: Graph, msg: URIRef, cls: URIRef, value=None, prop=TEXT) -> URIRef:
    f = EX[f"{msg.split('/')[-1]}-{cls.split('#')[-1]}"]
    g.add((f, RDF.type, cls))
    g.add((msg, DFO.hasField, f))
    if value is not None:
        ibe = BNode()
        g.add((ibe, RDF.type, CCO.ont00000253))
        g.add((ibe, OBO.BFO_0000101, f))
        g.add((ibe, prop, value))
    return f


def _ato(**override) -> Graph:
    """A complete, valid ATO message; override a field's value, or drop it with None."""
    g = Graph()
    m = EX.ato1
    g.add((m, RDF.type, DFO.AirTaskingOrderMessage))
    g.add((m, DFO.conformsToStandard, DFO.USMTF))
    values = {
        "TargetOrArea": Literal("0123-45678"),           # NIEM TargetID pattern
        "TimeOnTarget": Literal("ASAP"),                 # NIEM enumeration
        "WeaponsLoad": Literal("2 GBU-12"),              # no facet: any string
        "ScheduledAndProspectiveAircraft": Literal("1049"),  # NIEM aircraft code enumeration
        "ATONumber": Literal("ATO 012A"),
        "ATODay": None,                                   # no NIEM datatype: presence only
    }
    values.update(override)
    for name, value in values.items():
        if value == "omit":
            continue
        _field(g, m, DFO["AirTaskingOrderMessage" + name], value)
    return g


# --- the generated file --------------------------------------------------------------------

def test_shapes_file_is_current():
    assert OUT.read_text(encoding="utf-8") == canonical_turtle(shapes_graph())


def test_one_node_shape_per_message_type():
    g = shapes_graph()
    for m in load_messages():
        shape = URIRef(DFOSH + m.id + "Shape")
        assert (shape, SH.targetClass, DFO[m.id]) in g, m.id
        assert g.value(shape, SH.description), m.id     # R8.4: says what it cannot check


def test_no_minimum_count_without_a_public_cardinality():
    """R8.2 applies to required elements; none is known, so no violation-level minimum exists."""
    g = shapes_graph()
    for p in g.subjects(SH.qualifiedMinCount, None):
        assert g.value(p, SH.severity) == SH.Warning
    assert not list(g.subjects(SH.minCount, None))


def test_facets_come_only_from_niem():
    """Every enforced facet is in datatypes.csv; types NIEM gives no facet for get none."""
    dts = load_datatypes()
    assert not dts["usmtf:CallSign38CharMaxType"]["facets"]
    assert not dts["usmtf:Integer01To31Type"]["facets"].get("maxInclusive")
    assert dts["usmtf:NonDiscreteTime4OptionsCodeType"]["facets"]["enumeration"] == \
        ["ASAP", "CANCEL", "INDEF", "UNK"]


def test_base_type_follows_niem_simple_types():
    assert base_type("usmtf:Integer01To31Type", _niem_types()) == \
        ("usmtf:Integer01To31SimpleType", "xs:integer")


# --- USMTF: the ATO message ------------------------------------------------------------------

def test_ato_positive():
    conforms, found = _validate(_ato())
    assert conforms and not found, found


def test_ato_missing_field_is_a_warning_only():
    conforms, found = _validate(_ato(TimeOnTarget="omit"))
    assert conforms
    assert [s for s, *_ in found] == [SH.Warning]
    assert "time on target" in found[0][2]


@pytest.mark.parametrize("field,value", [
    ("TimeOnTarget", Literal("SOON")),                    # not in the NIEM code list
    ("ScheduledAndProspectiveAircraft", Literal("XYZ-99")),
    ("TargetOrArea", Literal("target 7")),                # lower case: outside the NIEM pattern
    ("TargetOrArea", Literal("A" * 21)),                  # pattern allows 1 to 20 characters
    ("ATONumber", Literal(12, datatype=XSD.integer)),     # base type is xs:string
])
def test_ato_bad_value_is_a_violation(field, value):
    conforms, found = _validate(_ato(**{field: value}))
    assert not conforms
    assert any(s == SH.Violation for s, *_ in found), found


def test_ato_wrong_standard_is_a_violation():
    g = _ato()
    g.remove((EX.ato1, DFO.conformsToStandard, DFO.USMTF))
    g.add((EX.ato1, DFO.conformsToStandard, DFO.VMF))
    conforms, found = _validate(g)
    assert not conforms and any("USMTF" in msg for *_, msg in found)


def test_field_that_is_not_a_message_field_is_a_violation():
    g = _ato()
    g.add((EX.ato1, DFO.hasField, EX.notAField))
    g.add((EX.notAField, RDF.type, DFO.AirTaskingOrder))  # a product, not a field
    conforms, found = _validate(g)
    assert not conforms and any("MessageField" in msg for *_, msg in found)


# --- Link 16 and VMF: structure not public (Tier 2-unavailable) --------------------------------

@pytest.mark.parametrize("cls,standard,other", [
    (DFO.Link16JSeriesMessage, DFO.Link16, DFO.VMF),
    (DFO.VMFKSeriesMessage, DFO.VMF, DFO.Link16),
])
def test_tier2_message_checks_only_its_standard(cls, standard, other):
    good = Graph()
    good.add((EX.m, RDF.type, cls))
    good.add((EX.m, DFO.conformsToStandard, standard))
    conforms, found = _validate(good)
    assert conforms and not found, found          # no field is demanded or checked

    bad = Graph()
    bad.add((EX.m, RDF.type, cls))
    bad.add((EX.m, DFO.conformsToStandard, other))
    conforms, _ = _validate(bad)
    assert not conforms


def test_tier2_shapes_say_the_structure_is_not_public():
    g = shapes_graph()
    for m in ("Link16JSeriesMessage", "VMFKSeriesMessage"):
        text = str(g.value(URIRef(DFOSH + m + "Shape"), SH.description))
        assert "not public" in text and "Tier 2" in text



def test_shapes_are_well_formed_shacl():
    """SHACL-for-SHACL over the shapes, with each sh:in list cut to its first five members: the
    meta-shapes walk RDF lists recursively, and the 2,949 NIEM aircraft codes take minutes."""
    from pyshacl import validate
    from rdflib.collection import Collection

    g = shapes_graph()
    for p, head in list(g.subject_objects(SH["in"])):
        members = list(Collection(g, head))
        Collection(g, head).clear()
        g.remove((p, SH["in"], head))
        short = BNode()
        Collection(g, short, members[:5])
        g.add((p, SH["in"], short))
    conforms, _, text = validate(Graph(), shacl_graph=g, meta_shacl=True, inference="none")
    assert conforms, text
