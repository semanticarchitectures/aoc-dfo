# Mapping rules (MR-1 to MR-9)

Status: v1.0 (2026-12-05, task 5.1). Restates design §4's rules as built, with the amendments that
changed them. Each rule says how it is checked.

| Rule | As built | Check |
|---|---|---|
| **MR-1** Message type → IBE; content → ICE; never collapse the two | Each message type is a content class (`dfo:<Id>`, under CCO Message, Document Content Entity, Form Document or Media Content Entity) and a carrier class (`dfo:<Id>Carrier`, an IBE that `is carrier of` the content). Structural classes (set, segment, field, group) are content too (Amendment 008 C1). | `tests/test_messages.py::test_message_types` |
| **MR-2** Every element is an ICE; its CCO category follows its function | See the decision table below. Every element is also a `dfo:MessageField`. | `aoc-dfo elements` rejects an unknown category; CQ-X1 |
| **MR-3** Every element `is about some X`, X a domain class, not an ICE, except reference fields | Reference fields (designative fields that identify a product) are about the doctrinal product they identify, in place of design §4's `dfo:MessageInstance` (Amendment 010 C2). | `aoc-dfo elements` rejects a non-designative field about a product; CQ-X2, CQ-X7 |
| **MR-4** New classes name a CQ and cite a source | Every `dfo:` class and property names registered CQs (`rdfs:comment "CQ: …"`) and has `dcterms:source` (Amendment 002 B1). | `tests/test_doctrine.py`, `tests/test_messages.py` gating tests; citation gate |
| **MR-5** Tier 2-derived assertions carry `dfo:sourceTier "2"`; placeholders `"2-unavailable"` | No Tier 2 assertions exist. Placeholders are catalog rows (`tier 2-unavailable`) and gap-register entries, not classes, because `dfo:sourceTier` describes source versions (domain `prov:Entity`) (Amendment 010 C4). Superseded editions carry `dfo:supersededBy` on the source version. | `tests/test_elements.py`; `provenance/sources.trig` |
| **MR-6** Structural constructs live only in `aoc-msgstruct`; domain modules do not import it | Holds: `aoc-domain` imports only BFO and CCO. | `tests/test_module_contract.py` |
| **MR-7** Systems are never the range of `has input` on a flow or of `conveysProduct` | `dfo:conveysProduct` ranges over `dfo:DoctrinalProduct`. Flows come in Phase 7. | Range axiom; SHACL in Phase 6 |
| **MR-8** Scenario individuals never assert hypothetical particulars | Phase 9. | SHACL in Phase 9 |
| **MR-9** Ontology files use CCO IRIs; spec text uses labels | Holds; and every CCO and BFO IRI used resolves in the pinned release (conformance C15). | `tests/test_registry_and_spec.py`, `tests/test_referential.py` |

## MR-2 decision table

An element's category follows what the field does in its message, not what its value looks like.

| The field… | Category | CCO class | Examples (CQ-X1) |
|---|---|---|---|
| identifies a thing (identifier, name, call sign, address, reference number) | designative | Designative ICE | ATO number, ACO serial number, area of validity, unit reference number, call sign, CNR modem IP address, target or area |
| reports a state, measurement or observation | descriptive | Descriptive ICE | pilot BDA, executed ATO, scheduled and prospective aircraft (type and model) |
| tasks, sets, or constrains what someone is to do or use | prescriptive | Prescriptive ICE | time on target, weapons load, ATO day, effective period, approved coordination measures, control and voice frequencies, crypto setting, desired effects |

Borderline cases, decided:

- **Target or area** in an ATO is designative: it identifies what a mission is tasked against; the
  tasking itself is the ATO's.
- **Scheduled and prospective aircraft** is descriptive: NIEM's nearest element classifies aircraft by
  type, a nominal measurement.
- **Frequencies and crypto settings** in OPTASK LINK are prescriptive: they set the parameters units
  must use, rather than report what they used.

## What elements are about (MR-3)

CCO 2.2 and BFO supply every target so far except one: Target, Weapon, Aircraft, Geospatial Region,
Organization, Communication Instrument, Agent, Radio Frequency, Effect, BFO temporal interval, and
`dfo:Sortie` (an operational flight by one aircraft; JP 3-30 glossary), the only domain class AOC-DFO
adds (task 5.2). Design §3.4's other candidates (ACM types, mission package, target nomination) are not
added: no competency question needs them yet.
