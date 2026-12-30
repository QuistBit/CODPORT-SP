"""Read the installed map and script references into memory for a static
route check. No original text or maps are written into the receipt.
"""
from pathlib import Path
import sys,zipfile,hashlib,re,json,struct
w=Path('build/native-game-runtime/iteration-0602')
source=Path(__file__).parent
def read(p):return json.loads(p.read_bytes())
def digest(b):return hashlib.sha256(b).hexdigest()
raw_inputs=read(w/'game-inputs.json')
production={}
def component(key):
    k='src/game/'+key
    b=(w/'candidate-src'/k).read_bytes()
    assert dict(bytes=len(b),sha256=digest(b))==raw_inputs[k]
    production[k]=raw_inputs[k]
    return b.decode('utf-8-sig')
assets={}
def data(path,pin):
    for f in reversed(sorted(Path(sys.argv[1]).glob('pak*.pk3'))):
        with zipfile.ZipFile(f) as z:
            q=[k for k in z.namelist()if k.lower().replace('\\','/')==path]
            if not q:continue
            assert len(q)==1
            b=z.read(q[0])
            assert digest(b)==pin
            assets[path]=dict(archive=f.name,bytes=len(b),sha256=pin)
            return b
    raise LookupError(path)
def lines(path,pin):
    return ['']+data(path,pin).decode('cp1252').splitlines()
def tokens(src,number,*wanted):
    s=re.sub(r'\s+','',src[number].split('//')[0].lower())
    k=0
    for part in wanted:k=s.index(part.lower(),k)+len(part)
root=lines('maps/pathfinder.gsc','7d42c29df4d94e5801984a5c0bf31f039bf31c03145d6e120b21a4164a36a984')
peer=lines('maps/_anim.gsc','47ff164b8e5e3f65100129fd904058434bca13ec10eabc2f0216f5de07e879b7')
init=lines('animscripts/init.gsc','29b7a46d29f5b052b3f21c194fb3a1beec1569ba376baf757631dd685d1479af')
shared=lines('animscripts/shared.gsc','f44705b1df96f7697cf589bcd2b766819d694fe733453cde8fb95784115ac1ef')
x=data('maps/pathfinder.bsp','64afbf1369e174745630af4688548558838302af2c68151b6bedebade6e125c0')
assert x[:8]==b'IBSP;\0\0\0'
n,o=struct.unpack_from('<ii',x,8+29*8)
assert 0<n and 0<o<len(x)-n
text=x[o:o+n].rstrip(b'\0').decode('cp1252')
block=r'\{([^}]*)\}'
kv=r'"([^"]+)"\s*"([^"]*)"'
assert not re.sub(block,'',text).strip()
rows=[]
for t in re.findall(block,text):
    assert not re.sub(kv,'',t).strip()
    pairs=re.findall(kv,t)
    assert len(pairs)==len(dict(pairs))
    rows.append(dict(pairs))
assert len(rows)==text.count('{')==text.count('}')==4480
tokens(root,68,'thread','piss','getnode','"piss"','targetname')
tokens(root,1518,'piss','node')
tokens(root,1520,'getentarray','node.target','targetname')
tokens(root,1523,'targets[i].classname','==','"trigger_multiple"')
tokens(root,1528,'else')
tokens(root,1529,'ai=targets[i]')
tokens(root,1543,'wait(7)')
tokens(root,1552,'gun_leave_behind','(ai,')
tokens(peer,560,'gun_leave_behind','(guy,')
tokens(peer,586,'guy','putguninhand','"none"')
tokens(init,99,'self.anim_gunhand','=','"none"')
tokens(init,100,'self.anim_prevputguninhandtime','=','-1')
tokens(init,101,'putguninhand','"right"')
tokens(shared,19,'isdefined','self.anim_guninhand')
tokens(shared,24,'hand==self.anim_gunhand','weaponmodel==self.anim_guninhand')
tokens(shared,31,'self.anim_prevputguninhandtime==time')
def select(field,value):return [i for i,v in enumerate(rows)if v.get(field)==value]
node,=select('targetname','piss')
assert rows[node]['classname']=='node_scripted' and rows[node].get('target')
pair=select('targetname',rows[node]['target'])
trigger,actor=pair
assert rows[trigger]['classname']=='trigger_multiple'
spawn=component('g_spawn.c')
assert 'ent->spawnflags & 1) && G_Cod1SpawnerIntake( ent )' in spawn
assert '!(ent->spawnflags & 1) && Cod1ActorPrefixIntake( ent )' in spawn
bsp=component('gsc_host/g_cod1_actor_bootstrap_host.inc')
assert 'G_Cod1PlacedActorIntake(ent,' in bsp and 'G_Cod1ActorPlacedInitInitial(&api,&lease,&init,' in bsp
vm=component('cod1_gsc/gsc_vm_placed_init.inc')
assert 'entry.entity=row;' in vm and 'strcpy(entry.module,"animscripts/init");' in vm and 'strcpy(entry.function,"main");' in vm
actors=[i for i,q in enumerate(rows)if q.get('classname','').startswith('actor_')]
fixed=[i for i in actors if not (int(rows[i].get('spawnflags','0'))&1)]
assert len(actors)==93 and fixed==[actor] and (node,trigger,actor)==(91,86,89)
result=dict(map_inputs=assets,game_inputs=production,entity_lump_index=29,entity_count=len(rows),
    actor_prefix_count=len(actors),spawner_count=len(actors)-len(fixed),placed_rows=fixed,
    zero_based_bsp_node=node,zero_based_bsp_trigger=trigger,zero_based_bsp_actor=actor,
    owner_initializer_lines=[99,100,101],shared_comparisons=[24,31],map_delay_seconds=7,
    verified_static_route_only=True,actual_runtime_entity_or_operand_observed=False)
p=source/'ROUTE.json'
if source.resolve()==w.resolve() and not p.exists():p.write_bytes((json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
assert read(p)==result
print(len(rows),len(actors),node,trigger,actor,len(fixed))
