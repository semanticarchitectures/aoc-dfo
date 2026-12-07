"""Competency-question suite (R10.3, R10.4): run each CQ's SPARQL and diff against its golden answer.

The query graph is the AOC-DFO modules (``ontology/*.ttl``, not the vendored imports): CQs ask about
AOC-DFO's own told axioms. A CQ marked ``data: true`` runs over the modules plus the instance data in
``data/`` (Amendment 013), so the other CQs' answers do not depend on the dataset. Golden answers are CSV files, ``cq/answers/<id>.csv``, with IRIs written
in prefixed form so they read as text.
"""

from __future__ import annotations

import csv
import io
from pathlib import Path

import yaml
from rdflib import Graph, URIRef

from . import ONTOLOGY_DIR, REPO_ROOT

CQ_DIR = REPO_ROOT / "cq"
SHORT = {
    "https://w3id.org/aoc-dfo/ontology#": "dfo:",
    "https://www.commoncoreontologies.org/": "cco:",
    "http://purl.obolibrary.org/obo/": "obo:",
    "https://w3id.org/aoc-dfo/data/synthetic/": "syn:",
    "https://w3id.org/aoc-dfo/data/threads/": "thr:",
    "https://w3id.org/aoc-dfo/source/": "src:",
}
DATA_DIR = REPO_ROOT / "data"


def module_graph() -> Graph:
    g = Graph()
    for path in sorted(ONTOLOGY_DIR.glob("*.ttl")):
        g.parse(path, format="turtle")
    return g


def data_graph() -> Graph:
    """Modules, instance data, and the source registry (tiers, availability, superseding editions)."""
    from rdflib import Dataset

    from .provenance import SOURCES_PATH

    g = module_graph()
    for path in sorted(DATA_DIR.rglob("*.ttl")):
        g.parse(path, format="turtle")
    ds = Dataset()
    ds.parse(SOURCES_PATH, format="trig")
    for s, p, o, _ in ds.quads((None, None, None, None)):
        g.add((s, p, o))
    return g


def _cell(v) -> str:
    if v is None:                     # an unbound OPTIONAL variable
        return ""
    s = str(v)
    if isinstance(v, URIRef):
        for long, short in SHORT.items():
            if s.startswith(long):
                return short + s[len(long):]
    return s


def answer(g: Graph, prefixes: str, sparql: str) -> str:
    res = g.query(prefixes + sparql)
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow([str(v) for v in res.vars])
    for row in res:
        w.writerow([_cell(v) for v in row])
    return out.getvalue()


def register(path: Path = CQ_DIR / "register.yaml") -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def run(update: bool = False, cq_dir: Path = CQ_DIR) -> list[str]:
    reg = register(cq_dir / "register.yaml")
    g = module_graph()
    gd = None
    problems = []
    for q in reg["questions"]:
        if q.get("data"):
            gd = gd if gd is not None else data_graph()
        got = answer(gd if q.get("data") else g, reg["prefixes"], q["sparql"])
        path = cq_dir / "answers" / f"{q['id']}.csv"
        if update:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(got, encoding="utf-8")
            continue
        if got.count("\n") <= 1:
            problems.append(f"{q['id']}: no answer rows")
        if not path.exists():
            problems.append(f"{q['id']}: no golden answer ({path.relative_to(REPO_ROOT)})")
        elif path.read_text(encoding="utf-8") != got:
            problems.append(f"{q['id']}: answer differs from {path.relative_to(REPO_ROOT)}")
    return problems
