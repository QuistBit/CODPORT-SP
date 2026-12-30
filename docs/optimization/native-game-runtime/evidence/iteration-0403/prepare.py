"""Apply the E0405 association change over a separately staged E0404 source."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0403')
e=Path(__file__).resolve().parent
base=w.parent/'iteration-0402/candidate-src'
stage=w/'candidate-src'
game=Path('src/game')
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
        assert data.count(x)==1,(p,before)
        y=after.encode()
        if b'\r\n' in x:y=y.replace(b'\n',b'\r\n')
        data=data.replace(x,y)
    if (stage/p).read_bytes() not in (data,(base/p).read_bytes()):
        raise RuntimeError(f'Preserving different local file {p}')
    (stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='055f6bd27fbcf39e6b13e1d690b6f0c7fa6876b9e9337c688141507edf8d8b42'
assert not stage.exists()
shutil.copytree(base,stage)
anchor='/* A script_model has an independent tree even before its first clip starts. */'
early=' if(!TurretAnimationAdvance(&next,q.now_ms))goto done;'
assign='  memset(next.gunNode,0,sizeof(next.gunNode));for(i=0;i<2;i++)next.gunNode[i].rate=1;next.gunActive=1;next.treeSerial=op;'
clear='  memset(next.gunNode,0,sizeof(next.gunNode));next.gunActive=0;next.treeSerial=0;'
apply('gsc_host/g_cod1_turret_animation_host.inc',[
 ('    !current(context)||memcmp(&copy,q,sizeof(copy))||TrainingRigKind','    current(context)!=1||memcmp(&copy,q,sizeof(copy))||TrainingRigKind'),
 (anchor,'''/* Original 37BA0 compares the live definition before replacing a tree.
  * Both selected banks resolve exactly one definition per owner. The caller
  * must establish the live allocation, model, map resource and VM catalog.
  * A repeated binding is not a request to advance or restart a clip. */
enum { C1_TREE_KEEP, C1_TREE_ATTACH, C1_TREE_DETACH, C1_TREE_REPLACE };
static int EntityTreeChange(int present,int requested,int sameDefinition){
 if(!requested)return present?C1_TREE_DETACH:C1_TREE_KEEP;
 if(!present)return C1_TREE_ATTACH;
 return sameDefinition?C1_TREE_KEEP:C1_TREE_REPLACE;
}
'''+anchor),
 (''' if(trainingRigTrees[kind].runtime&&G_Cod1EntitySameAllocation(&trainingRigTrees[kind].owner)&&
    !ActorRefEqual(&copy.entity,&trainingRigTrees[kind].owner))return 0;''',
 ''' {const TrainingRigTree *old=trainingRigTrees+kind;
  int present=old->runtime&&G_Cod1EntitySameAllocation(&old->owner);
  if(present&&(!ActorRefEqual(&copy.entity,&old->owner)||old->runtime!=copy.animation.runtime_identity||
     old->catalog!=copy.catalog_identity||old->modelIndex!=g_entities[copy.entity.slot].s.modelindex||
     old->assignedTick>copy.now_ms))return 0;
  if(present){
   /* Each sealed row has one definition for the map lifetime. Another
    * receipt cannot authorize replacement within this same binding. */
   int same=old->source.epoch==next.source.epoch&&old->source.receipt==next.source.receipt&&
    old->source.row==next.source.row&&old->source.ordinal==next.source.ordinal&&old->source.flags==next.source.flags;
   return EntityTreeChange(present,1,same)==C1_TREE_KEEP;
  }
 }'''),
 ('int index,isActor,which=-1,i,ok=0;', 'int index,isActor,which=-1,i,keep=0,ok=0;'),
 (early,''' if(q.method==GSC_ANIMATION_USE_TREE||q.method==GSC_ANIMATION_STOP_USE_TREE){
  if((next.gunActive!=0)!=(next.treeSerial!=0)||next.gunTick>q.now_ms)goto done;
  /* The selected resource bank is immutable and contains one dynamic tree. */
  keep=EntityTreeChange(next.gunActive,q.method==GSC_ANIMATION_USE_TREE,1)==C1_TREE_KEEP;
 }
 if(!keep&&!TurretAnimationAdvance(&next,q.now_ms))goto done;'''),
 (assign, '  if(!keep){\n '+assign+'\n  }'),
 ('if(isActor||!next.gunActive||q.tree[0]', 'if(isActor||q.tree[0]'),
 (clear, '  if(!keep){\n '+clear+'\n  }'),
 (' if(!ActorGenericTurretCommit(&q,&next))goto done;', ' if(keep){ok=1;goto done;}\n if(!ActorGenericTurretCommit(&q,&next))goto done;')
])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
