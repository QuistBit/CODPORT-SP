from pathlib import Path
import struct,json
w=Path('build/native-game-runtime/iteration-0516')
rows=json.loads((w/'ORIGINAL.json').read_bytes())['rows']
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
names={0:'undefined',1:'"stand"',2:'"crouch"',4:'"prone"',8:'"STAND"',16:'"unknown"'}
def show(seq):return '{'+','.join(str(v) for v in (seq or [0]))+'}'
def f(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def code(r):
    s=r['args'];valid=(1,2,4)
    return [v if v in valid else 0 for v in s]
def decl(r):
    cursor,match,ids=r['route'] or (0,0,[])
    flags,*pos=r['node'] or [0,0,0,0]
    return show([int(r['setter']),len(r['args']),show(code(r)),r['mask'],r['after'],len(r['stores']),show([s[1] for s in r['stores']]),
                  int(not r['errors']),r['result'] if r['result']!=None else 1,int(r['actor']),int(bool(r['node'])),
                  flags,show([str(f(x))+'u' for x in pos]),cursor,int(match),len(ids),show(ids)])
out="""typedef struct {
 int setter,argc;unsigned char codes[16];unsigned mask,after,stores,writes[17];int ok,result,actor,occupied;
 unsigned flags,pos[3];int cursor,match,count,ids[32];
} Original;
static const Original golden[]={
"""+',\n'.join(map(decl,rows))+'\n};\n'
calls=[];cases=[]
def group(key,indices,fault=0):
    script='a=level.a;'
    first=len(calls)
    for i in indices:
        r=rows[i];setter=r['setter']
        assert r['actor'] and not r['route'] and not r['node'] and r['args']
        args=','.join(names[x] for x in r['args'])
        if not setter and r['args']==[0]:
            script+='bad=undefined;'
            args='bad'
        script+=('a allowedStances(' if setter else 'v=a isStanceAllowed(')+args+');'
        if i!=indices[0]:assert setter or rows[calls[-1]]['after']==r['mask']
        calls.append(i)
    cases.append(dict(name=key,first=first,count=len(indices),fault=fault,script=script,ok=int(not r['errors'] and not fault)))
good=[i for i,r in enumerate(rows) if r['actor'] and r['args'] and r['setter'] and not r['errors']]
for k in range(0,len(good),13):group('ordered'+str(k),good[k:k+13])
for i,r in enumerate(rows):
    if not r['actor'] or not r['args'] or r['node']:continue
    if r['errors']:group('invalid'+str(i),[i])
    elif len(r['args'])==2 and not r['setter']:group('extra',[i])
for mask in range(8):
    group('mask'+str(mask),[i for i,r in enumerate(rows) if not r['setter'] and not r['node'] and not r['errors'] and r['actor'] and len(r['args'])==1 and r['mask']==mask])
write=good[0]
query=next(i for i,r in enumerate(rows) if r['mask']==7 and not r['node'] and r['args']==[1] and not r['setter'] and r['actor'])
for k,key in enumerate(('host','frame','retire','reuse','no-receipt','occupied','epoch','mask','stale-receipt','previous','planning','spawning','model-busy'),1):
    for i in ([query] if k in [5,6,9,11] else [write,query]):group(key+('W' if i==write else 'R'),[i],k)
out+='static const unsigned scheduled[]='+show(calls)+';\n'
out+='typedef struct {const char*name;int first,count,fault,ok;const char*script;} StanceCase;\nstatic const StanceCase samples[]={\n'
out+=',\n'.join(show([json.dumps(t['name']),t['first'],t['count'],t['fault'],t['ok'],json.dumps(t['script'])]) for t in cases)
out+='\n};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(samples[0]))\n'
put('samples.inc',out.encode())
put('CASES.json',(json.dumps(dict(cases=cases,calls=calls),indent=1)+'\n').encode())
s=(w/'candidate-src/src/game/gsc_host/g_cod1_r243_stance.inc').read_text(encoding="utf-8-sig")
s=s[s.index('static int StanceWrite('):s.index('/* Canonical path')].replace('StanceWrite(','TraceStores(')
for v in ('*mask=0;','*mask|=k;'):
    assert s.count(v)==1
    s=s.replace(v,v+'trace[recorded++]=*mask;')
put('trace.inc',s.encode())
print(len(rows),len(cases),len(calls))
