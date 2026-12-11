# Implementation Plan — AOC Data Flow Ontology (AOC-DFO)

**Spec ID:** AOC-DFO-TSK
**Version:** 1.1
**Status:** Approved (Kevin Kelly, 2026-11-11)
**Date:** 2026-10-22 (baseline v1.0: 2026-09-04)
**Traces to:** AOC-DFO-REQ v1.1, AOC-DFO-DES v1.1
**Repo:** all tasks land in `semanticarchitectures/aoc-dfo` unless marked *(umbrella)*.
**Amendments:** [001](amendments/001-aks-role-pins-od1-od4-mission-threads.md); [002](amendments/002-citation-form-and-niem-usmtf.md) (accepted 2026-11-11) — citation form, provenance module, NIEM USMTF vocabulary; [003](amendments/003-archived-copy-jp-3-30.md) (accepted) — archived JP 3-30 (2019); [004](amendments/004-doctrine-nodes-and-roles.md) (accepted 2026-12-03) — doctrine nodes as kinds, `dfo:Role`, AOC cells

Conventions: tasks are ordered for execution; `[ ]` incomplete, `[x]` done; each task cites the
requirements it satisfies. Phases 0–1 are sequential; Phases 2–4 can overlap once their inputs exist;
Phase 9 (threads) starts after Phase 7 has its first flows; "Continuous" runs throughout.
Tasks changed or added by Amendment 001 are marked *(A001)*.

## Phase 0 — Scoping and setup

