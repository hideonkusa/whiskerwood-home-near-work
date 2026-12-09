import os
exec(open(os.path.join(TOOLS_DIR, "ue_lib.py"), encoding="utf8").read())  # TOOLS_DIR is injected by uerun.py


def first_out(n):
    return next(p for p in n.list_all_pins() if p.get_pin_direction() == OUT)


def build_getter(fn, in_name, type_id, out_name):
    g = graph(fn)
    clear_except_entry_result(g)
    e, r = entry(g), result(g)
    src = pin(e, in_name, OUT)
    n = ctx_node(g, type_id, src, 300, 150)
    link(src, pin(n, "self", IN))
    link(first_out(n), pin(r, out_name, IN))
    link(pin(e, "then", OUT), pin(r, "execute", IN))
    print(fn, "->", pins_of(n))


build_getter("GetTier", "House", "Variables|GetMHousingTier", "Tier")
build_getter("GetBedSlots", "House", "Variables|GetMBedSlots", "Slots")
build_getter("GetState", "Agent", "Variables|GetMState", "State")
build_getter("GetChars", "Agent", "Variables|GetMCharacteristics", "Chars")

# SetSlot(House, Index, Agent): House.m_bedSlots[Index] = {false, Agent, false}
g = graph("SetSlot")
clear_except_entry_result(g)
e = entry(g)
get = ctx_node(g, "Variables|GetMBedSlots", pin(e, "House", OUT), 250, 150)
link(pin(e, "House", OUT), pin(get, "self", IN))
mk = plain_node(g, "Utilities|Struct|MakeHouseSlot", 250, 320)
link(pin(e, "Agent", OUT), pin(mk, "reservingAgent", IN))
sae = plain_node(g, "Utilities|Array|SetArrayElem", 600, 0)
link(first_out(get), pin(sae, "TargetArray", IN))
link(pin(e, "Index", OUT), pin(sae, "Index", IN))
link(pin(mk, "HouseSlot", OUT), pin(sae, "Item", IN))
link(pin(e, "then", OUT), pin(sae, "execute", IN))
print("SetSlot ok", pins_of(sae))

# SetHome(Agent, House): Agent.m_state.Home = House (Set Members in AgentState, Home pin exposed)
g = graph("SetHome")
sm = node_of(g, "K2Node_SetFieldsInStruct")
for n in all_nodes(g):
    if n.get_class().get_name() not in ("K2Node_FunctionEntry", "K2Node_FunctionResult", "K2Node_SetFieldsInStruct"):
        BT.delete_node(n)
e = entry(g)
for p in sm.list_all_pins():
    p.break_all_pin_links() if hasattr(p, "break_all_pin_links") else None
get = ctx_node(g, "Variables|GetMState", pin(e, "Agent", OUT), 100, 150)
link(pin(e, "Agent", OUT), pin(get, "self", IN))
link(first_out(get), pin(sm, "StructRef", IN))
link(pin(e, "House", OUT), pin(sm, "Home", IN))
link(pin(e, "then", OUT), pin(sm, "execute", IN))
print("SetHome ok", pins_of(sm))

BT.compile_blueprint(bp())
print("compiled")
