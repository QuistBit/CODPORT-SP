"""Add reversible same-tick probes and the five original foliage registrations to E0655."""
import runpy
from pathlib import Path
import shutil,json,hashlib
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0654')
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
root=w/'candidate-src'
parent=w.parent/'iteration-0653'
base=parent/'candidate-src'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def grab(p):return json.loads(p.read_bytes())
def put(p,b):
    if __name__!='verify' and (not p.is_file() or p.read_bytes()!=b):p.write_bytes(b)
    assert p.read_bytes()==b,p
def sub(s,a,b):
    assert s.count(a)==1,(a[:90],s.count(a))
    return s.replace(a,b)
def prior(n,f):
    p=ev/f'iteration-{n:04d}'
    b=(p/f).read_bytes().replace(b'\r\n',b'\n')
    assert pin(b)==grab(p/'MANIFEST.json')['files'][f],f
    return json.loads(b)
host='src/game/gsc_host/'
source=prior(653,'source.json')
assert source==grab(parent/'source.json')
before=scan(base)
assert len(before)==1999 and aggregate(before)==source['after'] and source['after']['sha256']=='5f5e9d36c0cb30bb283c9de9f8e2622a20460da490eaeea0c6328c8082c7c024'
seals=grab(where/'TRANSFER.json')
def file(path):
    b=(where/path).read_bytes().replace(b'\r\n',b'\n')
    if path in seals['carried']:assert pin(b)==seals['git_lf'][path]
    return b.decode().rstrip()+'\n'
def pre(a,x):return (a,x+'\n'+a)
def post(a,x):return (a,a+'\n'+x)
regs=runpy.run_path(str(where/'cvars.py'))['confirmed']()
def wrap(x):return '#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP\n'+x+'\n#endif'
def sample(point):
    return wrap('    M37Visit(%s,%d,g_cod1AI.integer);'%('ent' if point<5 else 'NULL',point))
culm='\n'.join('    { &e0656Foliage[%d], "%s", "%s", CVAR_CHEAT, 0, qfalse },'%(i,k,v)for i,(k,v)in enumerate(regs))
init='g_cod1_actor_placed_init.inc'
vis=file('motion-m37/visit.inc')
vis=sub(vis,'} M37Stamp;',r'''} M37Stamp;
extern void E0656Session(unsigned,int);
extern void E0656Frame(unsigned,const gentity_t*,int);
static void E0656Read(const M37Stamp*,const gentity_t*,int);''')
vis=sub(vis,'  G_Printf("[M37]',r'''  if(a&&e){
   E0656Frame(slot,e,point);
   if(point==3)E0656Read(q,e,ai);
  }
  G_Printf("[M37]''')
contact=file('motion-m38/contact.inc')
# windef.h defines the short identifier far even in the flat 32-bit model.
assert contact.count('z->far')==2
contact=sub(sub(contact,'int far,empty','int allFar,empty'),'x.far,','x.allFar,').replace('z->far','z->allFar')
contact=sub(contact,' G_Printf("[M38] t=%d frame=',file('members.inc')+' G_Printf("[M38] t=%d frame=')
full=contact+file('pose.inc')+file('tail.inc')
decl='static void E0656Compare(const cod1ActorLease_t*,const cod1ActorLease_t*,const c1asp14Packet_t*,int);'
edits={
 'src/game/g_main.c':[
    post('vmCvar_t bg_prone_yawcap,bg_prone_softyawedge,g_playerTrailTime;','static vmCvar_t e0656Foliage[5];'),
    post('    { &bg_prone_softyawedge, "bg_prone_softyawedge", "1", CVAR_CHEAT, 0, qfalse },',culm),
    pre('void G_RunThink( gentity_t *ent ) {',wrap('extern void M37Visit(const gentity_t*,int,int);\n'+file('frame.inc'))),
    post('void G_RunThink( gentity_t *ent ) {\n\tfloat thinktime;',sample(2)),
    pre('\tthinktime = ent->nextthink;',sample(3)),
    ('    G_RunFrameEntity(slot,ent);',sample(1)+'\n    G_RunFrameEntity(slot,ent);\n'+sample(4)),
    pre('        g_frameSliceStage = G_FRAME_TAIL;',sample(5))],
 host+'g_cod1_entity_host.c':[
    pre('#include "'+init+'"',vis),
    post('#include "g_cod1_navigation_actor_input.inc"',full)],
 host+init:[post('  cod1Actors[f->lease.actorIndex].nativeData.entity.cell01a8=2;f->completed=1;ok=1;','  M37Placed(&f->lease,f->now);')],
 host+'g_cod1_actor_spawn_sight.inc':[
    pre('static int E0655Sample(',decl),
    post('  pre=E0655Pose(h,0,&b->packet);','  E0656Compare(l,t,&b->packet,pre);')],
 host+'g_cod1_gsc_test.c':[
    post('#include "g_cod1_map_controller_frame.inc"',file('x32d/observe.inc')+file('session.inc'))]}
assert len(edits)==5
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
def rewrite(data,p,q):
    ending=b'\r\n' if b'\r\n' in data and data.count(b'\r\n')==data.count(b'\n') else b'\n'
    def encode(s):return s.encode().replace(b'\n',ending)
    return sub(data,encode(p),encode(q))
for path,patch in edits.items():
    raw=(base/path).read_bytes()
    data=raw
    for p,q in patch:data=rewrite(data,p,q)
    reverse=data
    for p,q in reversed(patch):reverse=rewrite(reverse,q,p)
    assert reverse==raw,path

    put(root/path,data)
after=scan(root)
changes={k:v for k,v in sorted(after.items())if before.get(k)!=v}
assert set(changes)==set(edits) and set(before)==set(after)
revision_headers=source['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
meta=dict(before=source['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers,
          hooks={k:len(v)for k,v in edits.items()},reverse=len(changes))
put(w/'source.json',(json.dumps(meta,sort_keys=True,indent=2)+'\n').encode())
print('reversible',len(changes),sum(map(len,edits.values())),aggregate(after))
