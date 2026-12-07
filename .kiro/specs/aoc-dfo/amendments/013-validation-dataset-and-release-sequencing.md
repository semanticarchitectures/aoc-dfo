# Amendment 013 — Validation dataset as built; thread CQs and release moved after Phase 9

- Status: C1–C5 accepted (2026-12-06), decided by Claude under Kevin's standing instruction of
  2026-12-05. **C6 is open for Kevin**: the release is public and its IRIs become stable (C14), so
  it is not decided under the standing instruction.
- Amends: tasks.md 8.1 to 8.6; R10.1 and R11.1 as applied
- Found while building tasks 8.1 to 8.5.

## C1. Scenario and dataset (8.1, 8.2)

`data/synthetic/scenario.yaml` describes a notional 72-hour cycle, "Exercise NOTIONAL LANTERN": three
ATO periods (D+0 to D+2), synthetic targets, sorties, an area and coordination measures, and a value
for every catalogued field. Every name and value is invented. IPv4 values are from the documentation
range (RFC 5737). Aircraft type codes are NIEM's public reference values, because the shapes enforce
that code list. `uv run aoc-dfo synthetic` generates `data/synthetic/ato-cycle.ttl`: one instance of
each of the 24 message types in each period (72 messages, ≥50 per R11.1), with the instance pattern
of Amendment 011 C1. Each message conveys product instances where the catalog says it does, and its
fields are about the scenario's targets, sorties and area where the catalog says they are.

"Spanning all catalog message categories" (R11.1) is read as every message type, which covers every
format standard and every CCO form (message, document, form, media).

The dataset validates against `shapes/messages.ttl` with zero violations and zero warnings (R11.3),
and against the provenance shapes.

## C2. `dfo:isSynthetic`

The provenance shape (Phase 1) already accepted `dfo:isSynthetic true` in place of a source citation
on individuals, but the property had not been minted. It is now in `aoc-prov`
(`owl:DatatypeProperty`, range `xsd:boolean`, CQ-V1). Every synthetic individual carries it, and its
label begins NOTIONAL (R11.2). The thread scenarios (Phase 9) use the same flag.

## C3. CQs over instance data (8.3)

The CQ suite ran over the ontology modules only. A CQ marked `data: true` now runs over the modules
plus `data/`. Only CQ-V1 (synthetic message instances per type) uses it, so no other CQ's answer
depends on the dataset. The suite has 38 CQs, which meets R10.1's minimum of 30, and CI already diffs
every answer (`tests/test_doctrine.py`). CQ-T1 to CQ-T6 need the mission-thread layer and move to
Phase 9 (task 9.4 below).

## C4. Gap report (8.4)

`uv run aoc-dfo gaps` writes `docs/gap-report.md`. It reads `dfo:sourceTier`, `dfo:availability`
and `dfo:supersededBy` from `provenance/sources.trig`, and each superseded edition is listed with
every AOC-DFO term that cites it: JP 3-30 (2019) 103 terms, JP 3-60 (2018) 14. The report also
reads the catalogs, because element placeholders are kept out of the ontology (Amendment 010 C4). It
covers placeholders, no-canonical elements, message types with no public standard, unmapped
products, unstaged flows, unmodeled exchanges and system gaps. Transmission steps are added in Phase
9.

## C5. Deterministic build (8.5)

`aoc_dfo.build.artifacts()` builds all 20 generated files in memory: the eight modules, the sources
TriG, the shapes, the dataset, the diagrams, the gap report and the CCO label map. `uv run aoc-dfo
build --check` compares them with the committed files. A test runs the build in two fresh processes
with different `PYTHONHASHSEED` values and requires identical bytes, equal to what is committed
(NFR-2).

## C6. Release moved after Phase 9; three choices for Kevin (8.6, open)

Task 8.6 releases "v1.1". Two things argue for releasing after Phase 9 instead of now:

1. R11.5 requires three mission-thread scenarios in the validation set, and R10 requires CQ-T1 to
   CQ-T6. Both belong to Phase 9. A release now would ship a validation set that fails its own
   requirements.
2. A release makes the version IRIs public and stable (C14), so it cannot be undone.

The task list therefore moves 8.6 after Phase 9. When it comes, Kevin chooses:

- **version number**: the ontology's `owl:versionInfo` is `0.1.0` throughout, while the task says
  "v1.1" (the spec's version). Recommended: release the ontology as `0.1.0` (first public data
  release), and keep "v1.1" as the name of the spec set it implements;
- **where it is announced**: a GitHub release on `semanticarchitectures/aoc-dfo` only, or also the
  w3id `aoc-dfo/` redirects updated to versioned IRIs;
- **whether review gates 3.7, 4.6 and 5.7 must close first.** Recommended: yes, because the release
  asserts that reviewed content is stable.

## Task list changes

- 8.1, 8.2: done (C1, C2).
- 8.3: done for the 38 existing CQs (C3). CQ-T1 to CQ-T6 move to task 9.4.
- 8.4: done (C4). Transmission steps are added when Phase 9 creates them.
- 8.5: done (C5).
- 8.6: moved after Phase 9; open choices in C6.
