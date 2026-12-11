# Changelog

## 0.1.0 — 2026-12-10

First public release of the AOC Data Flow Ontology. It implements requirements, design and tasks
v1.1 (`.kiro/specs/aoc-dfo/`) as amended by Amendments 001–015. It is built only from public
(Tier 1a) sources, on BFO 2020 (release-2024-01-29) and CCO 2.2, the AKS shared pins.

Version IRIs: `https://w3id.org/aoc-dfo/0.1.0/<module>`. This release is published on GitHub only;
the versioned w3id redirects come later (Amendment 015 C5).

### Contents

- **Doctrine layer** (`aoc-doctrine`): 89 C2 nodes (AOC divisions, teams and cells; TACS elements;
  liaisons; joint force and component nodes), 41 positions, 6 authority roles, 81 processes, the six
  air tasking cycle stages, 27 doctrinal products and 12 decisions.
- **Message layer** (`aoc-msgstruct`, `aoc-messages`, `aoc-domain`): 24 message types, 6 format
  standards, 22 doctrinal fields mapped to NIEM 6.0 USMTF elements (18 Tier 2-unavailable fields kept
  as catalog placeholders).
- **Flow layer** (`aoc-flows`): 26 data flows, each verified against quotes in its cited paragraph.
  Also 4 C2 systems with public descriptions (TBMCS, JADOCS, GCCS-J, JTT), 4 channel types, and Mermaid
  diagrams per stage.
- **Mission-thread layer** (`aoc-threads`): scenario, step and endpoint-role vocabulary, and three
  synthetic scenarios (nominal; crossing to a TACS node; Link 16 degraded with voice fallbacks).
- **Provenance** (`aoc-prov`, `provenance/sources.trig`): every class and property cites a source
  anchor; synthetic individuals are marked `dfo:isSynthetic`.
- **ENSIM alignment** (`aoc-align`, not imported by any core module): SKOS mappings to ENSIM's
  org-doctrine vocabulary 0.1.0 (AKS ADR 0016).
- **Validation**: generated SHACL shapes for messages and threads, a synthetic 72-hour ATO-cycle
  dataset (72 messages, zero violations and zero warnings), 44 competency questions with golden
  answers, and a gap report (`docs/gap-report.md`).

### Quality

- HermiT: the full import closure is consistent, with no unsatisfiable classes. ROBOT QC report: no
  violations.
- Citations: 1,888, all resolving to ingested source anchors.
- `uv run aoc-dfo build --check`: every generated file equals a clean build, byte for byte, across
  processes.

### Known gaps

See `docs/gap-report.md`. In brief: 15 sources are unavailable under the public-sources rule
(OD-1); two superseded joint publication editions are still cited; message structure for 18 message
types is not public; 9 flows have no stated stage; 12 exchanges doctrine describes cannot be modeled
from public text; KRADOS and its applications appear in no public source; and no public source
describes an unmanned endpoint role (MD-4).

### Decisions

Amendments 001–015 in `.kiro/specs/aoc-dfo/amendments/`. Review gates 2.7, 3.7, 4.6, 5.7 and 9.5
are closed.
