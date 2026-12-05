# Amendment 006 — Air tasking cycle: typical durations, order, stage parts

- Status: Accepted (2026-12-04, approved by Kevin with PR #12). C1–C3 decided while starting task 2.4.
- Amends: AOC-DFO-DES v1.1 (§3.1, "Air tasking cycle"); the definition of `dfo:DoctrineProcess`
  (Amendment 005)
- Found while starting task 2.4.

## C1. Stated durations are a `dfo:typicalDuration` annotation, not temporal interval axioms (decided)

Design §3.1 says durations go in "as CCO temporal intervals where doctrine states them". The only
durations doctrine states for the cycle are hedged:

- Force execution: "typically 24 hours" (AFDP 3-60, stage 5); "normally 24 hours" (JP 3-30 III-6.b).
- From objectives, effects, and guidance to the start of ATO execution: a 72-hour cycle "is fairly
  standard"; "the precise time frames should be specified in the JFC's OPLAN or the JFACC's JAOP"
  (JP 3-30 (2019) III-6.c).

An axiom such as "force execution occupies some temporal interval measured as 24 hours" would say
every force execution lasts 24 hours, which doctrine does not say. So:

- New annotation property `dfo:typicalDuration`, range `xsd:duration`: the length of time doctrine
  says a process of a kind typically or normally takes. A norm, not a constraint on instances.
- `dfo:ForceExecution` (the second part of stage 5) carries `dfo:typicalDuration "PT24H"`.
- The 72 hours span from stage 1 to the start of execution, not a whole cycle, which goes on through
  execution and assessment. No class covers that span, so it is a cited editorial note on
  `dfo:AirTaskingCycle`. That note also records that five ATOs are in progress at any time
  (AFMAN 13-1AOC Vol 3 para 2.3.3.10.7, AFDP 3-60).
- AFMAN 13-1AOC Vol 3 Figure 2.4's representative timeline (H-108 to H-0, read from the figure to
  about ±3 hours) is cited but not turned into durations.

## C2. Stages are ordered 1 to 6 by `bfo:precedes`; the loop back is a note (decided)

Each stage `⊑ bfo:precedes some` the next. Stage 6 (assessment) has no `precedes` axiom: AFMAN
Figure 2.1 draws it feeding back into stage 1, but "assessment precedes some stage 1" would claim
every cycle is followed by another, and AFDP 3-60 says assessment is interwoven through the planning
and execution stages. The loop and the overlap of stages 3 and 5 are editorial notes.

## C3. Stages have task 2.3 processes as occurrent parts (decided)

Each stage `⊑ bfo:has_occurrent_part some <process>` for the processes AFDP 3-60 and AFMAN Figure 2.1
place in it (for example, stage 3 has parts "conduct weaponeering" and "develop the master air attack plan"). This ties the
cycle to the C2 nodes through their processes. `dfo:AirTaskingCycle ⊑ has_occurrent_part some` each
stage.

`dfo:DoctrineProcess`'s definition widens from "part of a C2 node's mission" to also cover a stage or
part of the air tasking cycle, since the stages and force execution have no single C2 node as agent.

Weaponeering had no task 2.3 process; one is added for the Targets/Tactical Assessment Team, which
AFDP 3-60 says normally does it, so task 2.3 now has 77 processes.

## Task list changes

None. Task 2.4 is done as written.
