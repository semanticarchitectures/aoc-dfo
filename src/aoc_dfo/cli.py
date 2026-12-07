"""Command line: ``uv run aoc-dfo <command>``."""

from __future__ import annotations

import argparse
import sys

from . import ONTOLOGY_DIR, REPO_ROOT
from .canonical import canonical_turtle, canonicalize_file
from .handling import scan
from .labelmap import render_markdown, resolve_tokens, spec_tokens
from .modules import MODULES, header_graph
from .pins import verify_pins
from .registry import check_registry

LABEL_MAP = REPO_ROOT / "docs" / "cco-label-map.md"


def cmd_headers(args: argparse.Namespace) -> int:
    """Write generated headers for modules that have no content yet (or all, with --force)."""
    for m in MODULES:
        if m.path.exists() and not args.force:
            print(f"skip {m.path.name} (exists; use --force to regenerate)")
            continue
        m.path.write_text(canonical_turtle(header_graph(m)), encoding="utf-8")
        print(f"wrote {m.path.relative_to(REPO_ROOT)}")
    return 0


def cmd_fmt(args: argparse.Namespace) -> int:
    for path in sorted(ONTOLOGY_DIR.glob("*.ttl")):
        path.write_text(canonicalize_file(path), encoding="utf-8")
    return 0


def cmd_labelmap(args: argparse.Namespace) -> int:
    found, missing = resolve_tokens(spec_tokens())
    LABEL_MAP.write_text(render_markdown(found), encoding="utf-8")
    print(f"wrote {LABEL_MAP.relative_to(REPO_ROOT)} ({len(found)} terms)")
    for m in missing:
        print(f"UNRESOLVED {m}", file=sys.stderr)
    return 1 if missing else 0


