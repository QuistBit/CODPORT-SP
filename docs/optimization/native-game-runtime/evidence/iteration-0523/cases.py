from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0523')
doc=json.loads((w/'ORIGINAL.json').read_bytes())
rows=doc['rows'];later=json.loads(Path('docs/optimization/native-game-runtime/evidence/iteration-0517/ORIGINAL.json').read_bytes())['later'];methods=doc['methods']
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def show(seq):return '{'+','.join(str(v) for v in seq)+'}'
def decl(r):
    return show([r['method'],r['argument'],r['receiver'],r['occupied'],show(r['before']),show(r['after']),
                 int(not r['errors']),r['result'][0] if r['method']==7 and r['result'] else 0,int(r['invalid']=='nonobject'),r['state']])
def expr(slot):return {144:'a',145:'b',146:'c',147:'d',0:'p'}[slot]
def statement(r):
    k=r['method'];value=r['argument'];arguments=[]
    if k==1:arguments=[json.dumps(doc['strings'][value])]
    if k in (4,5):arguments=[expr(value)]
    if r['extra']:arguments.append('777')
    return ('result=' if k==7 else '')+expr(r['receiver'])+' '+methods[str(k)][0]+'('+','.join(arguments)+');'
preamble='a=level.a;b=getent("object","targetname");c=getent("point","targetname");d=getent("other","targetname");p=getent("player","targetname");'
schedule=[];cases=[]
def group(key,indices,fault=0,factory=0):
    first=len(schedule);schedule.extend(indices)
    start=preamble if not factory else 'b=spawnTurret("misc_turret",(0,0,0),"mg42_bipod_unmanned");'
    script=start+''.join(statement(rows[j]) for j in indices)
    ok=int(not rows[indices[-1]]['errors'] and not fault)
    cases.append(dict(name=key,first=first,count=len(indices),fault=fault,script=script,ok=ok,factory=factory))
admitted=[]
for j,(a,b) in enumerate(doc['chains']):
    ids=list(range(a,b));admitted+=ids
    group('placed'+str(j),ids)
    if rows[a]['occupied']==-1:group('spawned'+str(j),ids,factory=1)
for j in range(doc['chains'][-1][-1],len(rows)):
    if rows[j]['invalid']!='class':
        group('single'+str(j),[j]);admitted.append(j)
good=[j for j in admitted if not rows[j]['errors']]
bad=[j for j in admitted if rows[j]['errors']]
def pick(k):return next(i for i in good if rows[i]['method']==k and not rows[i]['extra'])
for factory in (0,1):
    for k in [1,2,3,5,7,8,9,13,14,15]+([16,17,18,19,20,21] if factory else [12]):
        group('fence%d_%d'%(factory,k),[pick(11 if k%2==0 else 2)],k,factory)
out="""typedef struct {
 int kind,arg,receiver,occupant,before[5],after[5],ok,result,absent,state;
} Original;
static const Original golden[]={
"""+',\n'.join(map(decl,rows))+'\n};\n'
out+='static const unsigned scheduled[]='+show(schedule)+';\n'
out+='typedef struct {const char*name;int first,count,fault,ok,factory;const char*script;} CommandCase;\nstatic const CommandCase samples[]={\n'
out+=',\n'.join(show([json.dumps(t['name']),t['first'],t['count'],t['fault'],t['ok'],t['factory'],json.dumps(t['script'])]) for t in cases)
out+='\n};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(samples[0]))\n'
out+='static const struct {int before[5],after[5],now;} boundaries[]={\n'
out+=',\n'.join(show([show(r['before']),show(r['after']),r['now']]) for r in later)+'\n};\n'
put('samples.inc',out.encode())
put('CASES.json',(json.dumps(dict(cases=cases,schedule=schedule),indent=1)+'\n').encode())
print([len(cases)*2,sum(t['count'] for t in cases)*2,sum(t['count'] for t in cases if t['factory'])*2,sum(t['count'] for t in cases if t['ok'])*2])
print(len(rows),len(cases),len(admitted),len(good),len(bad),len(schedule),len(schedule)-len(admitted))
