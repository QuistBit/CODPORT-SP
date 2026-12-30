from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0521')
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
original=json.loads((w/'ORIGINAL.json').read_bytes())
rows=original['cases']
names=list(original['methods'])
def script(a):
    t=a['kind']
    vec=['(1,2,-3)','(-0.25,2.5,65535.5)','(0,0,0)'][a['vector']]
    if a['mode']=='number':vec='42'
    args=[]
    if t==10:args.append('3' if a['mode']=='wrong' else ('v' if a['target']==144 else 'getent("other","targetname")'))
    if t in (9,10) and a['mode']!='short':args.append(vec)
    if a['mode']=='argc':args=[]
    if a['extra']:args+=['1','2']
    return 'v '+names[t-7]+'('+','.join(args)+');'
plan=[]
for i,a in enumerate(rows):
    if a['speaker']!=144 or a['alternate'] or a['target']>1021 or a['mode'] in ('node','object'):continue
    plan.append(dict(id=i,kind=a['kind'],health=a['health'],target=a['target'],cmd=script(a),
                fault={'class':1,'absent':2}.get(a['mode'],0),after=a['after'],ok=a['accepted']))
compared=len(plan)
for fault in range(3,13):
    p=next(x for x in plan if x['kind']==10 and x['health']==1 and x['ok'])
    plan.append(dict(p,id=100+fault,ok=0,fault=fault))
put('CASES.json',(json.dumps(plan,indent=2)+'\n').encode())
def c(a):
    return '{%d,%d,%d,%d,%d,%d,%s,{%s}}'%(a['id'],a['kind'],a['health'],a['target'],a['ok'],a['fault'],
        json.dumps(a['cmd']),','.join(hex(x)+'u' for x in a['after']))
put('samples.inc',('''typedef struct {int id,kind,health,target,ok,fault;const char *cmd;unsigned after[9];} Sample;
static const Sample samples[]={
'''+',\n'.join(c(a) for a in plan)+'\n};\nenum{SAMPLE_COUNT=sizeof(samples)/sizeof(samples[0])};\n').encode())
print(compared,len(plan),sum(x['ok'] for x in plan),pin((w/'samples.inc').read_bytes()))
