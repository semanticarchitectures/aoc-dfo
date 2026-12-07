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
    def memo(parts_of) -> dict[BNode, str]:
        """Hash every blank node from the hashes of the blank nodes it depends on, iteratively (an
        RDF list of thousands of members is a chain that deep). A dependency already on the stack is
        a cycle and counts as the string "cycle"; none are produced here."""
        done: dict[BNode, str] = {}
        for root in bnodes:
            if root in done:
                continue
            stack, on_stack = [root], {root}
            while stack:
                b = stack[-1]
                pending = [d for d in parts_of.deps(b)
                           if isinstance(d, BNode) and d not in done and d not in on_stack]
                if pending:
                    stack.append(pending[0])
                    on_stack.add(pending[0])
                    continue
                done[b] = parts_of.hash(b, lambda d: done.get(d, "cycle"))
                stack.pop()
                on_stack.discard(b)
        return done

    class Content:                           # outgoing triples, blank objects by their signatures
        deps = staticmethod(lambda b: [o for o in graph.objects(b)])

        @staticmethod
        def hash(b, h):
            parts = sorted(f"{p.n3()} {h(o) if isinstance(o, BNode) else o.n3()}"
                           for p, o in graph.predicate_objects(b))
            return hashlib.sha1("\n".join(parts).encode()).hexdigest()

    content = memo(Content)

    class Where:                             # content plus referrers, followed up to named resources
        deps = staticmethod(lambda b: [s for s in graph.subjects(None, b)])

        @staticmethod
        def hash(b, h):
            refs = sorted(f"{h(s) if isinstance(s, BNode) else s.n3()} {p.n3()}"
                          for s, p in graph.subject_predicates(b))
            return hashlib.sha1((content[b] + "|" + "|".join(refs)).encode()).hexdigest()

    ident = memo(Where)

    label = {b: BNode("b" + ident[b][:16]) for b in bnodes}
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
