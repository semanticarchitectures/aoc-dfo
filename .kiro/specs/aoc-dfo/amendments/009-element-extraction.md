# Amendment 009 — Element extraction on the public-only path

- Status: Accepted (2026-12-05). Decided by Claude under Kevin's standing instruction of 2026-12-05;
  for review at the task 4.6 gate.
- Amends: tasks.md 4.1 to 4.5; design §3.3 (where elements live until Phase 5)
- Found while building tasks 4.1 to 4.5. Builds on Amendments 002 (B4: NIEM usmtf) and 008.

## C1. The canonical vocabulary is NIEM 6.0 `mo` and `usmtf`, as ingested in task 1.4

Task 1.4 already ingested NIEM 6.0 (tag 6.0-ps02) into `catalog/canonical/niem/`. A canonical
element's stable ID is its NIEM qualified name (for example `usmtf:UnitReferenceNumberID`); its
provenance is `…/source/NIEM-6.0#<qname>`, which the citation gate resolves. MIM stays out: its site
is not reachable from the build session (Amendment 002 B5). Task 4.1 needs no new code.

## C2. NIEM does not say which message a field belongs to

NIEM's usmtf namespace defines fields, not message sets. Matching message names in field definitions
finds fields *about* a subject (Link 16 network parameters, chat plans), not fields *of* a message.
So an element's owning message must come from a source that says the message contains it.

## C3. Elements come from doctrine quotes, verified by the pipeline (R5.3, R5.4)

`catalog/elements/extracted.csv` holds what the extraction agent found: for each element, the
message type, the quoted words, the anchor they come from, and the NIEM element it maps to, graded
`exact`, `close` or `partial`, or `none`. `uv run aoc-dfo elements` fails unless every quote occurs in
its cited segment and every mapped qname exists in NIEM, then generates `elements.csv` and
`gaps.csv`. Nothing in `elements.csv` is hand-typed.

Three NIEM definitions describe a message's own header (the ATO number, the ACO serial number and
the ACO's area of validity); those rows cite NIEM and quote its definition.

## C4. One placeholder per non-public message structure (R5.5)

Every structured message type (not unstructured) gets a `message set structure` element with tier
`2-unavailable`, no definition and no canonical mapping: its fields, order and cardinality are in a
standard that is not public, or that no ingested source names. Cardinality is `unknown` for every
element, since no message structure is public.

## C5. Elements stay in the catalog until Phase 5

Design §3.3 has elements become ICE subclasses with `cco:is_about some <domain class>`. That needs
the domain classes of Phase 5.2, so task 5.4 generates them. Phase 4's output is the catalog and the
gap register.

## Task list changes

- 4.1: satisfied by task 1.4's NIEM ingest (C1).
- 4.3: the "public schema-defined message types" are none; the pipeline extracts from doctrine
  instead, with corpus-verified quotes (C2, C3).
