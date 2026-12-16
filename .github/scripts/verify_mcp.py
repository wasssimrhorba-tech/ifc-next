"""Exercise the shipped stdio server with a disposable duct model."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

READ = {"ifc_list_models", "ifc_info", "ifc_count", "ifc_group", "ifc_get", "ifc_elements", "ifc_clash"}
WRITE = {"ifc_create", "ifc_edit"}


def session(exe, root, version, calls, *, write=False):
    command = [exe, "mcp", "--root", root]
    if write:
        command.append("--allow-write")
    messages = [
        {"id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "package-test", "version": "1"},
        }},
        {"method": "notifications/initialized", "params": {}},
        {"id": 2, "method": "tools/list", "params": {}},
    ]
    for i, (name, args) in enumerate(calls, 3):
        messages.append({"id": i, "method": "tools/call", "params": {"name": name, "arguments": args}})
    payload = "".join(json.dumps({"jsonrpc": "2.0", **m}) + "\n" for m in messages)
    env = {key: value for key, value in os.environ.items() if not key.startswith("IFCNEXT_")}
    run = subprocess.run(command, input=payload, text=True, encoding="utf-8", stdout=subprocess.PIPE,
                         timeout=60, check=True, env=env, cwd=root)
    replies = [json.loads(line) for line in run.stdout.splitlines()]
    assert [r["id"] for r in replies] == list(range(1, len(calls) + 3)), replies
    for reply in replies:
        assert "error" not in reply and not reply["result"].get("isError"), reply
    assert replies[0]["result"]["serverInfo"]["version"] == version
    names = [tool["name"] for tool in replies[1]["result"]["tools"]]
    assert sorted(names) == sorted(READ | WRITE if write else READ), names
    return [r["result"]["structuredContent"] for r in replies[2:]]


def verify(exe, version, folder):
    session(exe, folder, version, [])
    print("Read-only server exposes exactly seven tools.")
    source = {"model": "original.ifc"}
    target = {"model": "edited.ifc"}
    duct = {"op": "box", "class": "IfcDuctSegment", "name": "Supply", "storey": "Ground",
            "key": "supply", "min": [0, 0, 3], "max": [5, 0.5, 3.3]}
    storey = {"op": "storey", "name": "Ground", "elevation": 0}
    types = {"types": ["IfcDuctSegment"]}
    select = {**types, "select": ["id", "guid", "type"]}
    first = [
        ("ifc_create", {"path": source["model"], "schema": "IFC4", "ops": [storey, duct]}),
        ("ifc_list_models", {}),
        ("ifc_info", source),
        ("ifc_count", {**source, **types}),
        ("ifc_group", {**source, **types, "by": ["storey"]}),
        ("ifc_clash", {**source, "tests": [{"kind": "hard"}]}),
        ("ifc_elements", {**source, **select}),
    ]
    created, listed, info, count, groups, clash, elements = session(exe, folder, version, first, write=True)
    assert not created["summary"]["warnings"] and info["schema"] == "IFC4"
    assert [m["path"] for m in listed["models"]] == [source["model"]]
    assert count["count"] == 1 and groups["rows"][0]["keys"] == ["Ground"]
    assert not clash["errors"] and clash["tests"][0]["count"] == 0
    item, = elements["records"]
    original = folder / source["model"]
    before = original.read_bytes()
    ids = [item["id"]]
    moved = {**duct, "min": [0, 0, 2], "max": [5, 0.5, 2.3]}
    second = [
        ("ifc_get", {**source, "ids": ids}),
        ("ifc_edit", {**source, "output": target["model"],
                      "ops": [{"op": "delete_element", "ids": ids}, moved]}),
        ("ifc_info", target),
        ("ifc_elements", {**target, **select}),
    ]
    got, edited, saved, rows = session(exe, folder, version, second, write=True)
    assert got["entities"][0]["type"] == "IFCDUCTSEGMENT"
    assert not edited["saved"]["warnings"] and original.read_bytes() == before
    assert (folder / target["model"]).read_bytes() != before
    after, = rows["records"]
    assert after["guid"] == item["guid"]
    for kind in ("IFCDUCTSEGMENT", "IFCSHAPEREPRESENTATION", "IFCEXTRUDEDAREASOLID"):
        assert saved["types"][kind] == 1, saved["types"]
    assert {name for name, _ in first + second} == READ | WRITE
    print(f"ifcnext {version} passed all nine tools and the duct replacement check.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    with tempfile.TemporaryDirectory() as tmp:
        verify(Path(sys.argv[1]).resolve(), sys.argv[2], Path(tmp))