def cmd_check(args: argparse.Namespace) -> int:
    """Fast checks without pytest: pins, registry, handling."""
    problems = verify_pins() + check_registry() + scan()
    for p in problems:
        print(p, file=sys.stderr)
    print("ok" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


def cmd_prov(args: argparse.Namespace) -> int:
    """Regenerate ontology/aoc-prov.ttl and provenance/sources.trig from code and registry."""
    from .modules import BY_NAME
    from .provenance import vocab_graph, write_sources

    m = BY_NAME["aoc-prov"]
    g = header_graph(m) + vocab_graph()
    for prefix, ns in vocab_graph().namespaces():
        g.bind(prefix, ns)
    m.path.write_text(canonical_turtle(g), encoding="utf-8")
    print(f"wrote {m.path.relative_to(REPO_ROOT)}")
    print(f"wrote {write_sources().relative_to(REPO_ROOT)}")
    return 0


def cmd_doctrine(args: argparse.Namespace) -> int:
    """Regenerate ontology/aoc-doctrine.ttl from catalog/doctrine/*.csv."""
    from .doctrine import doctrine_graph
    from .modules import BY_NAME

    m = BY_NAME["aoc-doctrine"]
    body = doctrine_graph()
    g = header_graph(m) + body
    for prefix, ns in body.namespaces():
        g.bind(prefix, ns)
    m.path.write_text(canonical_turtle(g), encoding="utf-8")
    print(f"wrote {m.path.relative_to(REPO_ROOT)}")
    return 0


def cmd_messages(args: argparse.Namespace) -> int:
    """Regenerate ontology/aoc-domain.ttl, aoc-msgstruct.ttl, aoc-messages.ttl (catalog/messages,
    catalog/elements) and aoc-align.ttl (the ENSIM alignment)."""
    from .messages import messages_graph, msgstruct_graph
    from .modules import BY_NAME

    from .align import align_graph
    from .domain import domain_graph

    for name, build in (("aoc-domain", domain_graph), ("aoc-msgstruct", msgstruct_graph),
                        ("aoc-messages", messages_graph), ("aoc-align", align_graph)):
        m = BY_NAME[name]
        body = build()
        g = header_graph(m) + body
        for prefix, ns in body.namespaces():
            g.bind(prefix, ns)
        m.path.write_text(canonical_turtle(g), encoding="utf-8")
        print(f"wrote {m.path.relative_to(REPO_ROOT)}")
    return 0


def cmd_elements(args: argparse.Namespace) -> int:
    """Check catalog/elements/extracted.csv against the corpus and regenerate elements.csv and gaps.csv."""
    from .elements import write

    for path in write():
        print(f"wrote {path.relative_to(REPO_ROOT)}")
    return 0


def cmd_flows(args: argparse.Namespace) -> int:
    """Regenerate ontology/aoc-flows.ttl from catalog/flows/ (tasks 7.1 to 7.4)."""
    from .flows import flows_graph
    from .modules import BY_NAME

    m = BY_NAME["aoc-flows"]
    body = flows_graph()
    g = header_graph(m) + body
    for prefix, ns in body.namespaces():
        g.bind(prefix, ns)
    m.path.write_text(canonical_turtle(g), encoding="utf-8")
    print(f"wrote {m.path.relative_to(REPO_ROOT)}")
    return 0


def cmd_threads(args: argparse.Namespace) -> int:
    """Regenerate ontology/aoc-threads.ttl, data/threads/scenarios.ttl and shapes/threads.ttl (Phase 9)."""
    from .build import _module
    from .threads import DATA_OUT, SHAPES_OUT, scenarios_graph, shapes_graph, threads_graph

    path, text = _module("aoc-threads", threads_graph())
    path.write_text(text, encoding="utf-8")
    DATA_OUT.write_text(canonical_turtle(scenarios_graph()), encoding="utf-8")
    SHAPES_OUT.write_text(canonical_turtle(shapes_graph()), encoding="utf-8")
    for p in (path, DATA_OUT, SHAPES_OUT):
        print(f"wrote {p.relative_to(REPO_ROOT)}")
    return 0


def cmd_synthetic(args: argparse.Namespace) -> int:
    """Regenerate data/synthetic/ato-cycle.ttl from data/synthetic/scenario.yaml (tasks 8.1, 8.2)."""
    from .synthetic import OUT, synthetic_graph

    OUT.write_text(canonical_turtle(synthetic_graph()), encoding="utf-8")
    print(f"wrote {OUT.relative_to(REPO_ROOT)}")
    return 0


def cmd_build(args: argparse.Namespace) -> int:
    """Rebuild every generated artifact (task 8.5). With --check, write nothing and report files whose
    committed text differs from a clean build."""
    from .build import differences, write

    if args.check:
        diff = differences()
        for d in diff:
            print(f"differs from a clean build: {d}")
        return 1 if diff else 0
    for path in write():
        print(f"wrote {path.relative_to(REPO_ROOT)}")
    return 0


def cmd_gaps(args: argparse.Namespace) -> int:
    """Regenerate docs/gap-report.md (task 8.4; R11.4)."""
    from .gaps import write

    print(f"wrote {write().relative_to(REPO_ROOT)}")
    return 0


def cmd_diagrams(args: argparse.Namespace) -> int:
    """Regenerate docs/diagrams/ (task 7.5): one Mermaid flowchart per stage, from the ontology."""
    from .diagrams import write

    for path in write():
        print(f"wrote {path.relative_to(REPO_ROOT)}")
    return 0


def cmd_shapes(args: argparse.Namespace) -> int:
    """Regenerate shapes/messages.ttl (tasks 6.1, 6.2). With --datatypes, first refresh
    catalog/elements/datatypes.csv from the NIEM ingest cache (``aoc-dfo ingest niem``)."""
    from .shapes import OUT, build_datatypes, shapes_graph

    if args.datatypes:
        from .ingest.niem import FACETS_PATH

        if not FACETS_PATH.exists():
            print(f"{FACETS_PATH.relative_to(REPO_ROOT)} missing: run `aoc-dfo ingest niem` first")
            return 1
        n = build_datatypes(FACETS_PATH)
        print(f"wrote catalog/elements/datatypes.csv ({n} rows)")
    OUT.write_text(canonical_turtle(shapes_graph()), encoding="utf-8")
    print(f"wrote {OUT.relative_to(REPO_ROOT)}")
    return 0


def cmd_cq(args: argparse.Namespace) -> int:
    from .cq import run

    problems = run(update=args.update)
    for p in problems:
        print(p, file=sys.stderr)
    print("CQ suite: " + ("ok" if not problems else f"{len(problems)} difference(s)"))
    return 1 if problems else 0


def cmd_validate(args: argparse.Namespace) -> int:
    from .validate import data_graph, run_shapes

    conforms, _, text = run_shapes(data_graph())
    print(text if not conforms else "provenance shapes: conforms")
    return 0 if conforms else 1


def cmd_citations(args: argparse.Namespace) -> int:
    from .citations import catalog_citations, check, rdf_citations

    cites = rdf_citations() + catalog_citations()
    problems = check(cites)
    for p in problems:
        print(p, file=sys.stderr)
    print(f"{len(cites)} citations, {len(problems)} unresolved")
    return 1 if problems else 0


def cmd_ingest(args: argparse.Namespace) -> int:
    if args.source == "niem":
        from .ingest import niem

        m = niem.build(niem.fetch())
        print(f"NIEM {m['tag']} @ {m['commit'][:12]}: {m['row_counts']}")
    elif args.source == "afman-v3":
        from .ingest import afman

        m = afman.build(afman.fetch())
        print(f"{m['source_id']}: {m['counts']}")
    elif args.source == "afman-v2":
        from .ingest import afman

        m = afman.build(afman.fetch(afman.V2), manual=afman.V2)
        print(f"{m['source_id']}: {m['counts']}")
    elif args.source == "afdp":
        from .ingest import afdp

        for pub in afdp.PUBS.values():
            m = afdp.build(pub)
            print(f"{m['source_id']}: {m['counts']}")
    elif args.source == "jp-3-30":
        from .ingest import jointpub

        m = jointpub.build(jointpub.JP_3_30_2019)
        print(f"{m['source_id']}: {m['counts']}")
    elif args.source == "jp-3-60":
        from .ingest import jointpub

        m = jointpub.build(jointpub.JP_3_60_2018)
        print(f"{m['source_id']}: {m['counts']} ({m['corrections_applied']} OCR corrections)")
    return 0


def cmd_site(args: argparse.Namespace) -> int:
    from pathlib import Path

    from .site import build_site

    versions = build_site(Path(args.out))
    print(f"built {args.out} (versions: {', '.join(versions)})")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="aoc-dfo")
    sub = parser.add_subparsers(dest="command", required=True)
    h = sub.add_parser("headers", help="generate ontology module headers")
    h.add_argument("--force", action="store_true")
    h.set_defaults(func=cmd_headers)
    sub.add_parser("fmt", help="rewrite ontology/*.ttl in canonical Turtle").set_defaults(func=cmd_fmt)
    sub.add_parser("labelmap", help="regenerate docs/cco-label-map.md").set_defaults(func=cmd_labelmap)
    sub.add_parser("check", help="pins, registry and handling checks").set_defaults(func=cmd_check)
    sub.add_parser("prov", help="regenerate aoc-prov.ttl and provenance/sources.trig").set_defaults(func=cmd_prov)
    sub.add_parser("flows", help="generate ontology/aoc-flows.ttl (build-flows)").set_defaults(func=cmd_flows)
    sub.add_parser("threads", help="generate the mission-thread layer (Phase 9)").set_defaults(
        func=cmd_threads)
    sub.add_parser("synthetic", help="generate the synthetic ATO-cycle dataset (task 8.1)").set_defaults(
        func=cmd_synthetic)
    bp = sub.add_parser("build", help="rebuild every generated artifact (task 8.5)")
    bp.add_argument("--check", action="store_true", help="compare with committed files; write nothing")
    bp.set_defaults(func=cmd_build)
    sub.add_parser("gaps", help="generate docs/gap-report.md (task 8.4)").set_defaults(func=cmd_gaps)
    sub.add_parser("diagrams", help="generate docs/diagrams/ from the flows (task 7.5)").set_defaults(
        func=cmd_diagrams)
    sp = sub.add_parser("shapes", help="generate shapes/messages.ttl (build-shapes)")
    sp.add_argument("--datatypes", action="store_true",
                    help="refresh catalog/elements/datatypes.csv from the NIEM ingest cache first")
    sp.set_defaults(func=cmd_shapes)
    sub.add_parser("validate", help="run SHACL provenance shapes").set_defaults(func=cmd_validate)
    sub.add_parser("doctrine", help="regenerate aoc-doctrine.ttl from catalog/doctrine").set_defaults(func=cmd_doctrine)
    sub.add_parser("messages", help="regenerate aoc-domain, aoc-msgstruct and aoc-messages from catalog/messages and catalog/elements").set_defaults(func=cmd_messages)
    sub.add_parser("elements", help="check extracted elements and regenerate catalog/elements").set_defaults(func=cmd_elements)
    q = sub.add_parser("cq", help="run the competency questions against their golden answers")
    q.add_argument("--update", action="store_true", help="rewrite the golden answers")
    q.set_defaults(func=cmd_cq)
    sub.add_parser("citations", help="check every citation resolves to an ingested anchor").set_defaults(func=cmd_citations)
    i = sub.add_parser("ingest", help="ingest a registered source into anchored text or tables")
    i.add_argument("source", choices=["niem", "afman-v3", "afman-v2", "jp-3-60", "jp-3-30", "afdp"])
    i.set_defaults(func=cmd_ingest)
    s = sub.add_parser("site", help="build the GitHub Pages site that w3id IRIs redirect to")
    s.add_argument("--out", default="site")
    s.set_defaults(func=cmd_site)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
