import runpy
from pathlib import Path
import hashlib,json
w=Path('build/native-game-runtime/iteration-0533')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def put(name,data):
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
obj=w/'game-fields/obj/game'
skip={'gsc_fixture','gsc_session','gsc_native_imports'}
objs=sorted(p for p in obj.glob('*.obj') if p.stem not in skip)
assert len(objs)==57
put('objects.json',(json.dumps({p.name:pin(p.read_bytes()) for p in objs},indent=1)+'\n').encode())
put('objects.rsp',('\n'.join('"game-fields/obj/game/'+p.name+'"' for p in objs)+'\n').encode())
cases=json.loads((w/'CASES.json').read_bytes())+runpy.run_path(str(w/'extra.py'))['items']
real=json.loads((w/'ORIGINAL.json').read_bytes())['cases']+json.loads((w/'READ_ORDER.json').read_bytes())
assert len(cases)==len(real)
samples=[]
def row(tag,txt,values,ok=1,frames=0,mode=0):
    full='main(){r=getent("other","targetname");r probe();print("end");wait 0.05;} '+txt
    expected=''.join(('u'if n is None else str(n))+','for n in values)+('end,'if ok else '')
    samples.append((tag,full,expected,ok,frames,mode))
def observe(script,watch,tail):
    observations=''.join(f'seen{i}={v};'for i,v in enumerate(watch))
    reports=''.join(f'if(isdefined(seen{i}))'+'{print(seen'+str(i)+');}else{print("u");}'for i in range(len(watch)))
    return 'probe(){'+script+observations+reports+'} '+tail
for c,o in zip(cases,real):
    assert o['tag']==c['tag'] and c['values']==o['answers'] and bool(c['problem'])==bool(o['diagnostics'])
    row(c['tag'],observe(c['script'],c['watch'],c['tail']),o['answers'],not c['problem'])
for c in cases:
    if c['tag'] in ('replacement0','replacement1','order0','order1','read-once','read-level.a','read-self.a','read-game["top"]'):
        tail=c['tail'].replace('(){','(){wait 0.05;')
        frames=3 if c['tag']=='order1'else 2 if c['tag']in ('order0','read-once')else 1
        row('wait-'+c['tag'],observe(c['script'],c['watch'],tail),c['values'],1,frames)
# A transient array produced before a key yields. Exercise GC with unrelated
# allocations, a live RHS, and two references to the original destination.
for i,key in enumerate(('0','"k"')):
    row('collect'+str(i),observe('self.q=[];self.q[0]=1;old=self.q;self.q[index()]=payload();',
        ['old.size','self.q.size','self.q['+key+'][1]','old[0]'],
        'index(){wait 0.05;for(i=0;i<1300;i++){z=[];}return '+key+';}payload(){r=[];r[1]=19;return r;}'),
        [1,i+1,19,1],1,1)
row('legacy-capacity',samples[-2][1].split(';} ',1)[1],[],0,1,4)
row('invalid-order','probe(){a=[];a[0][1]=3;a[first()][last()]=undefined;}first(){print(1);return 0;}last(){print(2);return 1.0;}',[2,1],0)
row('retired','probe(){self.q=[];self.q[0]=55;self.q[index()]=undefined;print(8);}index(){wait 0.05;print(66);return 0;}',[],0,1,1)
row('narrow-owned',observe('a=[];a[3]=11;a[3]=undefined;',['a.size'],''),[0],1,0,2)
row('narrow-shared','probe(){a=[];a[3]=11;b=a;a[3]=undefined;}',[],0,0,2)
row('no-delete','probe(){a=[];a[0]=undefined;}',[],0,0,3)
out='typedef struct { const char *tag,*cmd,*expected;int ok,frames,mode; } Sample;\n'
out+='static const Sample samples[]={\n'
for tag,txt,expected,ok,frames,mode in samples:
    out+='{'+','.join(json.dumps(x)for x in [tag,txt,expected,int(ok),frames,mode])+'},\n'
out+='};\n#define SAMPLE_COUNT (sizeof(samples)/sizeof(samples[0]))\n'
if __name__=='verify':assert (w/'samples.inc').read_bytes()==out.encode()
elif __name__=='__main__':
    (w/'samples.inc').write_bytes(out.encode())
    print(len(samples),sum(s[3]for s in samples),sum(s[4]for s in samples),sum(len(s['answers'])for s in real))
