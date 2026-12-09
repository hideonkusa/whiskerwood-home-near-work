"""Builds the HomeNearWork BP_MapLoad logic (variables, functions, event graph) via Unreal MCP."""
import sys
import bp

# ---------------------------------------------------------------- variables
VARS = [
    ("MinGain", "float", None),
    ("Houses", "House", "ARRAY"),
    ("HouseLocs", "Vector", "ARRAY"),
    ("MAgents", "Agent", "ARRAY"),
    ("MWork", "Vector", "ARRAY"),
    ("MHome", "House", "ARRAY"),
    ("MSlot", "int", "ARRAY"),
    ("BestHouse", "House", None),
    ("BestIdx", "int", None),
    ("BestD", "float", None),
    ("TmpHA", "House", None),
    ("TmpHB", "House", None),
    ("TmpSA", "int", None),
    ("TmpSB", "int", None),
    ("Moves", "int", None),
    ("Swaps", "int", None),
    ("PrevAgents", "Agent", "ARRAY"),
    ("PrevHomes", "House", "ARRAY"),
    ("Kept", "int", None),
]

# ---------------------------------------------------------------- functions: (name, inputs, outputs, dsl)
FUNCS = [
    ("Log", [("Msg", "string")], [], r'''
(fn Log (Msg)
  (Class|ModAPI|LogMessage (Class|ModAPI|GetModAPI) (Utilities|String|Append "[HomeNearWork] " Msg) true))
'''),
    ("HouseLoc", [("House", "House")], [("Loc", "Vector")], r'''
(fn HouseLoc (House)
  (return (Transformation|GetActorLocation :self (Components|GetOwner :self House))))
'''),
    ("FindAgentSlot", [("House", "House"), ("Agent", "Agent")], [("Index", "int")], r'''
(fn FindAgentSlot (House Agent)
  (bind slots (CallFunction|GetBedSlots :House House))
  (for i (range (Utilities|Array|Length slots))
    (bind (perm who here) (Utilities|Struct|BreakHouseSlot (Utilities|Array|Get(acopy) slots i)))
    (if (== who Agent)
      (return i)))
  (return -1))
'''),
    ("FindFreeSlot", [("House", "House")], [("Index", "int")], r'''
(fn FindFreeSlot (House)
  (bind slots (CallFunction|GetBedSlots :House House))
  (for i (range (Utilities|Array|Length slots))
    (bind (perm who here) (Utilities|Struct|BreakHouseSlot (Utilities|Array|Get(acopy) slots i)))
    (Utilities|IsValid who
      (:"Is Not Valid"
        (return i))))
  (return -1))
'''),
    ("HasSpecialTrait", [("Agent", "Agent")], [("Special", "bool")], r'''
(fn HasSpecialTrait (Agent)
  (bind ch (CallFunction|GetChars :Agent Agent))
  (bind (c1 c2 c3 c4 traits) (Utilities|Struct|BreakAgentCharacteristics ch))
  (return (or (Utilities|Set|ContainsItem traits "loner") (Utilities|Set|ContainsItem traits "snorer"))))
'''),
    ("HouseHasSpecial", [("House", "House")], [("Special", "bool")], r'''
(fn HouseHasSpecial (House)
  (bind slots (CallFunction|GetBedSlots :House House))
  (for i (range (Utilities|Array|Length slots))
    (bind (perm who here) (Utilities|Struct|BreakHouseSlot (Utilities|Array|Get(acopy) slots i)))
    (Utilities|IsValid who
      (:"Is Valid"
        (if (CallFunction|HasSpecialTrait :Agent who)
          (return true)))))
  (return false))
'''),
    ("AgentName", [("Agent", "Agent")], [("Name", "string")], r'''
(fn AgentName (Agent)
  (bind ch (CallFunction|GetChars :Agent Agent))
  (bind (c0 c1 c2 c3 c4 c5 c6 c7 c8 nm) (Utilities|Struct|BreakAgentCharacteristics ch))
  (return nm))
'''),
    ("VerifyPrev", [], [], r'''
(fn VerifyPrev ()
  (Variables|Default|SetKept 0)
  (bind n (Utilities|Array|Length (Variables|Default|GetPrevAgents)))
  (if (> n 0)
    (for i (range n)
      (bind ag (Utilities|Array|Get(acopy) (Variables|Default|GetPrevAgents) i))
      (Utilities|IsValid ag
        (:"Is Valid"
          (bind st (CallFunction|GetState :Agent ag))
          (bind (s0 s1 s2 s3 s4 s5 s6 s7 s8 s9 s10 s11 s12 s13 s14 s15 s16 s17 home) (Utilities|Struct|BreakAgentState st))
          (if (== home (Utilities|Array|Get(acopy) (Variables|Default|GetPrevHomes) i))
            (Variables|Default|SetKept (+ (Variables|Default|GetKept) 1))))))
    (bind v1 (Utilities|String|Append "verify previous moves kept=" (Utilities|String|ToString(Integer) (Variables|Default|GetKept))))
    (CallFunction|Log :Msg (Utilities|String|Append v1 (Utilities|String|Append "/" (Utilities|String|ToString(Integer) n)))))
  (Utilities|Array|Clear (Variables|Default|GetPrevAgents))
  (Utilities|Array|Clear (Variables|Default|GetPrevHomes)))
'''),
    ("CollectHouses", [], [], r'''
(fn CollectHouses ()
  (Utilities|Array|Clear (Variables|Default|GetHouses))
  (Utilities|Array|Clear (Variables|Default|GetHouseLocs))
  (bind actors (Actor|GetAllActorsOfClass "/Script/ProjectArco.GridActor"))
  (for a actors
    (bind h (Utilities|Casting|CastToHouse :Object (Actor|GetComponentbyClass :self a :ComponentClass "/Script/ProjectArco.House"))
      (:then
        (Utilities|Array|Add (Variables|Default|GetHouses) h)
        (Utilities|Array|Add (Variables|Default|GetHouseLocs) (CallFunction|HouseLoc :House h))))))
'''),
    ("CollectMovable", [], [], r'''
(fn CollectMovable ()
  (Utilities|Array|Clear (Variables|Default|GetMAgents))
  (Utilities|Array|Clear (Variables|Default|GetMWork))
  (Utilities|Array|Clear (Variables|Default|GetMHome))
  (Utilities|Array|Clear (Variables|Default|GetMSlot))
  (bind agents (Actor|GetAllActorsOfClass "/Script/ProjectArco.Prototype_Agent"))
  (for agent agents
    (bind wp (Class|PrototypeAgent|GetWorkplace :self agent))
    (Utilities|IsValid wp
      (:"Is Valid"
        (bind st (CallFunction|GetState :Agent agent))
        (bind (s0 s1 s2 s3 s4 s5 s6 s7 s8 s9 isDummy s11 isInNautical s13 s14 s15 s16 s17 home s19 s20 s21 s22 s23 s24 s25 s26 pendingRemoval) (Utilities|Struct|BreakAgentState st))
        (Utilities|IsValid home
          (:"Is Valid"
            (if (not (or isDummy (or pendingRemoval isInNautical)))
              (bind idx (CallFunction|FindAgentSlot :House home :Agent agent))
              (if (>= idx 0)
                (bind slots (CallFunction|GetBedSlots :House home))
                (bind (perm who here) (Utilities|Struct|BreakHouseSlot (Utilities|Array|Get(acopy) slots idx)))
                (bind special (CallFunction|HasSpecialTrait :Agent agent))
                (if (not (or perm (or here special)))
                  (Utilities|Array|Add (Variables|Default|GetMAgents) agent)
                  (Utilities|Array|Add (Variables|Default|GetMWork) (Transformation|GetActorLocation :self wp))
                  (Utilities|Array|Add (Variables|Default|GetMHome) home)
                  (Utilities|Array|Add (Variables|Default|GetMSlot) idx))))))))))
'''),
    ("MovePass", [], [], r'''
(fn MovePass ()
  (for i (range (Utilities|Array|Length (Variables|Default|GetMAgents)))
    (bind agent (Utilities|Array|Get(acopy) (Variables|Default|GetMAgents) i))
    (bind home (Utilities|Array|Get(acopy) (Variables|Default|GetMHome) i))
    (bind work (Utilities|Array|Get(acopy) (Variables|Default|GetMWork) i))
    (bind tier (CallFunction|GetTier :House home))
    (bind homeLoc (CallFunction|HouseLoc :House home))
    (Variables|Default|SetBestIdx -1)
    (Variables|Default|SetBestD (- (Math|Vector|Distance(Vector) work homeLoc) (Variables|Default|GetMinGain)))
    (for j (range (Utilities|Array|Length (Variables|Default|GetHouses)))
      (bind h (Utilities|Array|Get(acopy) (Variables|Default|GetHouses) j))
      (bind d (Math|Vector|Distance(Vector) work (Utilities|Array|Get(acopy) (Variables|Default|GetHouseLocs) j)))
      (if (and (< d (Variables|Default|GetBestD)) (!= h home))
        (bind htier (CallFunction|GetTier :House h))
        (if (>= htier tier)
          (bind free (CallFunction|FindFreeSlot :House h))
          (if (>= free 0)
            (bind special (CallFunction|HouseHasSpecial :House h))
            (if (not special)
              (Variables|Default|SetBestHouse h)
              (Variables|Default|SetBestIdx free)
              (Variables|Default|SetBestD d))))))
    (if (>= (Variables|Default|GetBestIdx) 0)
      (CallFunction|SetSlot :House home :Index (Utilities|Array|Get(acopy) (Variables|Default|GetMSlot) i))
      (CallFunction|SetSlot :House (Variables|Default|GetBestHouse) :Index (Variables|Default|GetBestIdx) :Agent agent)
      (CallFunction|SetHome :Agent agent :House (Variables|Default|GetBestHouse))
      (Utilities|Array|Add (Variables|Default|GetPrevAgents) agent)
      (Utilities|Array|Add (Variables|Default|GetPrevHomes) (Variables|Default|GetBestHouse))
      (bind m1 (Utilities|String|Append "move " (CallFunction|AgentName :Agent agent)))
      (bind m2 (Utilities|String|Append " dist " (Utilities|String|ToString(Float) (Math|Vector|Distance(Vector) work homeLoc))))
      (bind m3 (Utilities|String|Append " -> " (Utilities|String|ToString(Float) (Variables|Default|GetBestD))))
      (CallFunction|Log :Msg (Utilities|String|Append (Utilities|String|Append m1 m2) m3))
      (Utilities|Array|SetArrayElem (Variables|Default|GetMHome) i (Variables|Default|GetBestHouse) false)
      (Utilities|Array|SetArrayElem (Variables|Default|GetMSlot) i (Variables|Default|GetBestIdx) false)
      (Variables|Default|SetMoves (+ (Variables|Default|GetMoves) 1)))))
'''),
    ("SwapPass", [], [], r'''
(fn SwapPass ()
  (bind n (Utilities|Array|Length (Variables|Default|GetMAgents)))
  (for i (range n)
    (for j (range (+ i 1) n)
      (Variables|Default|SetTmpHA (Utilities|Array|Get(acopy) (Variables|Default|GetMHome) i))
      (Variables|Default|SetTmpHB (Utilities|Array|Get(acopy) (Variables|Default|GetMHome) j))
      (if (!= (Variables|Default|GetTmpHA) (Variables|Default|GetTmpHB))
        (bind ta (CallFunction|GetTier :House (Variables|Default|GetTmpHA)))
        (bind tb (CallFunction|GetTier :House (Variables|Default|GetTmpHB)))
        (if (== ta tb)
          (bind wa (Utilities|Array|Get(acopy) (Variables|Default|GetMWork) i))
          (bind wb (Utilities|Array|Get(acopy) (Variables|Default|GetMWork) j))
          (bind la (CallFunction|HouseLoc :House (Variables|Default|GetTmpHA)))
          (bind lb (CallFunction|HouseLoc :House (Variables|Default|GetTmpHB)))
          (bind dAA (Math|Vector|Distance(Vector) wa la))
          (bind dBB (Math|Vector|Distance(Vector) wb lb))
          (bind dAB (Math|Vector|Distance(Vector) wa lb))
          (bind dBA (Math|Vector|Distance(Vector) wb la))
          (bind gain (- (+ dAA dBB) (+ dAB dBA)))
          ; swap only if total commute drops enough AND neither whisker ends up farther
          (if (and (> gain (* 2.0 (Variables|Default|GetMinGain))) (and (<= dAB dAA) (<= dBA dBB)))
            (Variables|Default|SetTmpSA (Utilities|Array|Get(acopy) (Variables|Default|GetMSlot) i))
            (Variables|Default|SetTmpSB (Utilities|Array|Get(acopy) (Variables|Default|GetMSlot) j))
            (bind A (Utilities|Array|Get(acopy) (Variables|Default|GetMAgents) i))
            (bind B (Utilities|Array|Get(acopy) (Variables|Default|GetMAgents) j))
            (CallFunction|SetSlot :House (Variables|Default|GetTmpHA) :Index (Variables|Default|GetTmpSA) :Agent B)
            (CallFunction|SetSlot :House (Variables|Default|GetTmpHB) :Index (Variables|Default|GetTmpSB) :Agent A)
            (CallFunction|SetHome :Agent A :House (Variables|Default|GetTmpHB))
            (CallFunction|SetHome :Agent B :House (Variables|Default|GetTmpHA))
            (Utilities|Array|Add (Variables|Default|GetPrevAgents) A)
            (Utilities|Array|Add (Variables|Default|GetPrevHomes) (Variables|Default|GetTmpHB))
            (Utilities|Array|Add (Variables|Default|GetPrevAgents) B)
            (Utilities|Array|Add (Variables|Default|GetPrevHomes) (Variables|Default|GetTmpHA))
            (bind w1 (Utilities|String|Append "swap " (CallFunction|AgentName :Agent A)))
            (bind w2 (Utilities|String|Append (Utilities|String|Append " dist " (Utilities|String|ToString(Float) dAA)) (Utilities|String|Append " -> " (Utilities|String|ToString(Float) dAB))))
            (bind w3 (Utilities|String|Append " <-> " (CallFunction|AgentName :Agent B)))
            (bind w4 (Utilities|String|Append (Utilities|String|Append " dist " (Utilities|String|ToString(Float) dBB)) (Utilities|String|Append " -> " (Utilities|String|ToString(Float) dBA))))
            (CallFunction|Log :Msg (Utilities|String|Append (Utilities|String|Append w1 w2) (Utilities|String|Append w3 w4)))
            (Utilities|Array|SetArrayElem (Variables|Default|GetMHome) i (Variables|Default|GetTmpHB) false)
            (Utilities|Array|SetArrayElem (Variables|Default|GetMHome) j (Variables|Default|GetTmpHA) false)
            (Utilities|Array|SetArrayElem (Variables|Default|GetMSlot) i (Variables|Default|GetTmpSB) false)
            (Utilities|Array|SetArrayElem (Variables|Default|GetMSlot) j (Variables|Default|GetTmpSA) false)
            (Variables|Default|SetSwaps (+ (Variables|Default|GetSwaps) 1))))))))
'''),
    ("Rebalance", [], [], r'''
(fn Rebalance ()
  (bind opt (Class|ModAPI|ReadModOptionValue (Class|ModAPI|GetModAPI) "HomeNearWork.Enabled" "On"))
  (if (Utilities|String|EqualExactly(String) opt "On")
    (CallFunction|VerifyPrev)
    (Variables|Default|SetMoves 0)
    (Variables|Default|SetSwaps 0)
    (CallFunction|CollectHouses)
    (CallFunction|CollectMovable)
    (CallFunction|MovePass)
    (CallFunction|SwapPass)
    (bind s1 (Utilities|String|Append "houses=" (Utilities|String|ToString(Integer) (Utilities|Array|Length (Variables|Default|GetHouses)))))
    (bind s2 (Utilities|String|Append " movable=" (Utilities|String|ToString(Integer) (Utilities|Array|Length (Variables|Default|GetMAgents)))))
    (bind s3 (Utilities|String|Append " moves=" (Utilities|String|ToString(Integer) (Variables|Default|GetMoves))))
    (bind s4 (Utilities|String|Append " swaps=" (Utilities|String|ToString(Integer) (Variables|Default|GetSwaps))))
    (CallFunction|Log :Msg (Utilities|String|Append (Utilities|String|Append s1 s2) (Utilities|String|Append s3 s4)))))
'''),
    ("OnLoaded", [], [], r'''
(fn OnLoaded ()
  (CallFunction|Log :Msg "loading finished")
  (CallFunction|Rebalance))
'''),
    ("OnOptionChanged", [("optionId", "string"), ("Value", "string")], [], r'''
(fn OnOptionChanged (optionId Value)
  (if (and (Utilities|String|EqualExactly(String) optionId "HomeNearWork.Enabled") (Utilities|String|EqualExactly(String) Value "On"))
    (CallFunction|Log :Msg "option switched On -> rebalance in 0.5s")
    (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Rebalance" :Time 0.5 :bLooping false)))
'''),
    ("OnDayStarted", [("day", "int")], [], r'''
(fn OnDayStarted (day)
  (Utilities|Time|SetTimerbyFunctionName :Object self :FunctionName "Rebalance" :Time 20.0 :bLooping false))
'''),
]

