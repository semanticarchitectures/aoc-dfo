# Amendment 005 — Doctrine processes, reporting lines, authority roles; decisions move to 2.5

- Status: C1–C4 decided by Kevin on 2026-12-04, while starting task 2.3. C5 (the list of process
  kinds) is proposed, for review in the task 2.3 PR.
- Amends: AOC-DFO-DES v1.1 (§3.1); tasks.md 2.3 and 2.5
- Builds on Amendment 004 (nodes and positions are classes).

## C1. Doctrine processes are mission-level, at least one per node (decided)

R2.3 asks that every node be associated with at least one `dfo:DoctrineProcess`. Processes are
drawn from each node's stated mission or responsibilities in the cited source, usually one per node
and at most three. The finer steps (who sends what to whom) come later with the flows layer.

- Each process is a class ⊑ `dfo:DoctrineProcess` ⊑ CCO **Planned Act**, with
  `cco:has_agent some <node>` (design §3.1).
- Where the sources give two nodes the same mission, one process has both as agents, written as a
  union: `has_agent some (dfo:AirSupportOperationsCenter or dfo:DirectAirSupportCenter)`. That is
  how Air Force and Marine counterparts (ASOC/DASC, CRC/TAOC) and the AOC/JAOC/CAOC share processes.
- A node that is a kind of another node is covered through it: a DCGS unit is a PED unit, so it is
  an agent of the PED unit's process.
- The catalog check fails if any node is the agent of no process.

## C2. `dfo:subordinateTo` for reporting lines (decided)

Doctrine states reporting lines between organizations: "The ASOC is directly subordinate to the
AOC" (JP 3-30 II-5.b.3), "TACPs are subordinate to the ASOC" (II-5.b.3.a). CCO 2.2 has no
organization-to-organization relationship for this. Its `is subordinate role to` relates roles.

- New object property `dfo:subordinateTo`, domain and range `dfo:C2Node`. Its definition records it
  as shorthand for the CCO pattern (a role borne by x is subordinate role to a role borne by y).
- Used only where a source states the line: ASOC → AOC or JAOC, CRC → AOC, TACP → ASOC,
  DASC → Marine TACC, TAOC → Marine TACC. Reporting lines between positions (the Combat Reports
  Cell reports to the CCO) and administrative assignment (the Weather Specialty Team is
  administratively assigned to the COD) are not modeled with it.

## C3. Commander and authority roles are CCO Authority Roles (decided)

The JFC, JFACC, COMAFFOR, ACA, AADC and space coordinating authority (SCA) roles are subclasses of
CCO **Authority Role** ("inheres in an Agent in virtue of collective acceptance of that Agent's
ability to issue binding directives"). Design §3.1 already names Authority Role for this.

- They carry no organizational context, and no organization classes are added for the forces they
  command (joint force, joint force air component).
- Who normally holds them together is an editorial note, not an axiom: the JFACC normally also
  holds the ACA and AADC roles and may hold the SCA role (JP 3-30 II-2.d.7–9). The COMAFFOR role is
  usually held by the same commander (AFDP 3-0.1).
- The AOC Commander role stays a `dfo:Role` (a position in the AOC).

## C4. Decisions move from task 2.3 to task 2.5 (decided)

Design §3.1 gives `dfo:Decision` a `dfo:informedBy` link to the artifact types that feed it. Those
types are the doctrinal products, which task 2.5 creates. So decisions are modeled with the
products in 2.5, not in 2.3. Task 2.3 covers processes, reporting lines and authority roles.

## C5. Process kinds (proposed)

Eight kinds ⊑ `dfo:DoctrineProcess` group the processes. A process may have several kinds.

| Kind | ENSIM `function` |
|---|---|
| `dfo:PlanningProcess` | (none) |
| `dfo:TaskingProcess` | Tasking |
| `dfo:ExecutionMonitoringProcess` | ExecutionMonitoring |
| `dfo:CoordinationProcess` | Coordination |
| `dfo:AssessmentProcess` | (none) |
| `dfo:ReportingProcess` | Reporting |
| `dfo:IntelligenceProcess` | (none) |
| `dfo:SupportProcess` | (none) |

ENSIM's four functions map one to one. Planning, assessment, intelligence and support are added
because the AOC's mission is stated as "plan, direct, and assess" (AFMAN 13-1AOC Vol 3 para 2.1)
and because the ISR, staff and specialty-team processes fit none of ENSIM's four.

## Task list changes

- 2.3 becomes: extract doctrinal processes per node, reporting lines and authority roles; model as
  `dfo:DoctrineProcess` subclasses with agents, `dfo:subordinateTo`, and CCO Authority Role
  subclasses, all with provenance. _Requirements: R2.3, R14.1_
- 2.5 gains: model `dfo:Decision` with agents (node or role), provenance and `dfo:informedBy` the
  product classes. _Requirements: R3.1, R3.2, R3.3, R13.2, R14.1_
