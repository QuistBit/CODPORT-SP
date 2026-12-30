"""Validate the same hierarchy for simultaneous independent owners."""
from pathlib import Path
import hashlib,json,shutil
w=Path('build/native-game-runtime/iteration-0427/joint')
e=Path(__file__).resolve().parent
base=w.parent/'candidate-src'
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
    if __name__=='verify':assert (stage/p).read_bytes()==data,p
    else:(stage/p).write_bytes(data)
source=index(base)
assert aggregate(source)['sha256']=='2343c4479a32e6a3bb9065d3c72b5b9f7f516d08394a9bb908822e24a4ac4298'
if __name__=='verify':assert stage.is_dir()
elif not stage.exists():shutil.copytree(base,stage)
def read(name):return (e/name).read_text(encoding="utf-8-sig").rstrip()
v='game/cod1_gsc/'
h='game/gsc_host/'
def before(tag,s):return (tag,s+'\n'+tag)
def add(tag,s):return (tag,tag+'\n'+s)
apply(h+'g_cod1_actor_generic_host.inc',[
 add('static cod1ActorBankOwner_t cod1GenericMapOwner;', 'static uint64_t cod1GenericMapPeer;'),
 ('cod1GenericMapOwner.program&&!cod1TurretAnimationReceipt&&','cod1GenericMapOwner.program&&cod1GenericMapPeer==cod1TurretAnimationReceipt&&'),
 add('ActorOverlap(p,n,&cod1GenericMapOwner,sizeof(cod1GenericMapOwner))||','    ActorOverlap(p,n,&cod1GenericMapPeer,sizeof(cod1GenericMapPeer))||'),
 add('memset(&cod1GenericMapOwner,0,sizeof(cod1GenericMapOwner));',' cod1GenericMapPeer=0;'),
 ('return b&&b->program&&b->epoch&&b->epoch==cod1EntityEpoch&&b->program==cod1GenericMapOwner.program&&',
  'return b&&b->program&&b->epoch&&b->epoch==cod1EntityEpoch&&cod1GenericMapPeer==cod1TurretAnimationReceipt&&b->program==cod1GenericMapOwner.program&&'),
 ('return b&&cod1PlacedBankBusy&&b->epoch==cod1EntityEpoch&&!cod1TurretAnimationReceipt&&',
  'uint64_t peer=cod1TurretAnimationReceipt;\n return b&&cod1PlacedBankBusy&&b->epoch==cod1EntityEpoch&&'),
 ('b->epoch==cod1EntityEpoch&&!cod1TurretAnimationReceipt&&!cod1GenericEpoch&&!cod1GenericReceipt&&',
  'b->epoch==cod1EntityEpoch&&peer==cod1TurretAnimationReceipt&&(!peer||TurretAnimationBanks())&&!cod1GenericEpoch&&!cod1GenericReceipt&&'),
 ('int useTree=0,useObject=0;', 'int useTree=0,useObject=0;uint64_t peer=receipt;'),
 ('b->epoch!=epoch||cod1GenericEpoch||cod1GenericReceipt||receipt)return 0;',
  'b->epoch!=epoch||cod1GenericEpoch||cod1GenericReceipt||(peer&&!TurretAnimationBanks()))return 0;'),
 ('if(!b){\n  catalog=gsc_animation_catalog_parse(','''if(!b||peer){
  if(peer!=cod1TurretAnimationReceipt||!TurretAnimationBanks())goto done;
  catalog=gsc_animation_catalog_parse('''),
 ('if(b)e=names[i+1];','''if(b){
   e=names[i+1];
   /* Every authored row must agree. Neither numeric owner ID nor count
    * alone identifies a catalog shared by two playback consumers. */
   if(peer){
    GscAnimationCatalogEntry other;
    if(!gsc_animation_catalog_entry(catalog,i,&other)||e.ordinal!=other.ordinal||
       e.flags!=other.flags||e.parent!=other.parent||e.source_offset!=other.source_offset||
       strcmp(e.name,other.name))goto done;
   }
  }'''),
 ('if(!ActorGenericMapCurrent(b)||cod1GenericOperation.cancelled||cod1GenericMapOwner.program)goto done;',
  'if(!ActorGenericMapCurrent(b)||peer!=cod1TurretAnimationReceipt||cod1GenericOperation.cancelled||cod1GenericMapOwner.program)goto done;'),
 ('if(b)cod1GenericMapOwner=*b;', 'if(b){cod1GenericMapOwner=*b;cod1GenericMapPeer=peer;}')])
apply(h+'g_cod1_actor_placed_init.inc',[
 ('if(b&&(!ActorGenericMapCurrent(b)||receipt))return 0;', 'if(b&&!ActorGenericMapCurrent(b))return 0;'),
 ('!cod1TurretAnimationReceipt&&cod1GenericTopology.count==C1GA_COUNT&&','(!cod1GenericMapPeer||TurretAnimationBanks())&&cod1GenericTopology.count==C1GA_COUNT&&'),
 ('int ok=ActorPlacedBanks(&owner);',r'''int ok=ActorPlacedBanks(&owner);
 G_Printf("[Actor catalog] resources=%d peer=%llu verified=%llu mapProgram=%llu legacy=%llu clips=%u\n",
  ok,cod1TurretAnimationReceipt,cod1GenericMapPeer,cod1GenericMapOwner.program,cod1GenericReceipt,cod1LocoResources.count);''')])
candidate=index(stage)
manifest={'source_count':len(candidate),'source_hash_set':aggregate(candidate),
          'changed':{k:v for k,v in sorted(candidate.items()) if source.get(k)!=v}}
if __name__=='verify':assert manifest==json.loads((w/'source.json').read_bytes())
else:(w/'source.json').write_bytes((json.dumps(manifest,indent=2)+'\n').encode())
print(len(manifest['changed']),manifest['source_hash_set'])
