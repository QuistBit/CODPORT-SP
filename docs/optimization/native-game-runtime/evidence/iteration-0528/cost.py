from pathlib import Path
import json,hashlib,struct
w=Path('build/native-game-runtime/iteration-0528').resolve()
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def previous(name):
    f=ev/'iteration-0527'/name
    data=f.read_bytes().replace(b'\r\n',b'\n')
    assert pin(data)==json.loads((f.parent/'MANIFEST.json').read_bytes())['files'][name]
    return data.decode()
def local(name):
    return (w/name).read_text(encoding="utf-8-sig")
def omit(t,a,b,repl=''):
    left=t.index(a);right=t.index(b,left)
    return t[:left]+repl+t[right:]
def bits(x):return struct.unpack('<I',struct.pack('<f',x))[0]
def vec(x):return '{'+','.join(str(bits(n))+'u' for n in x)+'}'
def samples():
    # Physical Actor slots 0 .. N-1. Equal team, timestamp, flags and
    # distance across both builds, strictly nearer points later in the scan.
    lines=['#define WARM 128','#define N_CALLS 16000',
       'typedef struct {int index,team,stamp;unsigned flags;int ignore,activation;uint32_t xyz[3];} Target;',
       'static const Target series[]={']
    counts=[1,2,7,32]
    total=0;cases=[]
    for n in counts:
        first=total
        for i in range(1,n):
            total+=1
            lines.append('{%d,2,1,0,0,0,%s},'%(i,vec([0,0,13+(n-1-i)])))
        expect=169 if n>1 else 100000000
        script='o=level.a;n=0;while(n<1008){'+'v=o GetClosestEnemySqDist();'*16+'n++;}if(v!=%d){bad=1/0;}'%expect
        cases.append('{"group%d",%s,-1,0,1503,1,%d,%d,0,1,1,%du,{0,0,0}},'%(n,json.dumps(script),first,n-1,bits(expect)))
    lines+=['};','typedef struct {const char*name,*script;int row,fault,method,team,first,count,player,ok,kind;uint32_t value,xyz[3];} Sample;',
            'static const Sample samples[]={',*cases,'};','#define SAMPLE_COUNT (sizeof(samples)/sizeof(samples[0]))']
    return '\n'.join(lines)+'\n'
generated={}
def put(name,data):
    if isinstance(data,str):data=data.encode()
    path=folder/name
    if __name__=='verify':assert path.read_bytes()==data,path
    elif path.exists():assert path.read_bytes()==data,path
    else:path.write_bytes(data)
    generated[key+'/'+name]=pin(data)
for p in (527,528):
    key='series'+str(p)
    folder=w/key
    if __name__!='verify':folder.mkdir(exist_ok=True)
    root=w.parent/('iteration-0'+str(p))
    for f in ('support.inc','select.inc','admit.inc','bridge.inc','filesystem.inc'):
        assert (root/f).read_bytes()==(w/f).read_bytes()
        put(f,(root/f).read_bytes())
    put('clock.c',(where/'clock.c').read_text(encoding='utf-8-sig').strip()+'\n')
    put('objects.rsp',(root/'objects.rsp').read_text().replace('"../','"../../'))
    t=local('probe.c')
    t=omit(t,'#include "../qcommon/cod1_exact_bytes_r242.h"','#include <assert.h>','#include "gsc_host/g_cod1_entity_host.c"\n')
    put('probe.c',t)
    put('map.c',local('map.c').replace('samples[fault].fault==47?INT64_C(4294984346):17050','17050').replace('    extern void matrix(void);matrix();',''))
    a=previous('observer.inc')
    a=omit(a,'#include "vectors.inc"','void setup_player(void);','extern int fault;\n')
    a=omit(a,'void matrix(void){','static cod1ActorLease_t birth(')
    a=a[:a.index('void map_observe(')]
    a+=(where/'measure.inc').read_text(encoding='utf-8-sig').strip()+'\n'
    put('observer.inc',a)
    put('samples.inc',samples())
    put('roster.c','#include "g_spawn.c"\n#include <assert.h>\n'+local('roster.c')[local('roster.c').index('void begin_census'):])
    v=local('vfs.py').replace('len(runs)==480','len(runs)==8').replace("Path(kind+'-clips.json')","Path(sys.argv[3]+'-clips.json')")
    put('vfs.py',v)
    # E0418 inputs are opened from the ordinary iteration working directory.
    needle="str(Path(kind)/'test.exe')],stdin="
    assert v.count(needle)==1
    put('cost_vfs.py',v.replace(needle,"str(Path(kind).resolve()/'test.exe')],cwd=Path.cwd().parent,stdin="))
for k in list(generated):
    if k.startswith('series527') and not k.endswith('objects.rsp'):
        assert generated[k]==generated[k.replace('527','528')]
if __name__=='__main__':print('cost setup',len(generated))
