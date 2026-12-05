# Amendment 008 — Message structure and catalog

- Status: Accepted (2026-12-05). Decided by Claude under Kevin's standing instruction of 2026-12-05
  ("when questions arise just select your recommended path"); for review at the task 3.7 gate.
- Amends: AOC-DFO-DES v1.1 (§3.2, §3.3, §8 contract table); tasks.md 3.2 and 3.5
- Found while building tasks 3.1 to 3.6.

## C1. Structural classes are content, not bearers

Design §3.2 places `dfo:MessageSet`, `dfo:MessageSegment`, `dfo:MessageField` and
`dfo:RepeatableGroup` under CCO Information Bearing Entity. In CCO 2.2 an IBE is an Object (a
material thing) on which content depends; a segment or field is a unit of the content's syntax, not a
material part. CCO 2.2's own syntax classes (Information Line, Document Field Content) are Media
Content Entities. So the four structural classes are subclasses of **Media Content Entity**.
`dfo:hasSegment` and `dfo:hasField` are subproperties of BFO `has continuant part`.

The per-message-type pattern of design §3.3 is kept: each message type has a content class (under
CCO Message, Document Content Entity, Form Document or Media Content Entity) and a carrier class
(an IBE that `is carrier of` the content).

## C2. `aoc-messages` imports `aoc-doctrine`

Design §3.3 has message content `dfo:conveysProduct` a doctrinal product, but §8's contract lets
`aoc-messages` import only `aoc-msgstruct` and `aoc-domain`. The products live in `aoc-doctrine`,
which imports only `aoc-domain`, so adding it creates no cycle. §8's row for `aoc-messages` becomes:
`aoc-msgstruct`, `aoc-domain`, `aoc-doctrine`.

## C3. A message's standard is stated only where a public source states it

The standards that define USMTF, Link 16 and VMF messages (MIL-STD-6040, -6016, -6017) are not
public. NIEM 6.0's usmtf namespace defines fields, not message sets, and its code lists name only the
ATO, ACO and TACELINT. So:

- `dfo:conformsToStandard` is asserted only where an ingested source says so: the ATO and ACO
  messages and the OPTASK LINK messages (USMTF), Link 16 J-series, VMF K-series.
- For MISREP, ALLOREQ, AIRSUPREQ, SORTIEALOT, INTREP, INTSUM, INFLTREP, SITREP, ACM request,
  ATONEWS and tactical operations data, the standard is left blank and the catalog says "standard
  not stated in the ingested sources". This is a gap, not a guess (CQ-M3 lists them).
- Link 16 and VMF appear only as message families; individual J- and K-series messages are not
  public.
- MTF XML and NIEM MilOps are format-standard individuals (design §3.2) but no catalogued message
  conforms to them: no ingested source names an exchange in either.

## C4. Unstructured flows

Unstructured exchanges conform to the `dfo:Unstructured` individual and name their medium
(R4.2): chat, voice, briefing (the MAAP briefing), video teleconference, email, and published
document (for the JAOP, AOD and ACP).

## C5. Element-level structure properties are annotations

Message types are classes, so a field's position and cardinality within a message type are facts
about classes. `dfo:fieldOrder`, `dfo:minOccurs` and `dfo:maxOccurs` are annotation properties, for
Phase 4 to use on element classes or axioms. `dfo:sourceTier` stays in `aoc-prov` with domain
`prov:Entity` (source versions); a message type's tier is a catalog column, derivable from its
citations.

## C6. Catalog location and schema

The catalog is `catalog/messages/messages.csv` (beside `unmapped-products.csv`), not
`catalog/messages.csv`. R4.1's columns (id, standard, version, conveyed products, tier, notes) are
kept, with label, alt_label, medium, cco_form, purpose and citation added.

## C7. Task 3.5 maps products now; inter-node exchanges map with the flows

Every doctrinal product is either conveyed by a catalogued message (12) or listed with a reason in
`unmapped-products.csv` (15); the catalog check enforces this. Inter-node exchanges are not modeled
until Phase 7 (`dfo:DataFlow`); each flow will then name the message type that carries it, and
unmapped flows go to the gap report (R11.4).

## Task list changes

- 3.2: the schema lives at `catalog/messages/messages.csv`.
- 3.5: products now; inter-node exchanges with tasks 7.x.
