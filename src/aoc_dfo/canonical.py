"""Canonical Turtle serialization (NFR-2): one deterministic form so diffs show real changes."""

from __future__ import annotations

import hashlib
from pathlib import Path

from rdflib import BNode, Graph

HEADER = (
    "# AOC-DFO — public, unclassified content only (HANDLING.md).\n"
    "# Canonical Turtle: format with `uv run aoc-dfo fmt`; CI rejects other layouts.\n"
)


def _relabel_bnodes(graph: Graph) -> Graph:
    """Give every blank node a label derived from its content and from what refers to it, so the
    serializer's order (it sorts blank nodes by label) is the same on every run and after a re-parse.

    A blank node's content signature is its outgoing triples, with blank objects replaced by their
    own signatures (restrictions, unions and RDF lists nest without cycles). The label adds where the
    node sits, following referrers up to named resources, so copies of one expression under different
    classes (the same restriction on two classes, or the same nested filler under two restrictions)
    stay distinct and are not merged.
    """
    bnodes = {n for t in graph for n in (t[0], t[2]) if isinstance(n, BNode)}
    if not bnodes:
        return graph
    content: dict[BNode, str] = {}

    def sig(b: BNode, path: frozenset = frozenset()) -> str:
        if b in content:
            return content[b]
        if b in path:                        # a cycle: not produced here, but do not recurse forever
            return "cycle"
        parts = sorted(f"{p.n3()} {sig(o, path | {b}) if isinstance(o, BNode) else o.n3()}"
                       for p, o in graph.predicate_objects(b))
        content[b] = hashlib.sha1("\n".join(parts).encode()).hexdigest()
        return content[b]

    ident: dict[BNode, str] = {}

    def where(b: BNode, path: frozenset = frozenset()) -> str:
        """Content plus where the node sits: its referrers, followed up to named resources, so two
        copies of one expression under different classes keep different labels."""
        if b in ident:
            return ident[b]
        if b in path:
            return "cycle"
        refs = sorted(f"{where(s, path | {b}) if isinstance(s, BNode) else s.n3()} {p.n3()}"
                      for s, p in graph.subject_predicates(b))
        ident[b] = hashlib.sha1((sig(b) + "|" + "|".join(refs)).encode()).hexdigest()
        return ident[b]

    label = {b: BNode("b" + where(b)[:16]) for b in bnodes}
    out = Graph()
    for prefix, ns in graph.namespaces():
        out.bind(prefix, ns, override=True)
    for s, p, o in graph:
        out.add((label.get(s, s), p, label.get(o, o)))
    return out


def canonical_turtle(graph: Graph) -> str:
    body = _relabel_bnodes(graph).serialize(format="turtle")
    return HEADER + "\n" + body.strip() + "\n"


def canonicalize_file(path: Path) -> str:
    return canonical_turtle(Graph().parse(path, format="turtle"))


def is_canonical(path: Path) -> bool:
    return path.read_text(encoding="utf-8") == canonicalize_file(path)
