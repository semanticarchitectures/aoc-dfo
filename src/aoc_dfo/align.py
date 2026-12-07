"""Alignment module: ENSIM's org-doctrine terms to AOC-DFO and CCO (task 5.3; AKS ADR 0016;
Amendment 010 C5, resolved 2026-12-06).

ENSIM mints its own IRIs under ``https://w3id.org/ensim/`` (generated from its JSON Schema, ENSIM PR #2,
commit ``bca76b7``, vocabulary version 0.1.0). AOC-DFO aligns to them here with SKOS mapping
properties: annotations, so the alignment records correspondence without pulling ENSIM's vocabulary
into AOC-DFO's reasoning closure. Nothing imports ``aoc-align`` (design §3.7, R14.3).

Only terms that exist on both sides are aligned. ``Interaction``, ``CommsLink``, ``commsLink`` and
``viaSystem`` were added with the flow model (Amendment 012 C7); ENSIM's C2Node ``function``
values are enumeration strings, not IRIs, so their mapping to process kinds stays in
``docs/ensim-alignment.md``.
"""

from __future__ import annotations

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, SKOS

from .doctrine import CCO, DFO

ENSIM = Namespace("https://w3id.org/ensim/")
ENSIM_PIN = ("ENSIM org-doctrine vocabulary 0.1.0, generated from its JSON Schema at "
             "semanticarchitectures/ensim commit bca76b7 (2026-12-06)")
MODULE = URIRef("https://w3id.org/aoc-dfo/aoc-align")

# (ENSIM term, SKOS relation, AOC-DFO or CCO term, note)
ALIGNMENTS = [
    ("Organization", SKOS.exactMatch, CCO.ont00001180,
     "AOC-DFO uses CCO's Organization directly."),
    ("Role", SKOS.exactMatch, DFO.Role,
     "Same name, same kind (Kevin, 2026-11-30); dfo:Role ⊑ CCO Organization Member Role."),
    ("C2Node", SKOS.exactMatch, DFO.C2Node,
     "Same name, same kind. AOC-DFO's doctrinal nodes are classes; an ENSIM record corresponds to a "
     "dfo:C2Node subclass, or to an instance of one once ENSIM names a particular AOC (Amendment 004 C2)."),
    ("DoctrineProcess", SKOS.exactMatch, DFO.DoctrineProcess,
     "Same name, same kind; ENSIM's steps correspond to occurrent parts, producesArtifact to cco:has_output."),
    ("Decision", SKOS.exactMatch, DFO.Decision,
     "Same name, same kind; their informedBy differ (see ensim:informedBy)."),
    ("informedBy", SKOS.relatedMatch, DFO.informedBy,
     "ENSIM's informedBy names the nodes (roles, systems) whose information feeds a decision; "
     "AOC-DFO's names the doctrinal products the decision weighs."),
    ("Interaction", SKOS.narrowMatch, DFO.DataFlow,
     "ENSIM's Interaction is any doctrinal edge in its interaction network, including organizational "
     "relationships (Operates, Commands, Deploys); a dfo:DataFlow is the narrower case of a "
     "transmission of a message or product from a producer to consumers (Amendment 012 C7)."),
    ("CommsLink", SKOS.relatedMatch, DFO.CommunicationChannel,
     "ENSIM's CommsLink describes one hop's medium, protocol and message format; a "
     "dfo:CommunicationChannel is the network type a flow runs over."),
    ("commsLink", SKOS.relatedMatch, DFO.viaChannel,
     "ENSIM's commsLink gives a hop's medium; dfo:viaChannel gives the channel type a flow runs over."),
    ("viaSystem", SKOS.closeMatch, DFO.viaSystem,
     "Both name the system a flow is relayed through; ENSIM's range is any System, AOC-DFO's a "
     "dfo:C2System."),
    ("System", SKOS.narrowMatch, DFO.C2System,
     "AOC-DFO's C2 systems (TBMCS, JADOCS, GCCS-J, JTT) are the C2 part of ENSIM's System."),
    ("System", SKOS.broadMatch, CCO.ont00000995,
     "ENSIM's System is representative equipment or infrastructure personnel interact with (aircraft, "
     "communications, access control, airdrop mechanisms): each is a CCO Material Artifact, and its "
     "aircraft are CCO Aircraft."),
]


def align_graph() -> Graph:
    g = Graph()
    for prefix, ns in (("dfo", DFO), ("cco", CCO), ("ensim", ENSIM), ("skos", SKOS), ("dcterms", DCTERMS)):
        g.bind(prefix, ns)
    g.add((MODULE, DCTERMS.references, URIRef(str(ENSIM))))
    g.add((MODULE, SKOS.editorialNote, Literal(f"Aligned to {ENSIM_PIN} (AKS ADR 0016).", lang="en")))
    for term, relation, target, note in ALIGNMENTS:
        g.add((ENSIM[term], relation, target))
        g.add((ENSIM[term], SKOS.scopeNote, Literal(note, lang="en")))
    return g
