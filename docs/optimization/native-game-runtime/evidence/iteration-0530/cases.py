from pathlib import Path
import json,hashlib
w=Path('build/native-game-runtime/iteration-0530')
original=json.loads((w/'ORIGINAL.json').read_bytes())
rows=original['rows']
sets=[]
def add(name,ids,issue=0):
    body='p=getent("model","targetname");'
    if issue==15:body+='p=getent("actor","targetname");'
    if issue==16:body+='level.player=p;'
    for pos,i in enumerate(ids):
        row=rows[i]
        args=['','4','4,32.0'][row['args']]
        if issue==14:args='1/0'
        target='p'
        if issue==16:
            if pos:body+='wait 0.05;'
            target='level.player'
        body+='if('+target+' GetStance('+args+')!="'+row['value']+'"){bad=1/0;}'
    assert len(body)<2600
    ok=int(issue in (0,5,10,16,17))
    sets.append([name,body,ids,issue,ok])
for k in range(0,len(rows),16):add(f'flags-{k}',list(range(k,k+16)))
for issue in range(1,18):
    add(f'control-{issue}',[0,2,3,1] if issue==16 else [3],issue)
def emit(x):return '{'+','.join(str(v) for v in x)+'}'
raw=[]
records=[]
for name,body,ids,issue,ok in sets:
    records.append(emit([json.dumps(name),json.dumps(body),len(raw),len(ids) if issue not in (13,14) else 0,issue,ok]))
    raw.extend(ids)
content='''typedef struct {unsigned flags;const char *name;} Oracle;
typedef struct {const char*name,*script;int first,count,fault,ok;} Sample;
static const Oracle gold[]={
'''+',\n'.join(emit([str(r['flags'])+'u',json.dumps(r['value'])])for r in rows)+'\n};\nstatic const int order[]='+emit(raw)+';\nstatic const Sample samples[]={\n'+',\n'.join(records)+'\n};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(*samples))\n'
target=w/'samples.inc'
report=dict(sessions=len(sets),calls=len(raw)-2,matched=len(rows),controlled=len(raw)-2-len(rows),
    successful=sum(s[-1]for s in sets),plan=hashlib.sha256(content.encode()).hexdigest())
out=(json.dumps(report,indent=2)+'\n').encode()
if __name__=='verify':
    assert target.read_bytes()==content.encode()
    assert (w/'CASES.json').read_bytes()==out
else:
    target.write_bytes(content.encode())
    (w/'CASES.json').write_bytes(out)
print(report)