EVENT = r'''
(event EventBeginPlay
  (EventDispatchers|BindEventtoOnLoadingFinished (Class|ModAPI|GetModAPI) (EventDispatchers|CreateEvent))
  (EventDispatchers|BindEventtoOnDayStart (Class|ModAPI|GetModAPI) (EventDispatchers|CreateEvent))
  (EventDispatchers|BindEventtoOnOptionChanged (Class|ModAPI|GetModAPI) (EventDispatchers|CreateEvent))
  (CallFunction|Log :Msg "BP_MapLoad spawned"))
'''


HANDLERS = {"OnLoadingFinished": "OnLoaded", "OnDayStart": "OnDayStarted", "OnOptionChanged": "OnOptionChanged"}


def bind_dispatchers():
    ns = bp.nodes("EventGraph")
    infos = bp.call("blueprint.BlueprintTools.get_node_infos", {"nodes": [bp.ref(n) for n in ns]}, quiet=True)
    adds = [i for i in infos if "BindEventto" in i["type_id"]]
    creates = [i["node"]["refPath"] for i in infos if i["type_id"].endswith("CreateEvent")]
    for add, cd in zip(adds, creates):
        disp = add["type_id"].split("BindEventto")[-1]
        dpin = next(p for p in add["input_pins"] if p["name"] == "Delegate")
        if not dpin["connected_pins"]:
            bp.call("blueprint.BlueprintTools.connect_pins", {
                "output_pin": {"direction": "EGPD_Output", "index_id": 0, "node": bp.ref(cd)},
                "input_pin": dpin["pin_id"]}, quiet=True)
        bp.call("blueprint.BlueprintTools.set_create_event_function",
                {"node": bp.ref(cd), "function_name": HANDLERS[disp]}, quiet=True)
        print("bound", disp, "->", HANDLERS[disp])
    bp.compile_bp()


