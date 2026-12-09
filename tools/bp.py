"""Helpers for building the HomeNearWork blueprints through the Unreal MCP server."""
import json, sys
import mcp as M

BP = "/Game/Mods/HomeNearWork/BP_MapLoad.BP_MapLoad"
CLS = {
    "House": "/Script/ProjectArco.House",
    "Agent": "/Script/ProjectArco.Prototype_Agent",
    "GridActor": "/Script/ProjectArco.GridActor",
    "ModAPI": "/Script/ProjectArco.ModAPI",
}
_sid = None


def call(tool, args, quiet=False):
    """Call a toolset tool. tool = 'blueprint.BlueprintTools.xxx' etc."""
    global _sid
    if _sid is None:
        _sid = M.get_session()
    toolset, name = tool.rsplit(".", 1)
    if not toolset.startswith("editor_toolset") and toolset[0].islower():
        toolset = "editor_toolset.toolsets." + toolset
    res, _ = M.rpc("tools/call", {"name": "call_tool", "arguments": {
        "toolset_name": toolset, "tool_name": name, "arguments": args}}, _sid)
    if "error" in res:
        raise RuntimeError(f"{tool}: RPC {res['error']}")
    r = res["result"]
    text = "".join(c.get("text", "") for c in r.get("content", []))
    if r.get("isError"):
        raise RuntimeError(f"{tool}: {text}")
    try:
        val = json.loads(text).get("returnValue") if text else None
    except Exception:
        val = text
    if not quiet:
        print(f"  ok {name}")
    return val


def ref(p):
    return {"refPath": p}


def graph(name, bp=BP):
    return ref(f"{bp}:{name}")


def add_fn(name, inputs=(), outputs=(), bp=BP):
    """inputs/outputs: list of (pname, kind) where kind is a primitive type name or a CLS key."""
    call("blueprint.BlueprintTools.add_function_graph", {"blueprint": ref(bp), "graph_name": name}, quiet=True)
    for io, params in ((True, inputs), (False, outputs)):
        for pname, kind in params:
            if kind in CLS:
                call("blueprint.BlueprintTools.add_object_function_param",
                     {"graph": graph(name, bp), "param_name": pname,
                      "object_class": ref(CLS[kind]), "input_param": io}, quiet=True)
            else:
                call("blueprint.BlueprintTools.add_function_param",
                     {"graph": graph(name, bp), "param_name": pname,
                      "param_type": kind, "input_param": io}, quiet=True)


def write_dsl(gname, code, bp=BP):
    return call("blueprint.BlueprintTools.write_graph_dsl", {"graph": graph(gname, bp), "code": code})


def read_dsl(gname, bp=BP):
    return call("blueprint.BlueprintTools.read_graph_dsl", {"graph": graph(gname, bp)}, quiet=True)


def nodes(gname, bp=BP):
    return [n["refPath"] for n in call("blueprint.BlueprintTools.find_nodes",
                                       {"graph": graph(gname, bp), "title": ""}, quiet=True)]


def compile_bp(bp=BP):
    return call("blueprint.BlueprintTools.compile_blueprint", {"blueprint": ref(bp)})


if __name__ == "__main__":
    # quick probe: python bp.py <tool> '<json>'
    print(json.dumps(call(sys.argv[1], json.loads(sys.argv[2])), ensure_ascii=False, indent=1))
