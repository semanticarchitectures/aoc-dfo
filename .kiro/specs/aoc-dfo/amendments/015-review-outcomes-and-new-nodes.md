# Amendment 015 — Review gate outcomes; four joint force nodes added

- Status: accepted 2026-12-10 (Kevin, in the review session; every choice below is his)
- Amends: Amendments 011, 012, 013 C6 and 014 (confirmed); the node, process and flow catalogs;
  tasks.md 3.7, 4.6, 5.7, 8.6 and 9.5
- Supersedes nothing. It confirms the decisions Claude made under the standing instruction of
  2026-12-05 and records the one change Kevin chose.

## C1. Decisions confirmed (Kevin, 2026-12-10)

| Decision | Outcome |
|---|---|
| Missing doctrinal fields are shape warnings, not violations (A011 C2) | Kept |
| KRADOS and its applications, Skyhook and Direct are gaps, not modeled (A012 C5) | Kept |
| Flows with no stated stage stay unknown (A012 C3) | Kept |
| MD-2: a task is the act tasked, a Planned Act (A001, A014) | Confirmed; MD-2 closed |
| Review gates 3.7, 4.6, 5.7 and 9.5 | Closed |

## C2. Four nodes added (Kevin chose "add all four")

Each node and its process is cited and gated like the Phase 2 catalog (`catalog/doctrine/`):

| Node | Kind | Process (agent) | Sources |
|---|---|---|---|
| joint fires element (JFE) | joint force C2 node | integrate and synchronize fires planning | JP 3-60 (term), AFDP 3-60 ch 2 |
| joint collection management board (JCMB) | joint force C2 node | manage collection requests | AFDP 3-60 stage 1, ch 2 |
| joint personnel recovery center (JPRC) | joint force C2 node | provide personnel recovery information | JP 3-30 III-10 |
| air-capable component | joint force C2 node | prepare an allocation request | JP 3-30 III-6.e.3.b and c |

The air-capable component is generic. JP 3-30 speaks of "each air-capable component" without naming
the component commands, so no particular component is modeled.

## C3. Flows these nodes unblock

Four flows were added, verified like the others (A012 C1). That brings the total to 26.

- the TET sends the approved TNL to the JFE (AFDP 3-60 stage 2), after the TNL is approved;
- the ISRD sends the draft JIPCL to the JCMB for approval (AFDP 3-60 stage 2), when the JFC delegates
  JIPCL coordination to the JFACC;
- an air-capable component sends an ALLOREQ to the JFACC (JP 3-30 III-6.e.3.b), after the
  apportionment decision;
- the JAOC sends the SORTIEALOT back to the components (JP 3-30 III-6.e.3.c), as required.

Three gaps became flows. The SORTIEALOT flow was not a recorded gap; it became modelable once the
air-capable component existed. The JPRC exchange stays a gap: the source says the JPRC's information
"goes into the PR portion of the ATO SPINS" but names no recipient. Its reason now says so. Exchanges
not modeled: 15 → 12.

## C4. Build settles in passes

The diagrams and the gap report read the ontology modules from disk, so `uv run aoc-dfo build` now
repeats until a pass changes nothing (at most three). One pass after a flow change left the stage
diagrams stale. `build --check` and the two-process determinism test are unchanged.

## C5. Release (8.6), decided

Kevin's choices: version **0.1.0**, published as a **GitHub release only**, after the gates close
(C1). Versioned w3id redirects are left for later. Amendment 013 C6 is resolved.

## Task list changes

- 3.7, 4.6, 5.7, 9.5: closed (C1).
- 8.6: proceeds as C5.
