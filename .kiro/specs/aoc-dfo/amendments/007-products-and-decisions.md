# Amendment 007 — Doctrinal products and decisions

- Status: Accepted (2026-12-04, approved by Kevin). C1–C4 decided while starting task 2.5; C5–C7
  approved with the task 2.5 PR (#13).
- Amends: AOC-DFO-DES v1.1 (§3.1, "Products" and "Decisions and tasks")
- Builds on Amendment 005 C4 (decisions moved to task 2.5).

## C1. A core set of 27 products (decided)

R3.1 asks for each product named in JP 3-30, AFDP 3-0.1 and AFMAN 13-1AOC Vol 3. The first cut is a
core set: R3.1's own list, the products each AOC division's mission paragraph names, and the inputs
and outputs of the air tasking cycle. More are added when a flow needs one.

- Prescriptive: JAOP, AOD, air apportionment recommendation, MAAP, ATO, ACO, SPINS, CTO, ITO, ACP,
  AADP, ROE, RSTA annex, ISR synchronization matrix, restricted target list, no-strike list.
- Designative: joint target list, candidate target list, target nomination list, JIPTL, CPCL, JIPCL.
- Descriptive: BDA report, MISREP, INTSUM, operational assessment report.
- Representational: common tactical picture.

R3.1's "RTL/JTL" is two products. Its "ITO" is the integrated tasking order, which AFDP 3-0.1
describes as where JADC2 should take the ATO, not a fielded product; it is modeled with a note and no
producer.

## C2. Two axes: function category and, where plain, form (decided)

Each product sits under one of CCO 2.2's four ICE categories by what it does (R3.2), with the reason
as a `skos:scopeNote`. Where doctrine makes the form plain, it also sits under a CCO Media Content
Entity class: reports under **Report**, target and collection lists under **List**. CCO 2.2 keeps the
two axes apart so that a class can be on both.

Where a more specific CCO prescriptive class fits, it is used in place of the bare category: **Plan**
(JAOP, MAAP, ACP, AADP, RSTA annex, ISR synchronization matrix), **Process Regulation** (ROE,
restricted target list), **Process Prohibition** (no-strike list).

## C3. The no-strike and restricted target lists are prescriptive (decided)

Design §3.1 proposed the target lists as designative. The no-strike list protects the entities it
lists from attack, and the restricted target list carries engagement restrictions: both regulate
engagement. So the NSL is a Process Prohibition and the RTL a Process Regulation, both also Lists.
The JTL, candidate target list, TNL and JIPTL stay designative, as proposed: they designate targets,
and the ATO, not the list, tasks forces against them.

## C4. Decisions are the approvals doctrine assigns (decided)

Twelve decisions, each one that a source assigns to a named role or node with an approval verb:

| Decision | Agent |
|---|---|
| approve air apportionment, the JIPTL, the ACP, the AADP | JFC role |
| approve the AOD, the TNL, the draft JIPTL, the CPCL, the MAAP | JFACC role |
| approve ATO and ACO changes; approve a dynamic target engagement | Chief of Combat Operations role |
| approve the ACO (on behalf of the ACA) | C2 Planning Team |

Decisions that doctrine describes without a clear approver (retasking, reattack) are left for later.

## C5. Decision agents are nodes or bearers of roles (approved)

Design §3.1 says a decision's `cco:has_agent` is "node or role". A role is not an agent in CCO
(`has agent` ranges over Agent), so a role-held decision is written
`has_agent some (bearer_of some <role>)`, and a node-held one `has_agent some <node>`.

## C6. `dfo:informedBy` and `dfo:isInformationArtifactType` are defined in the doctrine module (approved)

- `dfo:informedBy` (object property, domain `dfo:Decision`, range CCO ICE), as design §3.1 describes.
  ENSIM's `informedBy` lists participants; AOC-DFO's lists products. That difference is already noted
  in `docs/ensim-alignment.md`.
- `dfo:isInformationArtifactType` (annotation property, `xsd:boolean`) is defined where it is first
  needed, so the doctrine module does not depend on the threads module. Design §3.6 and R13.2 are
  unchanged: it is a flag, not a metaclass. Every product class carries it as `true`.

## C7. The ISR synchronization matrix is a plan (approved)

Design §3.1 proposed it as descriptive. AFMAN 13-1AOC Vol 3 has the ISR Operations Team "develop and
publish" it (para 6.5.4.4.3) and requires that "the ATO accurately reflects the intended scheduling
and employment of ISR … assets as depicted on" it (para 6.6.2.3.7). It prescribes ISR employment, so
it is a CCO Plan.

## Not modeled

- Producers outside the modeled nodes: the JTL, RTL, NSL, ROE and JIPCL come from the JFC, the JTCB,
  the JCMB or higher authority. The MISREP comes from tasked units. These products have no producing
  process (R3.3 applies "when a product is produced by a node").
- `dfo:Task` (MD-2) is left for the threads layer.
