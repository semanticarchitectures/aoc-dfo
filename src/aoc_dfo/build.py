"""Clean build of every generated artifact, in memory (task 8.5; NFR-2; Amendment 013).

``artifacts()`` returns each generated file's path and exact text, built from the catalogs, the
registry and the corpus alone. ``uv run aoc-dfo build`` writes them; ``--check`` compares them with
the committed files and writes nothing. The determinism test runs the build in two fresh processes
with different hash seeds and requires byte-identical output, equal to what is committed.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

from . import REPO_ROOT
from .canonical import canonical_turtle


def _module(name: str, body) -> tuple[Path, str]:
    from .modules import BY_NAME, header_graph

    m = BY_NAME[name]
    g = header_graph(m) + body
    for prefix, ns in body.namespaces():
        g.bind(prefix, ns)
    return m.path, canonical_turtle(g)


def artifacts() -> dict[Path, str]:
    from .align import align_graph
    from .diagrams import OUT_DIR as DIAGRAMS, diagrams
    from .doctrine import doctrine_graph
    from .domain import domain_graph
    from .flows import flows_graph
    from .gaps import OUT as GAPS, report
    LABEL_MAP = REPO_ROOT / "docs" / "cco-label-map.md"
    from .labelmap import render_markdown, resolve_tokens, spec_tokens
    from .messages import messages_graph, msgstruct_graph
    from .provenance import SOURCES_PATH, render_sources, sources_dataset, vocab_graph
    from .shapes import OUT as SHAPES, shapes_graph
    from .synthetic import OUT as SYNTHETIC, synthetic_graph
    from .threads import DATA_OUT, SHAPES_OUT, scenarios_graph, shapes_graph as thread_shapes, threads_graph

    out: dict[Path, str] = {}
    for name, build in (("aoc-prov", vocab_graph), ("aoc-doctrine", doctrine_graph),
                        ("aoc-domain", domain_graph), ("aoc-msgstruct", msgstruct_graph),
                        ("aoc-messages", messages_graph), ("aoc-flows", flows_graph),
                        ("aoc-threads", threads_graph), ("aoc-align", align_graph)):
        path, text = _module(name, build())
        out[path] = text
    out[SOURCES_PATH] = render_sources(sources_dataset())
    out[SHAPES] = canonical_turtle(shapes_graph())
    out[SYNTHETIC] = canonical_turtle(synthetic_graph())
    out[DATA_OUT] = canonical_turtle(scenarios_graph())
    out[SHAPES_OUT] = canonical_turtle(thread_shapes())
    out.update({DIAGRAMS / n: t for n, t in diagrams().items()})
    out[GAPS] = report()
    out[LABEL_MAP] = render_markdown(resolve_tokens(spec_tokens())[0])
    return out


def digests() -> dict[str, str]:
    """Relative path -> SHA-256 of the built text, for comparing builds across processes."""
    return {str(p.relative_to(REPO_ROOT)): hashlib.sha256(t.encode("utf-8")).hexdigest()
            for p, t in sorted(artifacts().items())}


def differences() -> list[str]:
    """Generated files whose committed text differs from a clean build."""
    return [str(p.relative_to(REPO_ROOT)) for p, t in sorted(artifacts().items())
            if not p.exists() or p.read_text(encoding="utf-8") != t]


def write(max_passes: int = 3) -> list[Path]:
    """Write every artifact, repeating until a pass changes nothing: the diagrams and the gap report
    read the ontology modules from disk, so after a module changes they need a second pass."""
    written: set[Path] = set()
    for _ in range(max_passes):
        changed = False
        for path, text in sorted(artifacts().items()):
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
                written.add(path)
                changed = True
        if not changed:
            return sorted(written)
    raise RuntimeError(f"build did not settle in {max_passes} passes")
