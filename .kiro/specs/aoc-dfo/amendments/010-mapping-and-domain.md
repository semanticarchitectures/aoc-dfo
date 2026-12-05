# Amendment 010 — Mapping rules as built, domain layer, element classes

- Status: C1–C4 accepted (2026-12-05), decided by Claude under Kevin's standing instruction of
  2026-12-05, for review at the task 5.7 gate. **C5 is an open question for Kevin** (shared model).
- Amends: AOC-DFO-DES v1.1 (§3.3, §3.4, §4 MR-3 and MR-5); tasks.md 5.2, 5.3
- Found while building tasks 5.1 to 5.6.

## C1. Domain classes only where a CQ needs them

CCO 2.2 and BFO supply what the 22 message elements are about, except `dfo:Sortie` (an operational
flight by one aircraft, JP 3-30 glossary; ⊑ CCO Planned Act; CQ-X3). Design §3.4's other candidates
(ACM types, mission package, target nomination) are not added: no CQ needs them yet (R6.4).

## C2. Reference fields are about the product they identify

MR-3 says reference fields use `cco:is_about some dfo:MessageInstance`. No such class exists, and a
reference field identifies a doctrinal product, not a message instance: the ATO number identifies an
ATO; the ACO serial number identifies an ACO. So a designative reference field is about the product
class (`dfo:AirTaskingOrder`, `dfo:AirspaceControlOrder`). Only designative fields may be about a
product; the extractor rejects any other (CQ-X7).

## C3. Elements are message-field classes with NIEM matches

Task 5.4 generates each element as a class under `dfo:MessageField` and its MR-2 category, with
`is about some <X>`, and a SKOS match to its NIEM element: `skos:exactMatch`, `closeMatch` or
`relatedMatch` for exact, close and partial. NIEM elements are XML schema components, not OWL classes,
so the match is an annotation, not an equivalence. A message has its fields through `dfo:hasField`, or
through a named segment (`dfo:hasSegment`), as the OPTASK LINK combat net radio segment does (CQ-X10).

## C4. Placeholders stay in the catalog

MR-5 has placeholders carry `dfo:sourceTier "2-unavailable"`. In `aoc-prov`, `dfo:sourceTier` is a
datatype property of source versions (domain `prov:Entity`, Amendment 002 B3); putting it on a
class would make every placeholder class a source version, or pun the property. So placeholders are
catalog rows with tier `2-unavailable` and gap-register entries, not ontology classes. The gap
report (task 8.4) reads them from `catalog/elements/gaps.csv`.

## C5. ENSIM alignment axioms need ENSIM IRIs (open question)

`ontology/aoc-align.ttl` is to hold the ENSIM alignment as axioms (task 5.3). ENSIM is a JSON
Schema / TypeScript model with no IRIs, so axioms would need AOC-DFO, or the umbrella, to mint IRIs
for ENSIM's types (for example `https://w3id.org/aks/ensim#Role`). That is a choice about the shared
model, which AGENTS.md reserves for Kevin and possibly an umbrella ADR. Until then, the mapping table in
`docs/ensim-alignment.md` is the alignment, and `aoc-align.ttl` stays a header.

**Question for Kevin:** should the umbrella mint IRIs for ENSIM's org-doctrine types (and who owns
them), or should AOC-DFO's alignment stay a documented table until ENSIM publishes an ontology?

## Task list changes

- 5.2: one domain class (C1).
- 5.3: the document is current; the axioms wait on C5.
