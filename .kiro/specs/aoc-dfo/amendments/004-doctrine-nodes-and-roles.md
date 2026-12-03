# Amendment 004 — Doctrine nodes as kinds; `dfo:Role`; AOC cells

- Status: Proposed (2026-11-30), in the task 2.1 pull request. C1 decided by Kevin 2026-11-30;
  the rest takes effect when Kevin approves it.
- Amends: AOC-DFO-DES v1.1 (§3.1), design decision D-8
- Found while starting task 2.1.

## C1. ENSIM's "Role" is `dfo:Role` (decided)

ENSIM's org-doctrine model has a `Role` record type for personnel positions (e.g. Senior Air
Defense Officer). AOC-DFO reuses the name (D-8): `dfo:Role`.

- `dfo:Role` ⊑ CCO **Organization Member Role** ("a Role that inheres in an Agent in virtue of the
  responsibilities that Agent is expected to fulfill as a member of some Organization").
- Each position is a subclass, e.g. `dfo:SeniorAirDefenseOfficerRole`, with
  `cco:has_organizational_context some <C2 node class>` for the node it belongs to.
- Correction to design §3.1: it says CCO 2.2 has no Organization Role. CCO 2.2 has no class of
  that name, but its Organization Member Role is the right parent, so no BFO-level role class is
  needed. `dfo:EndpointRole` (§3.6, message endpoints) is a different thing and is unchanged.

## C2. Doctrinal nodes are classes, not individuals

Design §3.1 and R2.1 allow divisions and teams as "subclass or instance". AFMAN 13-1AOC
describes every AOC, not one: each real AOC (e.g. the 609th) has its own Combat Plans Division.
So the doctrinal nodes are **classes** (`dfo:CombatPlansDivision` ⊑ `dfo:AOCDivision`), with
structure as axioms (`dfo:CombatPlansDivision ⊑ continuant part of some dfo:AirOperationsCenter`).
Particular AOCs and their units, when a scenario or the KB needs them, are individuals of these
classes. ENSIM's records for the AOC divisions align to the classes.

## C3. `dfo:AOCCell`

AFMAN 13-1AOC Vol 3 names cells and elements below or beside teams (Dynamic Targeting Cell,
Analysis Cell, Imagery Support Element, Personnel Recovery Coordination Cell and others). They are
neither divisions nor teams. `dfo:AOCCell` ⊑ `dfo:C2Node` holds them, alongside `dfo:AOCDivision`
and `dfo:AOCTeam`.

## C4. Specialty and support teams carry no part-of axiom

Chapter 8's specialty and support teams are C2 nodes of the AOC's organization chart (Figure 2.3)
but "agencies external to the AOC organization provide many of these capabilities" (para 8.1). So
they are `dfo:AOCTeam` or `dfo:AOCCell` subclasses **without** a part-of axiom to any division or
to the AOC. A source-backed relation (e.g. the Weather Specialty Team is "administratively
assigned to the COD", para 8.8) is recorded as a note until a property for it passes the CQ gate.

## C5. Source of the node and role catalog

Nodes and roles are kept in `catalog/doctrine/c2nodes.csv` and `roles.csv`, one row each with its
anchored citations, and generated into `aoc-doctrine.ttl` (`uv run aoc-dfo doctrine`). The citation
gate checks every row.
