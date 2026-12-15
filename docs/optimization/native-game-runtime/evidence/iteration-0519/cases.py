from pathlib import Path
import re,hashlib,json
w=Path('build/native-game-runtime/iteration-0519')
ev=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((w/'BANK.json').read_bytes())
original=json.loads((w/'ORIGINAL.json').read_bytes())
assert original['bank']==b['metadata']
log=Path('build/native-campaign-runtime/e0520-leaf-stage/profile/main/console.log').read_bytes()
assert hashlib.sha256(log).hexdigest()==json.loads((ev/'iteration-0518/ENTRY.json').read_bytes())['private_artifact_hashes']['console']['sha256']
names={int(i):s.decode().lower() for i,s in re.findall(rb'CoD1 WeaponDef (\d+) ([^ ]+) fields=',log)}
assert len(names)==48 and [hashlib.sha256(names[i+1].encode()).hexdigest() for i in range(len(names))]==[t[0] for t in b['definitions']]
source=original['stock']+original['controls']
total=len(original['stock'])
assert total==270
def statement(n):
    r=source[n]
    text=names[r['id']] if r['id'] else ('unknown_item' if n==total+2 else '')
    if r['upper']:text=text.upper()
    if r['slot']:return 'a giveMaxAmmo('+json.dumps(text)+');'
    assert r['argc']
    return 'p giveMaxAmmo('+json.dumps(text)+(',21' if r['argc']==2 else '')+');'
sets=[]
def add(name,ids,issue=0):
    body='p=getent("model","targetname");a=getent("actor","targetname");'+''.join(map(statement,ids))
    assert len(body)<2600
    ok=int(issues_ok(issue) and not source[ids[-1]]['errors'])
    sets.append([name,body,ids,issue,ok])
def issues_ok(i):return i in (0,10,13)
for i in range(0,total,24):add(f'controlled-{i}',list(range(i,min(total,i+24))))
add('wrong-receiver',[total])
add('unknown',[total+2,total+3])
for issue in range(1,13):
    k=next(n for n,v in enumerate(source[:total]) if v['occupied'] and v['peer'] and not v['after'][2]) if issue>=11 else next(n for n,v in enumerate(source[:total]) if v['before'][2] and not v['before'][0] and v['after'][0])
    add(f'fault-{issue}',[k],issue)
k=next(n for n,v in enumerate(source[:total]) if v['before'][2] and not v['before'][0] and v['after'][0])
add('other-cell',[k,k],13)
def emit(x):return '{'+','.join(str(v) for v in x)+'}'
def decl(v):
    return [v['id'],*v['before'],*v['after'],v['peer'],v['count'],v['occupied'],v['newslot'],v['slot'],int(bool(v['errors']))]
raw=[];records=[]
for name,body,ids,issue,ok in sets:
    records.append(emit([json.dumps(name),json.dumps(body),len(raw),len(ids),issue,ok]))
    raw.extend(ids)
content='''typedef struct {int id,a,c,held,afterA,afterC,afterHeld,peer,other,occupied,newslot,actor,refused;} Oracle;
typedef struct {const char*name,*script;int first,count,fault,ok;} Sample;
static const Oracle gold[]={
'''+',\n'.join(emit(decl(t)) for t in source)+'\n};\nstatic const int order[]='+emit(raw)+';\nstatic const Sample samples[]={\n'+',\n'.join(records)+'\n};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(*samples))\n'
content+='static const char*const tableNames[]={"none",'+','.join(json.dumps(names[i+1]) for i in range(len(names)))+'};\n'
target=w/'samples.inc'
report=dict(sessions=len(sets),calls=len(raw),matched=total+3,omitted=[total+1],
            faulty=[i for name,body,ids,i,ok in sets if i],plan=hashlib.sha256(content.encode()).hexdigest())
out=(json.dumps(report,indent=2)+'\n').encode()
if __name__=='verify':
    assert target.read_bytes()==content.encode()
    assert (w/'CASES.json').read_bytes()==out
else:
    target.write_bytes(content.encode())
    (w/'CASES.json').write_bytes(out)
print(len(sets),len(raw),total)
