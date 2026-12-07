# Amendment 012 — Flow model as built

- Status: C1–C8 accepted (2026-12-06), decided by Claude under Kevin's standing instruction of
  2026-12-05, for review with the Phase 8 validation gate (Phase 7 lists no review gate).
- Amends: AOC-DFO-DES v1.1 §3.5 (flow properties, systems), requirements R9.2 and R9.3 as applied;
  tasks.md 7.1 to 7.6
- Found while building tasks 7.1 to 7.6.

## C1. Flows are classes, verified like elements

A flow is a class under `dfo:DataFlow` ⊑ `cco:ActOfCommunication`, the same class-level pattern as
doctrine processes and decisions: `cco:has_agent some <producer>`, `cco:has_recipient some
<consumer>` for each consumer, and `cco:has_input some <Message>Carrier` for each message type it
carries. A product it carries is `cco:has_input some (cco:InformationBearingEntity and
obo:BFO_0000101 some <Product>)`. A producer or consumer that is a position or authority role is
written `bearer of some <Role>`, as decisions are. "C2 nodes" in general is `dfo:C2Node`.

`catalog/flows/flows.csv` is checked like the element catalog (A009): every row's quotes must occur
in their cited corpus segments, and its producer, consumers, messages, products, decision, channel
and system must exist. `uv run aoc-dfo flows` generates `aoc-flows.ttl` and refuses a catalog that
fails. As built: 22 flows from AFMAN 13-1AOC Vol 3, JP 3-30, AFDP 3-03, AFDP 3-52 and AFDP 3-60.

## C2. Both ends named, or it is a gap

A row needs quotes that name both its producer and its consumer. A list heading such as "TET will:"
or "COD will:" names the subject of the items under it. Many paragraphs say "disseminate the X"
without naming who receives it, or name a sender or receiver the node catalog does not hold (the joint
fires element, the JCMB, the JPRC, the service components, combat units). Those are recorded in
`catalog/flows/gaps.csv` with the quote and the reason (15 entries), not modeled.

## C3. Stage: derived or cited, otherwise unknown (R9.2 as applied)

R9.2 says every flow is assigned a stage. A flow's stage is taken from the doctrine catalog when the
process producing its product is a part of a stage (A006), or from a stage paragraph that places the
exchange in a stage (`stage_citation`). Otherwise no stage is asserted: 9 of the 22 flows have no
stated stage (Army requests through the BCD, airspace requests through the liaisons, the ROE to the
C2 Plans Team, the air picture and CTP flows, CAS requests over the JARN, and mission reports to the
SIDO team). CQ-F10 lists them, and the Phase 8 gap report carries them. Guessing a stage would
defeat the provenance rule.

A stage has its flows as occurrent parts (`obo:BFO_0000117`), as it has its processes. The design's
`dfo:occursInStage` is not minted.

## C4. Triggers and decisions

The design's `dfo:triggeredBy` is replaced by two existing or simpler terms. When a flow follows a
catalogued decision, it is `obo:BFO_0000062` (preceded by) some that decision (3 flows: after the AOD
and the MAAP are approved). The trigger's wording is the annotation `dfo:trigger`, which must appear
in the flow's own quotes (10 flows). A trigger is a phrase from the source, not a class, so it stays an
annotation.

## C5. Systems: only what public sources describe (R9.4 as applied)

`dfo:C2System` ⊑ `cco:InformationProcessingArtifact`. Systems are individuals. The four with public
descriptions are modeled: TBMCS (AFDP 3-60), JADOCS (AFDP 3-60), GCCS-J (AFMAN 13-1AOC Vol 3) and JTT
(AFDP 3-60, added because it is the joint targeting tool of record). The design named KRADOS and its
applications (Slapshot, Triton, Spacer, Jigsaw, MaiTai), Skyhook and Direct. **None of them except
Triton appears in any ingested public source.** Triton and AF DCGS appear by name only. They are
recorded in `catalog/flows/systems.csv` as `name-only` or `not-in-corpus` gaps, not modeled. No
source in the corpus says which message standard a system implements, so `dfo:implementsStandard` is
not minted.

A flow runs through a system (`dfo:viaSystem value <system>`) only where its quotes name that system.
TBMCS is on 3 flows (ATO dissemination, per JP 3-30 II-10.b.3, and the MAAP's export) and GCCS-J on 1
(the CTP).

## C6. Channels: only where stated (R9.3)

`dfo:CommunicationChannel` ⊑ `cco:TelecommunicationNetwork` is defined here in `aoc-flows`, not in
`aoc-threads`, because flows need it first; `aoc-threads` imports `aoc-flows`. Two channel types have
a flow that a source places on them: `dfo:Link16Network` (dynamic tasking to C2 nodes, AFMAN
13-1AOC Vol 3 para 5.5.2.5.2) and `dfo:JointAirRequestNet` (CAS requests from TACPs to the ASOC, AFDP
3-03). Other channel types (voice nets, chat, SIPRNet services) are left to Phase 9's CQ gate.

## C7. ENSIM alignment extended

With the flow model in place, `aoc-align` adds: `ensim:Interaction` `skos:narrowMatch` `dfo:DataFlow`
(an ENSIM Interaction may be an organizational relationship such as Operates or Commands; a data flow
is the narrower case). `ensim:CommsLink` `skos:relatedMatch` `dfo:CommunicationChannel`.
`ensim:commsLink` `skos:relatedMatch` `dfo:viaChannel`. `ensim:viaSystem` `skos:closeMatch`
`dfo:viaSystem`. `ensim:System` `skos:narrowMatch` `dfo:C2System`. All are SKOS annotations (A010 C5).

## C8. Two smaller judgments recorded

- AFMAN 13-1AOC Vol 3 para 8.5.1 names "ACM requests from all airspace users" as the Airspace
  Management Team's input. So the "airspace requests" the NALE and SOLE coordinate with the ACA (AFDP
  3-52) are modeled as ACM request messages. The rows' notes say so.
- A CAS request over the JARN is modeled as an air support request message: the catalog's AIRSUPREQ
  covers preplanned and immediate CAS. Link 16 traffic is modeled as J-series messages.

## Diagrams and CQs

- 7.5: `uv run aoc-dfo diagrams` writes one Mermaid flowchart per stage, plus one for flows with no
  stated stage, to `docs/diagrams/`. It uses SPARQL over the ontology, not the catalog, and is checked
  current in tests.
- 7.6: CQ-F1 to CQ-F13 (13 CQs) cover R10.2 (a) consumers of a product, (b) the dependency trace from
  product to fields to message to originating node (CQ-F7), (c) flows per stage and (d) message types
  per channel. They also cover systems, triggers and decisions, role-based sends and receipts, inputs
  to a node, unstaged flows, decisions whose informing product reaches the decider by a flow (CQ-F11),
  and flows from outside the AOC by category. Some queries are written as sequential groups: rdflib
  reorders triples within a group, and one ordering took minutes on the flow graph.

## Task list changes

- 7.1: done as C1 and C2 (`catalog/flows/{flows,systems,channels,gaps}.csv`).
- 7.2: done as C1 to C4 (22 flows, 15 gaps).
- 7.3: done as C5 and C6, narrowed: KRADOS and its applications are gaps, not systems.
- 7.4: done (`uv run aoc-dfo flows`).
- 7.5: done.
- 7.6: done (13 CQs).
