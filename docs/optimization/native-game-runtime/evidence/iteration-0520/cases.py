from pathlib import Path
import json,re,hashlib
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0520')
def sha(b):return hashlib.sha256(b).hexdigest()
original=json.loads((ev/'iteration-0519/ORIGINAL.json').read_bytes())
r=json.loads((w/'REFERENCE.json').read_bytes())
choices=json.loads('['+(w/'views.inc').read_text().split('authors[]={')[1].split('};')[0]+']')
assert [sha(s.encode()) for s in choices]==[q['label'] for q in r['choices']]
sets=[]
def add(name,text,idx,actor,start,verbatim,out,argv,ok,issue=0):
    script='p=getent("model","targetname");a=getent("actor","targetname");'
    if not start:script+='wait 0.05;'
    script+=('a' if actor else 'p')+' setViewmodel('+json.dumps(text)+(',21' if argv==2 else '')+');'
    label=text if verbatim else text.swapcase()
    sets.append([name,script,text,label,idx,actor,start,out,ok,issue])
for i,v in enumerate(original['views']):
    if not v['argc']:continue
    q=choices[i//12] if i<48 else ''
    assert sha(q.encode())==v['name']
    add('original-'+str(i),q,v['ordinal'],v['slot'],v['loading'],v['verbatim'],v['value'],v['argc'],int(not v['errors'] and not v['writes']))
assert len(sets)==45
for issue in range(1,22):
    idx=7 if issue in [1,2,3,6,9,10,13,16] else 0
    q=choices[issue-18 if issue>=18 else 0] if issue!=17 else 'xmodel/../invalid'
    add('control-'+str(issue),q,idx,0,int(issue!=13),1,1 if issue>=18 else 71,1,int(issue>=18),issue)
def emit(vals):return '{'+','.join(json.dumps(x) for x in vals)+'}'
t='''typedef struct {const char *name,*script,*arg,*cfg;int idx,actor,start,expected,ok,fault;} Sample;
static const Sample samples[]={
'''+',\n'.join(emit(row) for row in sets)+'\n};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(*samples))\n'
info=dict(sets=len(sets),original=41,no_sync=4,rejected=sum(1-q[-2] for q in sets),late=sum(1-q[6] for q in sets),sha256=sha(t.encode()))
for name,data in [('samples.inc',t.encode()),('CASES.json',(json.dumps(info,indent=2)+'\n').encode())]:
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
print(info)
