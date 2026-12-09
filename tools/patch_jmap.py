# Remove BlueprintReadOnly/EditConst on the housing fields so mod blueprints can write them.
import gzip, json, sys
src, dst = sys.argv[1], sys.argv[2]
d = json.load(gzip.open(src, 'rt', encoding='utf8'))
objs = d['objects']
targets = {
    '/Script/ProjectArco.Prototype_Agent': ['m_state'],
    '/Script/ProjectArco.AgentState': ['Home'],
    '/Script/ProjectArco.House': ['m_bedSlots'],
    '/Script/ProjectArco.HouseSlot': ['isPermenantReservation', 'reservingAgent', 'isAgentPresent'],
}
def strip(p):
    flags = [f.strip() for f in p['flags'].split('|')]
    new = [f for f in flags if f not in ('CPF_BlueprintReadOnly', 'CPF_EditConst')]
    if 'CPF_Edit' not in new: new.insert(0, 'CPF_Edit')
    changed = new != flags
    p['flags'] = ' | '.join(new)
    return changed
for cls, names in targets.items():
    for p in objs[cls]['properties']:
        if p['name'] in names:
            c1 = strip(p)
            c2 = strip(p['inner']) if 'inner' in p else False
            print(cls.split('.')[-1], p['name'], 'changed' if (c1 or c2) else 'unchanged', '->', p['flags'])
with gzip.open(dst, 'wt', encoding='utf8') as f:
    json.dump(d, f)
