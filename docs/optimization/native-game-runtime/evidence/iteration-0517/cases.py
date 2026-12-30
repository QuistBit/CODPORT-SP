from pathlib import Path
import json
w=Path('build/native-game-runtime/iteration-0517')
doc=json.loads((w/'ORIGINAL.json').read_bytes())
rows=doc['rows'];later=doc['later'];methods=doc['methods']
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
def show(seq):return '{'+','.join(str(v) for v in seq)+'}'
def decl(r):
    return show([r['method'],r['argument'],r['receiver'],r['occupied'],show(r['before']),show(r['after']),
                 int(not r['errors']),r['result'][0] if r['method']==5 and r['result'] else 0,int(r['invalid']=='nonobject')])
def expr(slot):return {144:'a',145:'b',146:'c',147:'d',0:'p'}[slot]
def statement(r):
    k=r['method'];value=r['argument'];arguments=[]
    if k==1:arguments=[json.dumps(doc['strings'][value])]
    if k in (4,5):arguments=[expr(value)]
    if r['extra']:arguments.append('777')
    return ('result=' if k in (5,6) else '')+expr(r['receiver'])+' '+methods[str(k)][0]+'('+','.join(arguments)+');'
preamble='a=level.a;b=getent("object","targetname");c=getent("point","targetname");d=getent("other","targetname");p=getent("player","targetname");'
schedule=[];cases=[]
def group(key,indices,fault=0):
    first=len(schedule);schedule.extend(indices)
    script=preamble+''.join(statement(rows[j]) for j in indices)
    ok=int(not rows[indices[-1]]['errors'] and not fault)
    cases.append(dict(name=key,first=first,count=len(indices),fault=fault,script=script,ok=ok))
def supported(r):
    return not (r['method'] in (5,6,10) and r['before'][0]==145 and r['occupied']==144 or r['invalid'] in ('class','type'))
admitted=[i for i,r in enumerate(rows) if supported(r)]
good=[i for i in admitted if not rows[i]['errors']]
bad=[i for i in admitted if rows[i]['errors']]
for k in range(0,len(good),14):group('commands'+str(k),good[k:k+14])
for j in bad:group('invalid'+str(j),[j])
def pick(k,v=0):return next(i for i in good if rows[i]['method']==k and rows[i]['argument']==v and rows[i]['occupied']<0 and rows[i]['before'][0]==-1)
for k,name in enumerate(('host','frame','retire','reuse','epoch','argument','entity','setup','previous','alive','active','allocation'),1):
    for kind,value in ([(5,145)] if k in (4,10,11) else [(4,0)] if k==6 else [(1,3),(4,144),(5,145)]):
        group(name+str(kind),[pick(kind,value)],k)
out="""typedef struct {
 int kind,arg,receiver,occupant,before[5],after[5],ok,result,absent;
} Original;
static const Original golden[]={
"""+',\n'.join(map(decl,rows))+'\n};\n'
out+='static const unsigned scheduled[]='+show(schedule)+';\n'
out+='typedef struct {const char*name;int first,count,fault,ok;const char*script;} CommandCase;\nstatic const CommandCase samples[]={\n'
out+=',\n'.join(show([json.dumps(t['name']),t['first'],t['count'],t['fault'],t['ok'],json.dumps(t['script'])]) for t in cases)
out+='\n};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(samples[0]))\n'
out+='static const struct {int before[5],after[5],now;} boundaries[]={\n'
out+=',\n'.join(show([show(r['before']),show(r['after']),r['now']]) for r in later)+'\n};\n'
put('samples.inc',out.encode())
put('CASES.json',(json.dumps(dict(cases=cases,schedule=schedule),indent=1)+'\n').encode())
print(len(rows),len(cases),len(admitted),len(good),len(bad),len(schedule),len(schedule)-len(admitted))
