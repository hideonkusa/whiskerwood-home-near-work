# In-editor helpers (exec'd inside Unreal via ue_watcher). Builds blueprint nodes that need
# a context pin, which the MCP DSL cannot create (external member variable get/set).
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

BP_PATH = "/Game/Mods/HomeNearWork/BP_MapLoad.BP_MapLoad"
CLS = {
    "House": "/Script/ProjectArco.House",
    "Agent": "/Script/ProjectArco.Prototype_Agent",
}


def bp():
    return unreal.load_asset(BP_PATH)


def graph(name):
    return BT.get_graph(bp(), name)


def all_nodes(g):
    return list(BT.find_nodes(g, ""))


def node_of(g, cls_name):
    return next(n for n in all_nodes(g) if n.get_class().get_name() == cls_name)


def pin(node, name, direction=None):
    for p in node.list_all_pins():
        if p.get_pin_name() == name and (direction is None or p.get_pin_direction() == direction):
            return p
    raise RuntimeError(f"pin {name} not on {node.get_name()}: {[p.get_pin_name() for p in node.list_all_pins()]}")


OUT = unreal.EdGraphPinDirection.EGPD_OUTPUT
IN = unreal.EdGraphPinDirection.EGPD_INPUT


def link(a, b):
    if not a.try_create_connection(b):
        raise RuntimeError(f"cannot link {a.get_pin_name()} -> {b.get_pin_name()}")


def ctx_node(g, type_id, ctx_pin, x, y):
    ed = unreal.BlueprintGraphEditor.get_graph_editor(g)
    n = ed.create_node_from_name(type_id, unreal.Vector2D(x, y), [ctx_pin], None)
    if not isinstance(n, unreal.EdGraphNode):
        raise RuntimeError("could not create " + type_id)
    n.set_node_pos(unreal.IntPoint(x, y))
    return n


def plain_node(g, type_id, x, y):
    n = BT.create_node(g, type_id, unreal.IntPoint(x, y))
    return n


def clear_except_entry_result(g):
    for n in all_nodes(g):
        c = n.get_class().get_name()
        if c not in ("K2Node_FunctionEntry", "K2Node_FunctionResult"):
            BT.delete_node(n)


def entry(g):
    return node_of(g, "K2Node_FunctionEntry")


def result(g):
    return node_of(g, "K2Node_FunctionResult")


def pins_of(n):
    return [(p.get_pin_name(), str(p.get_pin_direction()).split(".")[-1]) for p in n.list_all_pins()]
