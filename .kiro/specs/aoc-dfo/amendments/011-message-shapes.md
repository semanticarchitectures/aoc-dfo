# Amendment 011 — Message shapes as built

- Status: C1–C5 accepted (2026-12-06), decided by Claude under Kevin's standing instruction of
  2026-12-05, for review at the Phase 6 close (no review gate is listed for Phase 6; reviewed with 8.x).
- Amends: AOC-DFO-DES v1.1 (§5 build-shapes, §6 SHACL); requirements R8.2 and R8.3 as applied;
  tasks.md 6.1 to 6.3
- Found while building tasks 6.1 to 6.3.

## C1. Instance pattern for message fields

The design names the shapes but not the instance data they check. As built (`src/aoc_dfo/shapes.py`):
a message instance is typed with its content class (`dfo:<Id>`), names its standard with
`dfo:conformsToStandard`, and links fields with `dfo:hasField` (segment fields through
`dfo:hasSegment`, then `dfo:hasField`). A field is an ICE, so its literal value sits on the
Information Bearing Entity that carries it, as CCO does it: `?ibe obo:BFO_0000101 ?field ;
cco:has_text_value "…"`, or `has_integer_value` / `has_decimal_value` when the NIEM base type is
`xs:integer` / `xs:decimal`. The value constraint's path is `( [ sh:inversePath obo:BFO_0000101 ]
<value property> )`.

This is AOC-DFO's own instance pattern, using CCO terms as CCO defines them (the value properties'
domain is Information Bearing Entity). It mints no shared name. The synthetic dataset (8.1) and the
thread scenarios (Phase 9) follow it.

## C2. No minimum counts: field presence is a warning

R8.2 says required elements get `sh:minCount 1`. No public source states which fields are required:
every row of `catalog/elements/elements.csv` has cardinality `unknown`. So no element is known to be
required, and no violation-level minimum is generated. Doctrine does say which fields a message
carries (the `owl:someValuesFrom dfo:hasField` axioms), so each message shape checks for those fields
with `sh:qualifiedMinCount 1` at `sh:severity sh:Warning`. Missing fields are reported without
failing validation. When a public source states a cardinality, the row's `cardinality` column
changes and the generator emits a real minimum.

## C3. Datatypes and enumerations: only what NIEM publishes

R8.3 is applied to the 17 fields whose catalog row names a NIEM USMTF type (13 types). Each field
class gets a node shape enforcing the type's XSD base (followed through NIEM's simple types) and only
the facets NIEM 6.0 publishes for it. That gives three enumerations (non-discrete time on target, 4
codes; coordination measure type, 7; aircraft type and model, 2,949) and two patterns (ATO day,
target ID). Several type names and definitions imply ranges (for example `Integer01To31Type`,
`CallSign38CharMaxType`, `Decimal.0000001To99999999Type`) that NIEM ships no facet for; those are
not enforced, since a name is not a constraint. Each field shape's `sh:description` says which facets
it enforces, or that NIEM gives none.

Two translation rules: XSD patterns match the whole value, so each `sh:pattern` is anchored
(`^(?:…)$`); NIEM's export carries XML character references in patterns (`&#x20;` for a space),
which are decoded.

The facets are in NIEM's `Facet.csv`, which the ingest keeps only in the gitignored cache. The
generator reads a committed extract, `catalog/elements/datatypes.csv` (each row anchored
`…/source/NIEM-6.0#<type>/<facet>=<value>`), refreshed with `uv run aoc-dfo shapes --datatypes`.

## C4. Tier 2-unavailable messages

18 message types have only a `message set structure` placeholder: their structure is not public.
Their shapes enforce the format standard where the catalog names one, and that `dfo:hasField` values
are `dfo:MessageField`s, nothing more. Every message shape carries a `sh:description` saying what it
cannot check (R8.4). Shapes for the six unstructured forms say no field is named in public sources;
the 12 messages without a public standard say none is enforced.

## C5. Validation runs without inference

Instance validation (`aoc_dfo.validate.validate_instances`) merges the AOC-DFO modules into the data
graph and runs with `inference="none"`. `sh:class` and `sh:targetClass` already follow
`rdfs:subClassOf` there. RDFS inference would apply `dfo:hasField`'s range and type every field value
as a `dfo:MessageField`, so that check could never fail (found by the negative test).

## Also changed

- `canonical.py`: blank-node labels are now computed iteratively. The recursive version hit Python's
  recursion limit on the 2,949-member `sh:in` list. Hashes are unchanged: every existing ontology
  file is byte-identical after the change.
- `aoc-dfo citations` now also scans `shapes/`. Shapes cite design §6, the message's own sources, and
  the NIEM types they enforce.

## Task list changes

- 6.1: done as C1 to C3. One node shape per message type (24) plus one per typed field class (17).
- 6.2: done as C2 and C4.
- 6.3: done. The three message types are the ATO message (USMTF), the Link 16 J-series message and
  the VMF K-series message (`tests/test_shapes.py`). The ATO tests include positive, missing-field
  (warning), bad-code, bad-pattern, wrong-base-type, wrong-standard and non-field cases. Link 16 and
  VMF have no public fields, so their tests check the standard alone.
