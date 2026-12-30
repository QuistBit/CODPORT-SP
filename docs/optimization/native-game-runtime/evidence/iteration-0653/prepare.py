"""Reconstruct the accepted five E0654 inputs, then add reversible observers."""
from pathlib import Path
import shutil,json,hashlib
if not __debug__:raise RuntimeError('assertions required')
w=Path('build/native-game-runtime/iteration-0653')
ev=Path('docs/optimization/native-game-runtime/evidence')
where=Path(__file__).parent
root=w/'candidate-src'
parent=w.parent/'iteration-0652'
base=parent/'candidate-src'
control=w.parent/'iteration-0646/candidate-src'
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
source=prior(652,'pose-source.json')
first=prior(652,'source.json')
assert source==grab(parent/'pose-source.json') and first==grab(parent/'source.json')
key=host+'g_cod1_actor_map_sight_pose.inc'
assert set(first['changes'])-set(source['changes'])=={key}
before=scan(base)
assert aggregate(before)==first['after'] and len(before)==1999
before[key]=pin((control/key).read_bytes())
assert aggregate(before)==source['after'] and source['after']['sha256']=='8ada2bd6ea09dcffc0b5b733c68814fe219dd98aa215ea1c48cc2012dc804452'
accepted=prior(652,'applied.json')
assert set(source['changes'])==set(accepted['edits']) and not accepted['new']
for name,steps in accepted['edits'].items():
    s=read(control/name)
    for old,new in steps:s=sub(s,old,new)
    assert s==read(base/name) and before[name]==source['changes'][name]
seals=grab(where/'TRANSFER.json')
def file(path):
    b=(where/path).read_bytes().replace(b'\r\n',b'\n')
    if path=='m31.inc':assert pin(b)==seals['pinned']['m31/m31.inc']
    elif path in seals['carried']:assert pin(b)==seals['git_lf'][path]
    return b.decode().rstrip()+'\n'
def pre(a,x):return (a,x+'\n'+a)
def post(a,x):return (a,a+'\n'+x)
def sample(point):
    return '    E0655Entry(ent,%d,g_frameSliceStage==G_FRAME_ENTITIES,g_frameSliceCursor,g_frameSliceEntity,g_frameSliceTime,&g_cod1AI);'%point
sight=host+'g_cod1_actor_spawn_sight.inc'
links=host+'g_cod1_entity_links.inc'
frame=host+'g_cod1_map_controller_frame.inc'
ready=host+'g_cod1_actor_map_ready.inc'
call='static int ActorFirstSightRead('
site='int G_Cod1MapFirstSightVisit(const C1MCPrepared*r){'
decl='extern void E0655Entry(gentity_t*,int,int,int,int,int,const vmCvar_t*);'
assess=' int ok=ActorFirstSightRead(r,&result,reason,sizeof(reason));'
done=' if(ok){M33Arm(r);M31After(r,&result);}\n'+r''' G_Printf("[E0655 result] t=%d slot=%u ok=%d held=%d reason=%s\n",
  level.time,(unsigned)r->lease.entity.slot,ok,G_Cod1MapFirstHeld(r,&cod1GenericMapOwner,0),reason[0]?reason:"-");'''
ai='\t{ &g_cod1AI, "g_ai", "1", CVAR_CHEAT, 0, qfalse, qfalse },'
slot='int G_Cod1EntityFrameSlot(int slot,void (*visit)(int,gentity_t *)) {'
edits={
 'src/game/g_main.c':[
    post('vmCvar_t g_cod1SpawnAI = { -1 };','static vmCvar_t g_cod1AI = { -1 };'),
    post('\t{ &g_cod1SpawnAI, "g_spawnai", "1", CVAR_LATCH | CVAR_CHEAT, 0, qfalse },',ai),
    pre('void G_RunThink( gentity_t *ent ) {',decl),
    post('        int record=G_Cod1ScriptRecordVisit(ent);',sample(1)),
    post('if(!G_Cod1EntityLinkRunEntity(ent)){G_Error("CoD structural link frame lost its current owner");return;}',sample(2)),
    pre('\t// RF, run scripting\n\tif ( ent->s.number >= MAX_CLIENTS ) {',sample(3)),
    post('\tthinktime = ent->nextthink;',sample(4))],
 links:[pre(slot,'static void M33Visit(int,int,void(*)(int,gentity_t*));'),
    ('EntityVisitOne((int)edge->parent.slot,visit);','M33Visit(slot,(int)edge->parent.slot,visit);'),
    ('EntityVisitOne(slot,visit);','M33Visit(slot,slot,visit);')],
 sight:[pre(call,file('first.inc')),
    ('ActorFirstSightSame(&h)&&ActorSightSample(&h.plan,t,why,cap,NULL,&h,out)',
     'ActorFirstSightSame(&h)&&E0655Sample(&h,out,why,cap)'),
    pre(site,file('motion-m33/visit.inc')+file('m31.inc')+file('entry.inc')),post(assess,done)],
 frame:[pre(' cod1MapFirstCall=NULL;',r''' G_Printf("[E0655 clock] t=%d slot=%u at=%u count=%u frame=%llu taken=%d host=%d bucket=%d stable=%d\n",
  level.time,(unsigned)r->lease.entity.slot,(unsigned)c->controller,(unsigned)c->count,
  (unsigned long long)c->q.generation,p.taken,p.taken?p.host:-1,p.taken?p.bucket:-1,stable);''')],
 ready:[post(' ready=FoleyPrivateQueuedController(&row->lease.entity,now,generation,&serial);',r''' if(ready<0){
  const cod1ActorRecord_t*a=cod1Actors+i;
  const cod1ActorScriptedController_t*m=&a->scriptedController;
  G_Printf("[E0655 refused] t=%d frame=%llu game=%d slot=%u serial=%llu done=%d ready=%d queued=%d entered=%d invalid=%d resumed=%d src=%d top=%d state=%d selection=%llu due=%d\n",
   now,(unsigned long long)generation,level.framenum,(unsigned)actual.entity.slot,(unsigned long long)actual.serial,
   !!f->done,ready,a->scriptedAux.prefix==FRESH_PREFIX_QUEUE_COMMITTED,!!m->entered,!!m->invalid,!!m->resumed4,
   (int)m->currentSource,(int)a->turretMount.currentTop,(int)a->turretMount.currentStack[0],
   (unsigned long long)m->selectionSerial,(int)a->nativeData.entity.cell01a4);
 }''')]}
witness=w.parent/'iteration-0647/edits.json'
assert pin(witness.read_bytes())['sha256']=='703f1599799ebb91c1e634aacf97e3cf47e2a8746f7cb29728e43656686dce64'
audio=prior(647,'source.json')['changes']
for name,steps in grab(witness)['edits'].items():
    if name in (host+'g_cod1_loop_delivery_host.inc',host+'g_cod1_loop_sound_host.inc'):
        assert len(steps)==3 and all('CODPORT_A06' in y for x,y in steps)
        edits[name]=steps
assert len(edits)==7 and key not in edits
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
put(root/key,(control/key).read_bytes())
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
    if path in (host+'g_cod1_loop_delivery_host.inc',host+'g_cod1_loop_sound_host.inc'):assert pin(data)==audio[path]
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