def add_vars():
    for name, kind, container in VARS:
        args = {"blueprint": bp.ref(bp.BP), "name": name}
        if container:
            args["container_type"] = container
        try:
            if kind in bp.CLS:
                args["object_class"] = bp.ref(bp.CLS[kind])
                bp.call("blueprint.BlueprintTools.add_object_variable", args, quiet=True)
            else:
                args["type_name"] = kind
                bp.call("blueprint.BlueprintTools.add_variable", args, quiet=True)
        except RuntimeError as e:
            if "already" not in str(e).lower() and "exist" not in str(e).lower():
                raise
    print("vars ok")


def build_funcs(only=None):
    existing = {f["name"] for f in bp.call("blueprint.BlueprintTools.list_functions",
                                            {"blueprint": bp.ref(bp.BP)}, quiet=True)}
    # create all graphs + params first so CallFunction| ids resolve regardless of order
    for name, ins, outs, _ in FUNCS:
        if name not in existing:
            bp.add_fn(name, ins, outs)
    for name, ins, outs, code in FUNCS:
        if only and name not in only:
            continue
        # clear previous nodes (keep entry/result) so rewrites don't stack
        for n in bp.nodes(name):
            if "FunctionEntry" not in n and "FunctionResult" not in n:
                bp.call("blueprint.BlueprintTools.delete_node", {"node": bp.ref(n)}, quiet=True)
        print("writing", name)
        bp.write_dsl(name, code)


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else "all"
    if step in ("vars", "all"):
        add_vars()
    if step in ("funcs", "all"):
        build_funcs(sys.argv[2:] or None)
    if step in ("event", "all"):
        for n in bp.nodes("EventGraph"):
            if "K2Node_Event" not in n:
                bp.call("blueprint.BlueprintTools.delete_node", {"node": bp.ref(n)}, quiet=True)
        try:
            bp.write_dsl("EventGraph", EVENT)
        except RuntimeError as e:
            if "Event Dispatcher pin is not connected" not in str(e):
                raise
        bind_dispatchers()
