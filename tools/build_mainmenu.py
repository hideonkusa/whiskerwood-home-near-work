"""Builds HomeNearWork BP_MainMenuLoad: registers the localized (en/zh) mod option, per the modkit
Localization guide (AddNewStrings + LocManager.GetWordFromKey, re-register on settings.language)."""
import json
import bp

B = "/Game/Mods/HomeNearWork/BP_MainMenuLoad.BP_MainMenuLoad"
OPT = "HomeNearWork.Enabled"
EN_NAME = "Home Near Work"
EN_DESC = ("Whiskers move to a free home closer to their workplace, or swap homes when both end up closer. "
           "Never lowers housing tier or makes any commute longer; keeps manually assigned homes; "
           "leaves loners and snorers alone. Runs on load and every morning. Switch Off then On to rebalance now.")
ZH_NAME = "就近居住"
ZH_DESC = ("鼠民会搬进离工作地点更近的空房；两只鼠民互换后都更近时会互换住所。"
           "不会降低住房等级，不会让任何鼠民通勤变远，保留手动指定的住所，独居和打鼾的鼠民不动。"
           "读档时和每天早上自动执行；切到 Off 再切回 On 可立即执行。")


def add_str(lang, key, text):
    return (f'  (Class|ModAPI|AddNewStrings (Class|ModAPI|GetModAPI) "{lang}" '
            f'(Utilities|Map|MakeMap (Utilities|String|StringToName "{key}") "{text}"))\n')


KN = f"setting.{OPT}.name"
KD = f"setting.{OPT}.description"
ADD_STRINGS = ("(fn AddStrings ()\n" + add_str("en", KN, EN_NAME) + add_str("en", KD, EN_DESC)
               + add_str("zh", KN, ZH_NAME) + add_str("zh", KD, ZH_DESC) + ")\n")

REGISTER = f'''
(fn RegisterOpt ()
  (bind nm (Class|LocManager|GetWordfromKey "{KN}"))
  (bind ds (Class|LocManager|GetWordfromKey "{KD}"))
  (Class|ModAPI|RegisterModOptions (Class|ModAPI|GetModAPI) "{OPT}"
    (select (Utilities|String|EqualExactly(String) nm "") "{EN_NAME}" nm)
    (Variables|Default|GetOnOffValues) "On"
    (select (Utilities|String|EqualExactly(String) ds "") "{EN_DESC}" ds)))
'''

ON_OPT = '''
(fn OnOptionChanged (optionId Value)
  (if (Utilities|String|EqualExactly(String) optionId "settings.language")
    (CallFunction|RegisterOpt)))
'''

EVENT = '''
(event EventBeginPlay
  (EventDispatchers|BindEventtoOnOptionChanged (Class|ModAPI|GetModAPI) (EventDispatchers|CreateEvent))
  (CallFunction|AddStrings)
  (Utilities|FlowControl|Delay 0.2)
  (CallFunction|RegisterOpt))
'''


def main():
    if not bp.call("asset.AssetTools.exists", {"path": "/Game/Mods/HomeNearWork/BP_MainMenuLoad"}, quiet=True):
        bp.call("blueprint.BlueprintTools.create", {"folder_path": "/Game/Mods/HomeNearWork",
                "asset_name": "BP_MainMenuLoad", "asset_type": bp.ref("/Script/Engine.Actor")})
        bp.call("blueprint.BlueprintTools.add_variable", {"blueprint": bp.ref(B), "name": "OnOffValues",
                "type_name": "string", "container_type": "ARRAY"}, quiet=True)
        bp.compile_bp(B)
        cdo = bp.call("blueprint.BlueprintTools.get_default_object", {"blueprint": bp.ref(B)}, quiet=True)
        bp.call("object.ObjectTools.set_properties", {"instance": cdo,
                "values": json.dumps({"OnOffValues": ["On", "Off"]})}, quiet=True)
        bp.add_fn("AddStrings", bp=B)
        bp.add_fn("RegisterOpt", bp=B)
        bp.add_fn("OnOptionChanged", inputs=[("optionId", "string"), ("Value", "string")], bp=B)
    for name, code in (("AddStrings", ADD_STRINGS), ("RegisterOpt", REGISTER), ("OnOptionChanged", ON_OPT)):
        for n in bp.nodes(name, bp=B):
            if "FunctionEntry" not in n and "FunctionResult" not in n:
                bp.call("blueprint.BlueprintTools.delete_node", {"node": bp.ref(n)}, quiet=True)
        print("writing", name)
        bp.write_dsl(name, code, bp=B)
    for n in bp.nodes("EventGraph", bp=B):
        if "K2Node_Event" not in n:
            bp.call("blueprint.BlueprintTools.delete_node", {"node": bp.ref(n)}, quiet=True)
    try:
        bp.write_dsl("EventGraph", EVENT, bp=B)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    infos = bp.call("blueprint.BlueprintTools.get_node_infos",
                    {"nodes": [bp.ref(n) for n in bp.nodes("EventGraph", bp=B)]}, quiet=True)
    add = next(i for i in infos if "BindEventto" in i["type_id"])
    cd = next(i["node"]["refPath"] for i in infos if i["type_id"].endswith("CreateEvent"))
    dpin = next(p for p in add["input_pins"] if p["name"] == "Delegate")
    if not dpin["connected_pins"]:
        bp.call("blueprint.BlueprintTools.connect_pins", {"output_pin": {"direction": "EGPD_Output",
                "index_id": 0, "node": bp.ref(cd)}, "input_pin": dpin["pin_id"]}, quiet=True)
    bp.call("blueprint.BlueprintTools.set_create_event_function", {"node": bp.ref(cd),
            "function_name": "OnOptionChanged"}, quiet=True)
    bp.compile_bp(B)
    print(bp.read_dsl("RegisterOpt", bp=B))


if __name__ == "__main__":
    main()
