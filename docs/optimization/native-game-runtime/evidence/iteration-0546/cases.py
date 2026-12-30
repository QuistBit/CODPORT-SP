from pathlib import Path
import json,re,hashlib
ev=Path('docs/optimization/native-game-runtime/evidence')
w=Path('build/native-game-runtime/iteration-0546')
def sha(b):return hashlib.sha256(b).hexdigest()
original=json.loads((ev/'iteration-0519/ORIGINAL.json').read_bytes())
r=json.loads((ev/'iteration-0520/REFERENCE.json').read_bytes())
choices=json.loads('['+(w.parent/'iteration-0520/views.inc').read_text().split('authors[]={')[1].split('};')[0]+']')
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
    add('original-'+str(i),q,v['ordinal'],v['slot'],v['loading'],v['verbatim'],v['value'],v['argc'],int(not v['errors']))
assert len(sets)==45
for issue in range(1,22):
    idx=7 if issue in [1,2,3,6,9,10,13,16] else 0
    q=choices[issue-18 if issue>=18 else 0] if issue!=17 else 'xmodel/../invalid'
    add('control-'+str(issue),q,idx,0,int(issue!=13),1,1 if issue>=18 else 71,1,int(issue>=18),issue)
# A synchronous child, a deeper child, suspended and zero-wait descendants.
for i,q in enumerate(choices):
    for kind in (1,2,3,4):
        add('thread-'+str(i)+'-'+str(kind),q,0,0,int(kind<=2),1,1 if kind<=2 else 71,1,int(kind<=2))
        sets[-1][1]=sets[-1][1].split(' setViewmodel(')[0].split(';')[0]+';thread '+('nest' if kind==2 else 'setup')+'(p);'
add('retired-declaration',choices[2],0,0,1,1,71,1,0,22)
def emit(vals):return '{'+','.join(json.dumps(x) for x in vals)+'}'
t='''typedef struct {const char *name,*script,*arg,*cfg;int idx,actor,start,expected,ok,fault;} Sample;
static const Sample samples[]={
'''+',\n'.join(emit(row) for row in sets)+'\n};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(*samples))\n'
info=dict(sets=len(sets),original=45,newly_tested=4,children=16,rejected=sum(1-q[-2] for q in sets),late=sum(1-q[6] for q in sets),sha256=sha(t.encode()))
for name,data in [('samples.inc',t.encode()),('CASES.json',(json.dumps(info,indent=2)+'\n').encode())]:
    if __name__=='verify':assert (w/name).read_bytes()==data
    else:(w/name).write_bytes(data)
print(info)
