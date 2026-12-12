"""Ordinary record SET on the exact E0424 candidate."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0423')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0422/candidate-src'
stage=w/'candidate-src'
game=Path('src')
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def index(root):
    return {p.relative_to(root).as_posix():pin(p.read_bytes()) for p in (root/'src').rglob('*') if p.is_file()}
def aggregate(d):
    return pin(json.dumps(d,sort_keys=True,separators=(',',':')).encode())
def apply(name, changes):
    p=game/name
    data=(base/p).read_bytes()
    for before,after in changes:
        x=before.encode()
        if x not in data:
            x=x.replace(b'\n',b'\r\n')
        if x not in data:
            import re
            hits=re.findall(rb'\r?\n'.join(re.escape(part) for part in before.encode().split(b'\n')),data)
            assert len(hits)==1,(p,before[:60])
            x=hits[0]
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    (stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='f58113a36a06b42c9437ec27aad2fedcf11f8683a8f3593501b4a631be62e105'
if not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
def create(name,text):
    p=game/name
    data=text.rstrip().encode()+b'\n'
    assert not (base/p).exists()
    if (stage/p).exists():assert (stage/p).read_bytes()==data
    (stage/p).write_bytes(data)

def body(path,start,end=''):
    raw=(base/game/path).read_text(encoding="utf-8")
    n=raw.index(start)
    return raw[n:raw.index(end,n) if end else len(raw)].rstrip()
v='game/gsc_host/g_cod1_actor_'
r=v+'scripted_record.inc'
loco=v+'locomotion_resources.inc'
sel=v+'locomotion_select.inc'
f=v+'scripted_frame.inc'
apply(sel,[
 ('static int ActorLocomotionControllerCurrent(const cod1ActorRecord_t*a,uint64_t serial){',
  'static int ActorLocomotionSourceCurrent(const cod1ActorRecord_t*a,uint64_t serial){'),
 ('  !cod1NormalRecords[a-cod1Actors]&&a->scriptedAux.record==FRESH_AUX_EMPTY&&\n  a->scriptedAux.link==FRESH_LINK_UNATTACHED;\n}\nstatic int ActorOrdinaryClockOwner(const C1GARecord*r){',
 '''  a->scriptedAux.link==FRESH_LINK_UNATTACHED;
}
static int ActorLocomotionControllerCurrent(const cod1ActorRecord_t*a,uint64_t serial){
 return ActorLocomotionSourceCurrent(a,serial)&&!cod1NormalRecords[a-cod1Actors]&&
        a->scriptedAux.record==FRESH_AUX_EMPTY;
}
static int ActorOrdinarySourceCurrent(const C1GARecord*r){'''),
 ('return ActorLocomotionControllerCurrent(a,r->lease.serial)&&m->selectionSerial','return ActorLocomotionSourceCurrent(a,r->lease.serial)&&m->selectionSerial'),
 ('static int ActorLocomotionAnimationScope(','''static int ActorOrdinaryClockOwner(const C1GARecord*r){
 return ActorOrdinarySourceCurrent(r)&&!cod1NormalRecords[r->lease.actorIndex]&&
        cod1Actors[r->lease.actorIndex].scriptedAux.record==FRESH_AUX_EMPTY;
}
static int ActorLocomotionAnimationScope(''')])
apply(loco,[
 ('static int ActorOrdinaryClockOwner(const C1GARecord*);','''static int ActorOrdinaryClockOwner(const C1GARecord*);
static int ActorRecordClockState(const C1GARecord*);'''),
 ('if(ActorOrdinaryClockOwner(r)||ActorLocomotionActive(r))return 1;', '''/* An expired record must fail full closure, never fall back to another clock. */
 if(ActorOrdinaryClockOwner(r)||ActorRecordClockState(r)!=0||ActorLocomotionActive(r))return 1;'''),
 ('static int ActorLocomotionClosureView(const C1GARecord*r,const C1ActorXAnimView*view){\n unsigned i;',
  '''static int ActorLocomotionClosureView(const C1GARecord*r,const C1ActorXAnimView*view){
 unsigned i;
 if(ActorRecordClockState(r)<0)return 0;'''),
 ('static int ActorLocomotionMutate(C1GARecord*r,const GscActorAnimationRequest*q){',
  read('set.inc')+'\nstatic int ActorLocomotionMutate(C1GARecord*r,const GscActorAnimationRequest*q){')])
apply(f,[
 (' if(ActorOrdinaryClockOwner(r))return ActorLocomotionMutate(r,q);',
 ''' if(constructor&&(ActorOrdinaryClockOwner(r)||ActorRecordClockState(r)!=0)){
  if(ActorRecordClockState(r)<0||q->method!=GSC_ACTOR_ANIMATION_SET||
     q->scalar_bits[0]!=0x3f800000u||q->scalar_bits[1]!=0x3e4ccccdu||q->scalar_bits[2]!=0x3f800000u||
     q->runtime_identity!=r->runtime||q->catalog_identity!=r->catalog||
     !ActorRefEqual(&q->entity,&r->lease.entity)||q->now_ms!=r->tick)return 0;
  return ActorRecordSet109(r,n,q->notify,(size_t)(end-q->notify));
 }
 if(ActorOrdinaryClockOwner(r))return ActorLocomotionMutate(r,q);''')])
apply(r,[
 (' unsigned clipNative;int created,updated,present;', ''' uint64_t clockSelection,clockIdentity,clockResources;int clockSource;
 unsigned clipNative;int created,updated,present;'''),
 ('static int ActorNormalScope(',read('clock.inc')+'\nstatic int ActorNormalScope('),
 (' r=cod1GenericActors+l.actorIndex;\n if(!r->used||r->runtime!=o->q.runtime_identity', ''' r=cod1GenericActors+l.actorIndex;
 if(o->record->clockSelection){
  if(!o->direct||!ActorRecordClockMatches(r,o->record))return 0;
 }else if(ActorOrdinaryClockOwner(r))return 0;
 if(!r->used||r->runtime!=o->q.runtime_identity'''),
 ('record->resources=cod1ScriptedResources.revision;o->record=record;', '''record->resources=cod1ScriptedResources.revision;o->record=record;
  if(direct&&!ActorRecordClockCapture(record,cod1GenericActors+l.actorIndex))goto done;'''),
 ('!FreshBootstrapTarget(&lease)||cod1NormalRecords[lease.actorIndex]!=o->record)return 0;',
 '''!FreshBootstrapTarget(&lease)||cod1NormalRecords[lease.actorIndex]!=o->record||
    ActorRecordClockState(cod1GenericActors+lease.actorIndex)<0)return 0;'''),
 (' /* 109 sets goal 1 with no name or forced restart.', ''' if(o->before.clockSelection){
  if(ActorRecordClockState(r)!=1)return 0;
  return ActorRecordSet109(r,n,NULL,0);
 }
 /* 109 sets goal 1 with no name or forced restart.''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
