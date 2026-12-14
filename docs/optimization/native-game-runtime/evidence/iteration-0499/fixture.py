from pathlib import Path
import runpy,json,hashlib
where=Path(__file__).parent
ev=Path('docs/optimization/native-game-runtime/evidence')
d=ev/'iteration-0498'
w=Path('build/native-game-runtime/iteration-0499')
prev=w.parent/'iteration-0498'
def read(p):return json.loads(p.read_bytes())
def text(p):return p.read_text(encoding="utf-8-sig")
def pin(data):return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
def get(k):
    x=(d/k).read_bytes().replace(b'\r\n',b'\n')
    assert pin(x)==read(d/'MANIFEST.json')['files'][k]
    return x.decode()
def put(name,data):
    if isinstance(data,str):data=data.encode()
    if __name__=='verify':assert (w/name).read_bytes()==data,name
    else:(w/name).write_bytes(data)
get('fixture.py')
old=runpy.run_path(str(d/'fixture.py'),run_name='verify')
once=old['once']
source=json.loads((w/'source.json').read_bytes())
assert old['base']['source']['after']==source['before']
s=w/'candidate-src'
compiled={**old['compiled'],**source['changes']}
put('consumer.inc',(prev/'consumer.inc').read_bytes())
refs=[]
def part(file,a,z):
    k='src/cgame/cg_cod1_'+file+'.inc'
    raw=(s/k).read_bytes()
    assert pin(raw)==compiled[k]
    data=b''.join(raw.splitlines(keepends=True)[a-1:z])
    refs.append([k,a,z,pin(data)])
    return data
p='face_unmounted_actor'
put('pose.inc',b'\n'.join([part('turret_actor',10,10),part(p,1,68),part('anim_profile32',50,53),
    part('anim_profile32',55,71),part(p,70,70),b'''static int CGFA4_Walk(const cgfa4Lease_t*l,cgfa4Resource_t*r,float p,c1ab14Accumulator_t*a){abort();return 0;}
#define CGFA4_CourseClip CGFA4_Walk''',part(p,266,289),part(p,299,325),part('shared_pose',162,196),b'#endif']))
put('pose.json',json.dumps(refs,indent=2)+'\n')
cl=text(prev/'client.c')
put('client.c',cl[:cl.index('static int rowReads')]+'''static void*CGTA_Read(const char*name,int*n){abort();}
static void CGSP_Log(const char*why){assert(!strcmp(why,"reset"));}
#include "consumer.inc"
#include "evaluate.inc"
''')
cmd=text(prev/'probe.cmd').replace('iteration-0498','iteration-0499').replace('..\\iteration-0496\\','')
cmd=once(cmd,' /DGAMEDLL ',' /DCGAMEDLL ')
cmd=once(cmd,'map.c probe.c server.c client.c','client.c')
cmd=once(cmd,' @objects.rsp','')
# Reconstruct the translation unit's actual include graph. The build tool
# changes revisions between groups and leaves group 2's headers on disk.
hdr=read(s/'tools/windows-headers.json')['572A']
group=read(s/'tools/windows-x86.json')['cgame']['compile'][1]
assert group['headers']=='572A' and group['sources']==['src/cgame/cg_ents.c']
data=read(w/'final/obj/cgame/dependencies/cg_ents.c.json')['Data']
inputs=(w/'final/obj/inputs').resolve()
for k in data['Includes']:
    q=Path(k).resolve()
    if not q.is_relative_to(inputs):continue
    key=q.relative_to(inputs).as_posix()
    name='matching/'+key
    if __name__!='verify':(w/name).parent.mkdir(exist_ok=True,parents=True)
    put(name,(s/hdr.get(key,key)).read_bytes())
put('probe.cmd',once(cmd,'candidate-src','matching'))
vfs=text(prev/'vfs.py').split('assert not chain')[0].replace("b'client '","b'case '")
put('vfs.py',vfs+'''assert not chain and len(runs)==11
obs=dict(cases=len(runs),unique=len(cache),reads=[len(c) for c in runs],
    chain=[digest(json.dumps(c,separators=(',',':')).encode()) for c in runs],
    resources={digest(k.encode()):[len(v),digest(v)] for k,v in sorted(cache.items())})
Path(kind+'-clips.json').write_bytes((json.dumps(obs,indent=2)+'\\n').encode())
''')
