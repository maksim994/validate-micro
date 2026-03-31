from __future__ import annotations

from typing import Any


def flatten_jsonld_items(data: Any) -> list[dict[str, Any]]:
    """Turn JSON-LD payload into a flat list of item dicts (unwrap @graph)."""
    if data is None:
        return []
    if isinstance(data, dict):
        if "@graph" in data and isinstance(data["@graph"], list):
            out: list[dict[str, Any]] = []
            for node in data["@graph"]:
                if isinstance(node, dict):
                    out.append(node)
            ctx = data.get("@context")
            if ctx is not None:
                for node in out:
                    if "@context" not in node:
                        node.setdefault("_inherited_context", ctx)
            return out
        return [data]
    if isinstance(data, list):
        items: list[dict[str, Any]] = []
        for el in data:
            items.extend(flatten_jsonld_items(el))
        return items
    return []


def iter_all_things(extracted: dict[str, Any]) -> list[tuple[str, dict[str, Any], str]]:
    """
    Yield (source, item, pointer_base) for each structured item.
    source: json_ld | microdata | rdfa
    """
    jl = extracted.get("json_ld") or []
    for i, block in enumerate(jl):
        base = f"/json_ld/{i}"
        for j, item in enumerate(flatten_jsonld_items(block)):
            if isinstance(item, dict):
                yield "json_ld", item, f"{base}/item/{j}"

    md = extracted.get("microdata") or []
    if isinstance(md, list):
        for i, item in enumerate(md):
            if isinstance(item, dict):
                yield "microdata", item, f"/microdata/{i}"

    rdfa = extracted.get("rdfa") or []
    if isinstance(rdfa, list):
        for i, item in enumerate(rdfa):
            if isinstance(item, dict):
                yield "rdfa", item, f"/rdfa/{i}"
