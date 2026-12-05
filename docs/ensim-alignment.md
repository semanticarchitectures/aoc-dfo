# ENSIM alignment

Status: draft (2026-10-22; Role and C2Node rows updated 2026-11-30; DoctrineProcess and Decision rows 2026-12-04). Satisfies R14.1.

**`aoc-align.ttl` is waiting on an umbrella decision (Amendment 010 C5).** ENSIM is JSON Schema, so its types have no IRIs; axioms need IRIs for them, and minting those is a shared-model choice (AGENTS.md). Until the umbrella settles it, this table is the alignment. `Interaction` and `CommsLink` map once `dfo:DataFlow` (Phase 7) and `dfo:CommunicationChannel` (Phase 9) exist.

ENSIM source, pinned: [semanticarchitectures/ENSIM](https://github.com/semanticarchitectures/ENSIM)
commit `aa7b714` (2026-09-15), `packages/org-doctrine-model/schema/*.schema.json` and generated
`types/*.ts`. ENSIM is a JSON Schema / TypeScript model, not OWL, so alignment is a mapping table.
ENSIM is not modified (umbrella portfolio: read as a pinned snapshot).

| ENSIM type | ENSIM fields (key) | AOC-DFO | Correspondence | Notes |
| --- | --- | --- | --- | --- |
| `Organization` | id, name | `cco:Organization` | same kind | AOC-DFO uses CCO's class directly |
| `Role` | id, name | `dfo:Role` ⊑ CCO Organization Member Role; one subclass per position, with `has organizational context` some C2 node | same name, same kind (Kevin, 2026-11-30) | CCO 2.2 has no class named Organization Role, but Organization Member Role fits (Amendment 004 C1) |
| `C2Node` | organizationId, `function` ∈ {Tasking, Coordination, Reporting, ExecutionMonitoring}, producesArtifacts | `dfo:C2Node` ⊑ `cco:Organization`; `dfo:AOCDivision`, `dfo:AOCTeam`, `dfo:AOCCell` | same name, same kind | ENSIM `function` maps to the `dfo:DoctrineProcess` the node is agent of, not to a node attribute. `organizationId` ≈ BFO `continuant part of`. AOC-DFO's doctrinal nodes are classes (kinds); an ENSIM record for, say, the AMD corresponds to `dfo:AirMobilityDivision`, or to an instance of it once ENSIM names a particular AOC (Amendment 004 C2) |
| `DoctrineProcess` | ordered `steps` (actor role/node/organization, producesArtifact) | `dfo:DoctrineProcess` ⊑ `cco:PlannedAct`, with `cco:has_agent some <node>` | same name, same kind | ENSIM steps ≈ occurrent parts; `producesArtifact` ≈ `cco:has_output` a doctrinal product. ENSIM's node `function` values map to process kinds (Amendment 005 C5): Tasking → `dfo:TaskingProcess`, Coordination → `dfo:CoordinationProcess`, Reporting → `dfo:ReportingProcess`, ExecutionMonitoring → `dfo:ExecutionMonitoringProcess`; AOC-DFO adds planning, assessment, intelligence and support |
| `Decision` | roleId, informedBy (participants), criteria, possibleOutcomes | `dfo:Decision` ⊑ `cco:PlannedAct`, with `cco:has_agent some (bearer_of some <role>)` or `some <node>` | same name, same kind (chosen 2026-10-22: local, align later) | ENSIM `roleId` ≈ the role whose bearer is agent (Amendment 007 C5). ENSIM `informedBy` lists participants; AOC-DFO `dfo:informedBy` lists artifact types (doctrinal products). Reconcile at alignment |
| `System` | type ∈ {Aircraft, Communications, …}, commsLink | `dfo:C2System`; `cco:Aircraft` for aircraft | partial | ENSIM mixes platforms and C2 systems in one type; AOC-DFO splits them |
| `Interaction` | from, to, interactionType, commsLink, viaSystem | `dfo:DataFlow` ⊑ `cco:ActOfCommunication` | close | `from`→`cco:has_agent`, `to`→`cco:has_recipient`, `viaSystem`→`dfo:viaSystem`. Only interaction types Commands/Informs/CoordinatesWith are data flows |
| `CommsLink` | mode ∈ {Verbal, Digital, Mixed}, medium, protocol, format | `dfo:CommunicationChannel` + `dfo:FormatStandard` | close | `medium`/`protocol` → channel type; `format` → format standard |
| `Mission`, `MissionReport`, `TaskingRequest` | — | candidates: `dfo:MissionPackage`, MISREP product, AIRSUPREQ content | to review | Admit only under the CQ gate |

Divergences that would need an umbrella ADR (R14.2): none so far.

## Record level (not started)

ENSIM's `c2nodes.json` and `roles.json` already cite AFMAN 13-1AOC Vol 3 for the AOC divisions and
positions. Linking each ENSIM record id to its AOC-DFO class (in `aoc-align`) needs read access to
ENSIM's data files, which the 2026-11-30 build session did not have. ENSIM's `doctrineSource.section`
is free text ("25 Jun 2024 edition, §2.3.8"); most map directly to AFMAN `para-…` anchors.
