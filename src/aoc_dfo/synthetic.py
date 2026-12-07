"""Synthetic validation dataset (tasks 8.1, 8.2; R11.1 to R11.3; Amendment 013).

``data/synthetic/ato-cycle.ttl`` is generated from ``data/synthetic/scenario.yaml``: three ATO periods
of a notional 72-hour cycle, and in each period one instance of every catalogued message type (72
messages). A message instance follows Amendment 011 C1: it is typed with its content class, names its
standard, conveys instances of the doctrinal products the catalog says it conveys, and has the fields
doctrine names. A field's value sits on the Information Bearing Entity that carries it. Fields about a
target, a sortie or an area are about the scenario's synthetic individuals of those kinds.

Every individual is ``dfo:isSynthetic true`` and labelled NOTIONAL, so the provenance shape accepts it
without a source citation (design §7) and nobody mistakes it for real data (R11.2).
"""

from __future__ import annotations

import csv
from pathlib import Path

import yaml
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF, RDFS, XSD

from . import REPO_ROOT
from .doctrine import CCO, DFO, OBO, ids_of
from .messages import IBE, camel, load as load_messages
from .shapes import VALUE, load_datatypes

SCENARIO = REPO_ROOT / "data" / "synthetic" / "scenario.yaml"
OUT = REPO_ROOT / "data" / "synthetic" / "ato-cycle.ttl"
ELEMENTS = REPO_ROOT / "catalog" / "elements" / "elements.csv"
SYN = Namespace("https://w3id.org/aoc-dfo/data/synthetic/")
IS_SYNTHETIC = DFO.isSynthetic
IS_ABOUT = CCO.ont00001808
CARRIER_OF = OBO.BFO_0000101
TARGET, SORTIE, REGION = CCO.ont00000544, DFO.Sortie, CCO.ont00000472


def _ind(g: Graph, iri: URIRef, cls: URIRef, label: str) -> URIRef:
    g.add((iri, RDF.type, OWL.NamedIndividual))
    g.add((iri, RDF.type, cls))
    g.add((iri, RDFS.label, Literal(f"NOTIONAL {label}", lang="en")))
    g.add((iri, IS_SYNTHETIC, Literal(True)))
    return iri


def _slug(text: str) -> str:
    return camel(text)


def load_scenario(path: Path = SCENARIO) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _fields() -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    with ELEMENTS.open(encoding="utf-8", newline="") as f:
        for e in csv.DictReader(f):
            if e["gap_status"] != "placeholder":
                out.setdefault(e["message_type"], []).append(e)
    return out


def synthetic_graph(path: Path = SCENARIO) -> Graph:
    sc = load_scenario(path)
    g = Graph()
    for prefix, ns in (("syn", SYN), ("dfo", DFO), ("cco", CCO), ("obo", OBO)):
        g.bind(prefix, ns)
    datatypes = load_datatypes()
    fields = _fields()
    area = _ind(g, SYN[_slug(sc["area"])], REGION, sc["area"])
    for cm in sc["coordination_measures"]:
        _ind(g, SYN[_slug(cm["id"])], REGION, cm["label"])
    for p in sc["periods"]:
        targets = [_ind(g, SYN[_slug(t)], TARGET, f"target {t}") for t in p["targets"]]
        sorties = [_ind(g, SYN[_slug(s)], SORTIE, f"sortie {s} ({p['ato']})") for s in p["sorties"]]
        about = {"cco:Target": targets[0], "dfo:Sortie": sorties[0], "cco:GeospatialRegion": area}
        fill = {"ato": p["ato"], "day": p["day"], "aco_serial": p["aco_serial"],
                "target": p["targets"][0], "sortie": p["sorties"][0], "aircraft": p["aircraft"]}
        for m in load_messages():
            msg = _ind(g, SYN[f"{m.id}-{p['id']}"], DFO[m.id], f"{m.label}, ATO period {p['id']}")
            if m.standard:
                g.add((msg, DFO.conformsToStandard, DFO[m.standard]))
            for prod in ids_of(m.conveys):
                pi = _ind(g, SYN[f"{prod}-{p['id']}"], DFO[prod], f"{prod}, ATO period {p['id']}")
                g.add((msg, DFO.conveysProduct, pi))
            segments: dict[str, URIRef] = {}
            for e in fields.get(m.id, []):
                name = camel(e["name"])
                fi = _ind(g, SYN[f"{m.id}-{p['id']}-{name}"], DFO[m.id + name],
                          f"{m.label} {e['name']}, ATO period {p['id']}")
                if e["segment"]:
                    seg = segments.get(e["segment"])
                    if seg is None:
                        seg = segments[e["segment"]] = _ind(
                            g, SYN[f"{m.id}-{p['id']}-{camel(e['segment'])}"],
                            DFO[m.id + camel(e["segment"])], f"{m.label} {e['segment']}, period {p['id']}")
                        g.add((msg, DFO.hasSegment, seg))
                    g.add((seg, DFO.hasField, fi))
                else:
                    g.add((msg, DFO.hasField, fi))
                if e["about"] in about:
                    g.add((fi, IS_ABOUT, about[e["about"]]))
                raw = sc["values"][e["element_id"]]
                text = str(raw).format(**fill)
                prop, dt = (VALUE[datatypes[e["datatype"]]["base"]] if e["datatype"]
                            else (CCO.ont00001765, XSD.string))
                ibe = _ind(g, SYN[f"{m.id}-{p['id']}-{name}-carrier"], IBE,
                           f"carrier of {m.label} {e['name']}, period {p['id']}")
                g.add((ibe, CARRIER_OF, fi))
                g.add((ibe, prop, Literal(text) if dt == XSD.string else Literal(text, datatype=dt)))
    return g
