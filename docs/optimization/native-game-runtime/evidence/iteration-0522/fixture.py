from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0522')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','gsc_session','g_cod1_entity_host','g_cod1_gsc_test'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==56
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
source=json.loads((w/'ORIGINAL.json').read_bytes())['cases']
plan=[]
for a in source:
    for remote in (0,1):
        plan.append(dict(mask=a['which'],health=a['health'],remote=remote,held=a['held'],fault=0,ok=1))
for k in range(1,11):
    plan.append(dict(mask=3,health=0,remote=0,held=0,fault=k,ok=0))
for mask in [0,3]:
    plan.append(dict(mask=mask,health=0,remote=0,held=0,fault=11,ok=1))
def fmt(a):return '{%d,%d,%d,%d,%d,%d}'%tuple(a.values())
put('CASES.json',(json.dumps(plan,indent=2)+'\n').encode())
put('samples.inc',('''typedef struct {int mask,health,remote,held,fault,ok;} Sample;
static const Sample samples[]={
'''+',\n'.join(fmt(a) for a in plan)+'\n};\nenum{SAMPLE_COUNT=sizeof(samples)/sizeof(samples[0])};\n').encode())
print(len(plan),sum(x['ok'] for x in plan),pin((w/'samples.inc').read_bytes()))