- [x] **0.1** Resolve OD-1 to OD-4 and record them. OD-2/OD-3 by umbrella ADR 0006; OD-1/OD-4 and the rest in Amendment 001. _Requirements: R12.3_ *(A001)*
- [x] **0.1a** *(umbrella)* Select the shared BFO 2020 and CCO pins and record them in the umbrella's ontology steering pin table. _Requirements: R6.1_ *(A001)*
- [x] **0.2** Scaffold the repository per design §8: single uv project (Python 3.12), src-layout, module directories, `HANDLING.md`, `AGENTS.md`, README linking the umbrella, LICENSE (Apache 2.0) and NOTICE, `corpus-controlled/` gitignored. _Requirements: R12.1, R12.5, R12.6_ *(A001)*
- [x] **0.3** Vendor BFO and CCO at the shared pin under `ontology/imports/` with `PINS.yaml` (commit, path, SHA-256, license), write `catalog-v001.xml`, and add the pin-hash and catalog-resolution checks. Write `docs/conformance.md` from the umbrella ontology rules (GMNS's conformance spec is not published; reconcile later). _Requirements: R6.1, R6.6, R6.7, NFR-4_ *(A001)*
- [x] **0.4** Create the seven ontology module headers (six core + `aoc-align`) with IRIs, version IRIs and the `owl:imports` graph of design §8, and the `owl:imports` contract test. _Requirements: R12.2, R14.3_ *(A001)*
- [x] **0.5** CI: pin and catalog checks, module contract, Turtle parse and canonical serialization, handling-marking grep, registry schema check, `cco:` label-map check, ROBOT reason (HermiT) and report, SHACL and CQ jobs (empty until later phases). _Requirements: R12.4, NFR-1, NFR-2, NFR-3_ *(A001)* — done 2026-10-22; SHACL and CQ jobs are placeholders until shapes/ and cq/ have content
- [x] **0.6** *(umbrella)* Add the repo URL to the umbrella README and portfolio, and the AOC-DFO spec to `docs/specs-index.md`. _Requirements: R12.6_ *(A001)*

## Phase 1 — Source corpus and provenance

- [x] **1.1** Define the ProvenanceEnvelope as a PROV-O pattern (`prov:Entity` per source version, named graph per version, `dfo:anchor`, `dfo:sourceTier`, `dfo:handlingCaveat`, `dfo:supersededBy`) and its SHACL shape; mirror it in the `registry.yaml` schema. _Requirements: R1.1, R1.7, R8.6_ *(A001)* — done 2026-11-11 (citation form per Amendment 002)
- [x] **1.2** Populate `corpus/registry.yaml` with Tier 1a sources from design §2.1 and register Tier 1b/Tier 2 sources as `unavailable` and NATO surrogates as `verify-availability`. _Requirements: R1.3, R1.4, R1.6_ *(A001: updated 2026-10-22)*
- [x] **1.3** Build the ingest script: PDF/HTML → anchored Markdown with paragraph, figure and table anchors preserved. Ingest AFMAN 13-1AOC Vol 3 first. _Requirements: R1.2_ *(A001)* — done 2026-11-11 for AFMAN 13-1AOC Vol 3 (`ingest/afman.py`, 2,146 segments). Output is anchored JSON lines (`corpus/text/<id>/segments.jsonl`), the corpus interface's format (task 1.5), not Markdown. The AFMAN has no tables; its 11 figures are transcribed from their images (2026-11-29) as separate `fig-<n>-transcribed` segments. JP ingest (`ingest/jointpub.py`) added 2026-11-29 for JP 3-60 (2018): OCR text with 79 logged corrections checked against the page images, 23 figures transcribed.
- [x] **1.4** Build the schema ingest for NIEM 6.0 MilOps and MIM: XSD/model → element tables with element-path anchors. _Requirements: R1.2, R5.1_ *(A001)* — done 2026-11-11 for NIEM 6.0 mo and usmtf; MIM deferred (site unreachable)
- [x] **1.5** Stand up the corpus MCP server (search, fetch-by-anchor, list-sources) for extraction agents. _Requirements: R5.4_ — done 2026-11-11 (`aoc-dfo-mcp`)
- [x] **1.6** CI check: any ontology assertion or catalog row lacking a provenance link fails the build. _Requirements: R1.2_ — done 2026-11-11 (`aoc-dfo citations`: anchors must exist in ingested sources)
- [ ] **1.7** *(A001)* For each joint publication, find whether a public earlier edition exists on an official or long-standing government mirror; record it with `dfo:supersededBy` the current edition. _Requirements: R1.5, R1.6_ — in progress: candidates in `corpus/joint-pub-editions.md`; JP 3-30 2019 used from an archive (Amendment 003); JP 3-30 2019 and JP 3-60 2018 downloaded, title pages checked, hashed and registered 2026-11-11; others pending

## Phase 2 — Doctrine layer

- [x] **2.1** Extract AOC divisions and teams from AFMAN 13-1AOC Vol 3, AFMAN 13-1AOC Vol 2 and AFDP 3-0.1; model as `dfo:C2Node` subclasses/instances with roles. _Requirements: R2.1_ *(A001)* — done 2026-12-03: 44 nodes and 33 positions from AFMAN 13-1AOC Vol 3 (Amendment 004; `catalog/doctrine/`); AFMAN Vol 2 (IRD) and AFDP 3-0.1 (A-staff codes, AOC organization) added as labels and citations. AFDP 3-0.1 moved AOC internal organization out of AFDP-level doctrine (foreword), so it adds no units
- [x] **2.2** Extract external nodes (JFC/JOC, JFACC staff, component LNOs, TACS elements, ISR nodes, coalition AOC) from AFDP 3-0.1, AFDP 3-52, AFI 13-114 Vol 3 and the public JP 3-30 edition. _Requirements: R2.2_ *(A001)* — done 2026-12-03: 41 nodes and 8 positions in six categories under `dfo:C2Node` (`JointForceC2Node`, `AirComponentStaffElement`, `LiaisonElement`, `TACSElement`, `ISRNode`, and `ComponentAirC2Node` for other Services' air C2 agencies, added at review), plus `JointAirOperationsCenter` and `CombinedAirOperationsCenter` for coalition AOC, and the WOC and RAMCC as plain C2 nodes; the AOC is now a `TACSElement`. Sources: AFDP 3-0.1 ch. 3, AFDP 3-03 ch. 2, AFDP 3-52 ch. 3 and app. C, AFDP 3-60 app. B, JP 3-30 (2019) ch. II and apps. E–G, AFMAN 13-1AOC Vol 3 paras 1.3.8, 2.4, 8.2, 8.3. AFI 13-114 Vol 3 is unavailable. Not modeled: subordination (ASOC to AOC, TACP to ASOC; a relation for 2.3), commander and authority roles (JFC, JFACC, COMAFFOR, ACA, AADC; 2.3), Army AAGS and SOAGS elements (named in the sources but not described as agencies), and JSTARS, BACN, TOC-L, ASOG/ASOS. CQ-D4
- [x] **2.3** Extract doctrinal processes per node, reporting lines and authority roles; model as `dfo:DoctrineProcess` subclasses with agents, `dfo:subordinateTo`, and CCO Authority Role subclasses, all with provenance. _Requirements: R2.3, R14.1_ *(A001, A005)* — done 2026-12-04: 76 mission-level processes in eight kinds (every node is an agent of at least one), 5 reporting lines, 6 authority roles (JFC, JFACC, COMAFFOR, ACA, AADC, SCA); CQ-D5 to CQ-D7. Decisions moved to 2.5 (A005 C4).
- [x] **2.4** Model the six air tasking cycle stages (AFDP 3-60) with ordering and stated durations. _Requirements: R2.4_ *(A001, A006)* — done 2026-12-04: `dfo:AirTaskingCycle` with six stages ordered by `bfo:precedes`, each with its task 2.3 processes as occurrent parts (a weaponeering process added, so 77 processes in all); force execution `dfo:typicalDuration "PT24H"`; the 72-hour planning span and the loop back from assessment are notes (A006); CQ-D8.
- [x] **2.5** Extract doctrinal products; classify under CCO 2.2 ICE categories with written rationale per class; relate producing acts to products; flag each as an information artifact type. Model `dfo:Decision` with agents (node or role), provenance and `dfo:informedBy` the product classes. _Requirements: R3.1, R3.2, R3.3, R13.2, R14.1_ *(A001, A005, A007)* — done 2026-12-04: 27 products under CCO categories with a rationale each, plus Plan, Process Regulation or Process Prohibition and Report or List where plain; produced by 22 process links; 12 approval decisions (JFC, JFACC, CCO roles, C2 Planning Team) informed by products; CQ-D9 to CQ-D11.
- [x] **2.6** Write doctrine-layer CQs (minimum 8) with SPARQL; add to `cq/register.yaml`. _Requirements: R10.1_ — done 2026-12-05: CQ-D1 to CQ-D11 with golden answers; a test checks that every `dfo:` class and property names a registered CQ and that every doctrine CQ is used.
- [x] **2.7** Review gate: doctrine layer reviewed against sources; reasoner consistent. _Requirements: NFR-1_ — approved by Kevin 2026-12-05 on the review packet `docs/reviews/2.7-doctrine-layer-review.md`. Phase 2 complete.

## Phase 3 — Message structure and catalog

- [x] **3.1** Author `aoc-msgstruct.ttl`: set/segment/field/group classes, format-standard instances (under Prescriptive ICE), structural properties. _Requirements: R6.5_ *(A001, A008)* — done 2026-12-05: structural classes under Media Content Entity (A008 C1), six format-standard individuals, structural properties.
- [x] **3.2** Define `catalog/messages.csv` schema (id, standard, version, conveyed products, tier, notes). _Requirements: R4.1_ — done 2026-12-05 at `catalog/messages/messages.csv` (A008 C6).
- [x] **3.3** Extract message types associated with AOC functions from public doctrine and system documentation: USMTF sets, J-series, VMF K-series, MTF-XML, NIEM-MilOps exchanges (names and purposes only). _Requirements: R4.3_ *(A001, A008)* — done 2026-12-05: 24 message types named in the ingested doctrine; standard stated only where a public source states it (A008 C3).
- [x] **3.4** Identify unstructured flows (chat, briefings, voice) from doctrine and catalog them with the medium named. _Requirements: R4.2_ — done 2026-12-05: chat, voice, MAAP briefing, VTC, email, published document, each with its medium (A008 C4).
- [x] **3.5** Map each doctrinal product and inter-node exchange to at least one catalog entry; log unmapped flows. _Requirements: R4.2_ — done 2026-12-05 for products: 12 conveyed, 15 logged in `catalog/messages/unmapped-products.csv`; inter-node exchanges map with tasks 7.x (A008 C7).
- [x] **3.6** Build the `build-messages` generator: `messages.csv` → `aoc-messages.ttl` (IBE + ICE per type, `conveysProduct`, `conformsToStandard`, artifact-type flag). _Requirements: R4.4, R13.2_ *(A001, A008)* — done 2026-12-05: `uv run aoc-dfo messages`; CQ-M1 to CQ-M3.
- [x] **3.7** Review gate: catalog completeness against Phase 2 products and flows. — review packet: `docs/reviews/3.7-message-catalog-review.md` (2026-12-05). — closed 2026-12-10 by Kevin (A015 C1).

## Phase 4 — Element extraction and canonical vocabulary

- [x] **4.1** Build the canonical element vocabulary from NIEM 6.0 MilOps, then MIM; assign each canonical element a stable ID and provenance. _Requirements: R5.1, R5.2_ *(A001, A009)* — done 2026-12-05 by task 1.4's NIEM 6.0 ingest: stable ID = NIEM qname, provenance `NIEM-6.0#<qname>`; MIM not reachable (A009 C1).
- [x] **4.2** Define `catalog/elements.csv` schema (element id, message type, name, datatype, cardinality, definition ref, canonical mapping, tier, gap status). _Requirements: R5.2_ — done 2026-12-05: `catalog/elements/elements.csv` (generated) with element id, message type, segment, name, datatype, cardinality, definition ref, canonical, match, tier, gap status, citation.
- [x] **4.3** Build the element extraction agent (Claude Code + corpus MCP) for public schema-defined message types; emit rows with provenance. _Requirements: R5.4_ — done 2026-12-05: `uv run aoc-dfo elements` verifies agent-extracted rows (quote in cited segment, qname in NIEM) and generates the catalog; no message type has a public schema, so elements come from doctrine (A009 C2, C3). 22 elements.
- ~~**4.4** Tier 2 ingest and mapping~~ — removed by Amendment 001 (OD-1: public sources only).
- [x] **4.5** Generate placeholder elements per message type with `dfo:sourceTier "2-unavailable"` and no invented definitions; map name-only elements or log `no-canonical-equivalent`. _Requirements: R5.3, R5.5_ *(A001, A009)* — done 2026-12-05: 18 placeholders (`2-unavailable`, no definition); 5 `no-canonical-equivalent` entries in `catalog/elements/gaps.csv` (A009 C4).
- [x] **4.6** Review gate: element rows spot-checked against source anchors (sample ≥10%). — review packet: `docs/reviews/4.6-element-review.md` (2026-12-05). — closed 2026-12-10 by Kevin (A015 C1).

## Phase 5 — BFO/CCO mapping and domain layer

- [x] **5.1** Author `docs/mapping-rules.md` (MR-1 to MR-9) including the MR-2 decision table for CCO 2.2 ICE categories. _Requirements: R6.2, R6.3_ *(A001, A010)* — done 2026-12-05: `docs/mapping-rules.md`, with the MR-2 decision table (A010).
- [x] **5.2** Author `aoc-domain.ttl`: reuse CCO 2.2 classes; add only CQ-gated classes (ACM types, mission package, sortie, target nomination) with provenance. _Requirements: R7.1, R7.2, R6.4_ *(A001, A010)* — done 2026-12-05: `dfo:Sortie` only; CCO 2.2 and BFO cover the rest; ACM types, mission package and target nomination not needed by any CQ yet (A010 C1).
- [x] **5.3** Author `docs/ensim-alignment.md` and `aoc-align.ttl` (ENSIM names, `Interaction`/`CommsLink` mapping); add KB and GMNS alignment when their ontologies exist at the shared pin. _Requirements: R7.3, R14.1, R14.3_ *(A001, A010)* — done 2026-12-06: document current; `aoc-align.ttl` generated with SKOS mappings to ENSIM's IRIs (A010 C5 resolved by AKS ADR 0016).
- [x] **5.4** Extend `build-messages` to emit element ICE subclasses with `cco:is_about` restrictions to domain classes per MR-2/MR-3. _Requirements: R6.3_ — done 2026-12-05: 22 element classes under `dfo:MessageField` and their MR-2 category, `is about` per MR-3, SKOS-matched to NIEM; one named segment (A010 C2–C4).
- [x] **5.5** Run the conformance checklist; record any delta for later reconciliation with GMNS's conformance spec. _Requirements: R6.6_ *(A001, A010)* — done 2026-12-05: `docs/conformance.md` v0.2; C15 referential check added (`tests/test_referential.py`); delta against GMNS's spec recorded.
- [x] **5.6** Write mapping/domain CQs (minimum 10). _Requirements: R10.1, R10.2_ — done 2026-12-05: CQ-X1 to CQ-X10.
- [x] **5.7** Review gate: reasoner consistent over full import closure; no ungated new classes. _Requirements: NFR-1_ — review packet: `docs/reviews/5.7-mapping-domain-review.md` (2026-12-05). — closed 2026-12-10 by Kevin (A015 C1).

## Phase 6 — SHACL shapes

- [x] **6.1** Build the `build-shapes` generator: one node shape per message type from `elements.csv`, enforcing required cardinality and datatypes/enumerations. _Requirements: R8.1, R8.2, R8.3, R8.5_ *(A011)* — done 2026-12-06: `uv run aoc-dfo shapes` writes `shapes/messages.ttl` (24 message shapes, 17 field value shapes); no public cardinality, so field presence is a warning (A011 C2); facets only as NIEM publishes them (A011 C3).
- [x] **6.2** Implement Tier 2-unavailable handling: constrain only Tier 1a-supported facts; emit a `sh:description` limitation note. _Requirements: R8.4_ *(A011)* — done 2026-12-06 (A011 C4).
- [x] **6.3** Unit-test the generator with hand-built positive and negative instances for three representative message types (one per major standard). *(A011)* — done 2026-12-06: ATO message (USMTF), Link 16 J-series, VMF K-series (`tests/test_shapes.py`).

## Phase 7 — Flow model

- [x] **7.1** Define `catalog/flows.csv` schema (producer, consumer(s), message type, stage, trigger, channel, system, provenance). _Requirements: R9.1, R9.2_ *(A001, A012)* — done 2026-12-06: `catalog/flows/{flows,systems,channels,gaps}.csv`, verified against the corpus (A012 C1, C2).
- [x] **7.2** Extract flows from AFMAN 13-1AOC Vol 3 and doctrine per air tasking cycle stage; record triggers with anchors. _Requirements: R9.2_ *(A001, A012)* — done 2026-12-06: 22 flows, 15 recorded gaps; stages derived or cited, 9 unknown (A012 C1–C4).
- [x] **7.3** Model systems (KRADOS and its applications, TBMCS, JADOCS, GCCS-J, DCGS) as `dfo:C2System` implementing standards; attach channels and systems where Tier 1a sources support it; mark unknown otherwise. _Requirements: R9.3, R9.4_ *(A001, A012)* — done 2026-12-06, narrowed: TBMCS, JADOCS, GCCS-J, JTT modeled; KRADOS and its applications are not in any public source and are gaps; channels Link 16 and JARN (A012 C5, C6).
- [x] **7.4** Build the `build-flows` generator: `flows.csv` → `aoc-flows.ttl` as `cco:ActOfCommunication` subclasses/instances. _Requirements: R9.1_ *(A012)* — done 2026-12-06: `uv run aoc-dfo flows` (A012 C1).
- [x] **7.5** Build the diagram generator: SPARQL → Mermaid per stage; commit outputs under `docs/diagrams/`. _Requirements: R9.5_ *(A012)* — done 2026-12-06: `uv run aoc-dfo diagrams` → `docs/diagrams/` (A012).
- [x] **7.6** Write flow CQs (minimum 12), including dependency-trace queries (product → elements → originating message → node). _Requirements: R10.2_ *(A012)* — done 2026-12-06: CQ-F1 to CQ-F13 (A012).

## Phase 8 — Validation dataset and release

- [x] **8.1** Design a synthetic 72-hour ATO cycle scenario (units, targets, airspace, missions) with no real operational data; mark all instances synthetic. _Requirements: R11.1, R11.2_ *(A013)* — done 2026-12-06: `data/synthetic/scenario.yaml`, Exercise NOTIONAL LANTERN, three ATO periods; every individual `dfo:isSynthetic true` (A013 C1, C2).
- [x] **8.2** Generate ≥50 synthetic message instances spanning all catalog categories; validate against shapes to zero unintended violations. _Requirements: R11.3_ *(A013)* — done 2026-12-06: `uv run aoc-dfo synthetic` → 72 messages, all 24 types; zero violations, zero warnings (A013 C1).
- [x] **8.3** Execute the full CQ suite (≥30, including CQ-T1 to CQ-T6); store golden answers; enable CI diffing. _Requirements: R10.1, R10.3, R10.4_ *(A001, A013)* — done 2026-12-06 for the 38 existing CQs, diffed in CI; CQ-T1 to CQ-T6 are task 9.4 (A013 C3).
- [x] **8.4** Generate the gap report from `dfo:sourceTier` and `dfo:supersededBy` annotations. _Requirements: R11.4_ *(A001, A013)* — done 2026-12-06: `uv run aoc-dfo gaps` → `docs/gap-report.md` (A013 C4).
- [x] **8.5** Verify deterministic Turtle serialization across two clean builds. _Requirements: NFR-2_ *(A013)* — done 2026-12-06: `uv run aoc-dfo build --check`; two fresh-process builds byte-identical (A013 C5).
- [ ] **8.6** Release v1.1: tag, changelog, updated spec set, amendment log closed for the release. _Requirements: R12.3, R14.4_ *(A001, A013)* — moved after Phase 9; version number, announcement and review-gate choices open for Kevin (A013 C6). Decided 2026-12-10: 0.1.0, GitHub release only (A015 C5).

## Phase 9 — Mission-thread layer *(A001, new)*

- [x] **9.1** Author `aoc-threads.ttl`: `dfo:MissionThreadScenario`, `dfo:TransmissionStep`, `dfo:CommunicationChannel` (+ CQ-gated subclasses), `dfo:EndpointRole` (+ capability-profile subclasses), the `dfo:step*` annotation properties, `dfo:realizesFlow`, `dfo:fallbackFor`. _Requirements: R13.1, R13.2_ *(A014)* — done 2026-12-06: `uv run aoc-dfo threads` → `aoc-threads.ttl`; 7 endpoint roles; channel types in `aoc-flows` (A014 C1, C2).
- [x] **9.2** Write the thread shapes: required step properties, `dfo:stepOrder` uniqueness per scenario, and SHACL-SPARQL subclass checks for every `dfo:step*` reference. _Requirements: R13.3, R13.4, R8.6_ *(A014)* — done 2026-12-06: `shapes/threads.ttl` with SHACL-SPARQL root checks (A014 C4).
- [x] **9.3** Author three synthetic scenarios in `data/threads/`: nominal; degraded channel with a fallback step; a counterair or CAS thread crossing to a TACS node. Each step links to the doctrinal flow it realizes, or is reported by CQ-T2. _Requirements: R11.5, R13.5, R13.7_ *(A014)* — done 2026-12-06: three synthetic scenarios, 9 steps, 5 realizing flows (A014 C3).
- [x] **9.4** Write CQ-T1 to CQ-T6 with SPARQL and golden answers; CQ-T6 returns a gap entry until a public source supports an unmanned endpoint. _Requirements: R13.6, R10.2_ *(A014)* — done 2026-12-06: CQ-T1 to CQ-T6; CQ-T6 returns the MD-4 gap (A014 C6).
- [x] **9.5** Review gate: scenario classification check (R13.7 guardrail) on every scenario PR; resolve or carry MD-1 to MD-4. *(A014)* — review packet `docs/reviews/9.5-thread-scenarios-review.md`; gate open for Kevin (A014). — closed 2026-12-10 by Kevin (A015 C1).

## Continuous (all phases)

- [ ] **C.1** Log every scope, design, or requirement change as a numbered amendment under `.kiro/specs/aoc-dfo/amendments/`. _Requirements: R12.3_ *(A001)*
- [ ] **C.2** Keep CI green on every merge: pins, contract, ROBOT reason and report, SHACL, conformance, CQ suite, handling grep. _Requirements: R12.4_ *(A001)*
- [ ] **C.3** Keep `docs/ensim-alignment.md` and `aoc-align.ttl` current as doctrine classes are added. _Requirements: R14.1_ *(A001)*
- [ ] **C.4** *(A001)* Never change a pin here first. Follow the umbrella pin table; update vendored files and hashes in one PR when it changes. _Requirements: R6.1, R14.2_

## Dependencies and sequencing notes

- Phase 4 runs the public-only path (4.5); 4.4 is removed (OD-1).
- Phase 5.4 depends on 4.1–4.3 (elements exist) and 5.2 (domain classes exist).
- Phase 6 depends on 4.x complete; Phase 7.5 depends on 7.4.
- Phase 8.2 depends on Phase 6 complete. Phase 9.3 depends on 7.4 (flows to realize) and 9.2.
- A Foundry projection (OD-4) is out of scope for v1.x; open a separate spec after 8.6 if needed.
