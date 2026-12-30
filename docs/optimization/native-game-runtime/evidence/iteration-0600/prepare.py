from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0600')
prev=w.parent/'iteration-0599'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0599/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0601' and b['source']['after']['sha256']=='39717533e225e4d7b770544427985f724ce80ab64306dbef038e42dc766d3577'
def pin(data):
    return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def aggregate(mapping):
    return pin(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode())
def scan(folder):
    return {p.relative_to(folder).as_posix():pin(p.read_bytes()) for p in (folder/'src').rglob('*') if p.is_file()}
def read(p):return p.read_text(encoding="utf-8-sig")
def put(p,data):
    if __name__=='verify':assert p.read_bytes()==data,p
    elif not p.exists() or p.read_bytes()!=data:p.write_bytes(data)
def sub(s,a,b):
    assert s.count(a)==1,a
    return s.replace(a,b)
before=scan(base)
assert aggregate(before)==b['source']['after'] and len(before)==1942
if not root.exists() and __name__!='verify':shutil.copytree(base,root)
v='src/game/cod1_gsc/'
h='src/game/gsc_host/'
def edit(name,*edits):
    t=read(base/name)
    for old,repl in edits:t=sub(t,old,repl)
    if b'\r\n' in (base/name).read_bytes():t=t.replace('\n','\r\n')
    put(root/name,t.encode())
source=Path(__file__).parent
def prior(n,f):
    p=d/f'iteration-{n:04d}'/f
    raw=p.read_bytes().replace(b'\r\n',b'\n')
    assert pin(raw)==json.loads((p.parent/'MANIFEST.json').read_bytes())['files'][f]
    return raw.decode()
def inc(name):return read(source/name).strip()+'\n'
def before_line(anchor,data):
    return anchor,data+anchor

entry=json.loads(prior(599,'ENTRY.json'))
assert entry['source_set']==b['source']['after'] and entry['failed']['script_line']==570
assert entry['failed']['helper']=='spawn' and entry['starts'][0][1]==1150
assert entry['recorded_supervisor_label']=='E0600' and entry['experiment']=='E0601'
g='src/game/'
edit(g+'g_cod1_item_lifecycle.h',
    before_line('} cod1ItemLifecycleServices_t;',"""    /* Both capabilities are bound together by the live map. */
    int (*script_register)(void *,int wp,int index,uintptr_t row,int definition);
    int (*script_acquire)(const GscEntityRef *,const GscEntityRef *,
        int32_t *,int (*)(void *),void *);
"""),
    before_line('/* Map-owned, copied registry',"""int G_Cod1ScriptItemAcquire(const GscEntityRef *,const GscEntityRef *,
    int32_t *,int (*)(void *),void *);

"""))
edit(h+'g_cod1_entity_host.c',
    before_line('static int EntitySpawnWithFlags(', 'static int ScriptItemService(void);\n'),
    before_line('    if(classname&&(!strcmp(classname,"weapon_m1carbine")',"""    if(classname&&ScriptItemService()&&strcmp(classname,"script_origin")&&
       strcmp(classname,"script_model"))
        return G_Cod1ItemLifecycleSpawn(classname,origin,flags,out,error,size);
"""))
edit(h+'g_cod1_map_items.inc',
    before_line('static int GscMapItemBegin(',inc('register.inc')),
    before_line(' if(!G_Cod1ItemLifecycleSelect(&registry,&services,error,cap)',""" if(gscVehicleFramesSelected){
  services.script_register=GscMapItemRegister;
  services.script_acquire=G_Cod1ScriptItemAcquire;
 }
"""))
edit(h+'g_cod1_entity_delete.inc',
    before_line('    if(EntityVisibilityEligible(ent)||EntityTriggerOriginEligible(ent))',
        '    if(G_Cod1ItemLifecycleOwns(ref))return ScriptItemBody(ref);\n'))
edit(h+'g_cod1_entity_links.inc',
    before_line(' if(cod1EntityLinks[r->slot].brushIndex)return EntityLinkBrushCurrent(r,e);',
        ' if(e->s.eType==ET_ITEM)return ScriptItemBody(r);\n'),
    before_line('/* 26720 -> 26808.',inc('item_link.inc')))
edit(g+'g_items.c',
    before_line('#include "g_cod1_entity_host.h"',"""#include "g_cod1_item_lifecycle.h"
int G_Cod1ScriptItemLinkFrame(gentity_t *);
"""),
    before_line('int Pickup_Weapon( gentity_t *ent, gentity_t *other )',inc('acquire.inc')),
    ('if(G_Cod1DroppedItemFrame(ent))return;',"""if(G_Cod1DroppedItemFrame(ent))return;
    if(ent->s.eType==ET_ITEM){
        int linked=G_Cod1ScriptItemLinkFrame(ent);
        if(linked<0){G_Error("CoD item link lost the current allocation");return;}
        if(linked){G_RunThink(ent);return;}
    }"""))
file=h+'g_cod1_item_lifecycle.inc'
old=read(base/file)
begin=old.index('    if(!LiveItemResourceCurrent(&row)||\n       cod1LiveItemGuard.services.read_registration')
end=old.index('    if(!acquired && (serviceResult',begin)
previous=''.join('    '+x for x in old[begin:end].splitlines(keepends=True))
edit(file,
    ('    int cap,wp,itemIndex,modelSlot,flags,count,ground,consumed;',
     '    int cap,wp,itemIndex,modelSlot,flags,count,ground,consumed;\n    int immediate,ordinary;'),
    before_line('static int LiveItemBodyFields(','''static int ScriptItemAttached(const GscEntityRef *);
static int ScriptItemLinkBorn(const GscEntityRef *);
static int ScriptItemTrajectory(const GscEntityRef *ref,const Cod1LiveItem *r,const gentity_t *e) {
    if(e->s.pos.trType!=e->s.apos.trType)return 0;
    if(e->s.pos.trType==TR_STATIONARY)return 1;
    return r->immediate&&e->s.pos.trType==TR_INTERPOLATE&&ScriptItemAttached(ref);
}
'''),
    ('e->s.pos.trType==TR_STATIONARY && !e->s.pos.trTime', 'ScriptItemTrajectory(ref,r,e) && !e->s.pos.trTime'),
    ('e->s.apos.trType==TR_STATIONARY && !e->s.apos.trTime','!e->s.apos.trTime'),
    ('!services->pickup_notify||!CAR_Current(input)','!services->pickup_notify||!!services->script_register!=!!services->script_acquire||!CAR_Current(input)'),
    before_line('static int LiveItemClass(',inc('class.inc')),
    ('    if(!(flags&1)){\n        if(cod1LiveItemGuard.services.floor_trace',"""    /* The running script constructor links at the provided coordinate.
     * Only the older placement path asks the world for a floor. */
    if(row->immediate)ground=(flags&1)?0:ENTITYNUM_NONE;
    else if(!(flags&1)){
        if(cod1LiveItemGuard.services.floor_trace"""),
    ('    GscEntityRef ref;gentity_t *e=NULL;int ok=0;size_t length;','''    GscEntityRef ref;gentity_t *e=NULL;int ok=0,selected=-1;size_t length;
    const char *why="item spawn requires a complete current linked item";'''),
    ('    if(!LiveItemClass(classname,&row)||!LiveItemBegin(NULL,NULL))goto refuse;',"""    if(ScriptItemService()){
        selected=ScriptItemClass(classname,&row,error,size);
        if(!selected)return 0;
        if(selected<0)why="script item class has no registered match";
    }
    if(selected<0&&!LiveItemClass(classname,&row))goto refuse;
    why="item spawn lacks a current map and registry";
    if(!LiveItemBegin(NULL,NULL))goto refuse;"""),
    before_line('    if(!LiveItemResource(&row)||!LiveItemCurrent(&cod1LiveItemGuard)||\n       cod1LiveItemSerial==UINT64_MAX||level.num_entities>ENTITYNUM_MAX_NORMAL||',
        '    why="item spawn lacks a current interaction row, model or slot";\n'),
    before_line('    e=G_Spawn();',"""    if(row.immediate){
        why="item registration refused by the current map";
        if(cod1LiveItemGuard.services.script_register(cod1LiveItemGuard.services.user,
            row.wp,row.itemIndex,row.itemRow,row.descriptor.weapon_index)!=1||
            !LiveItemCurrent(&cod1LiveItemGuard))goto done;
    }
    why="item allocation, placement or link no longer current";
"""),
    ('    ok=LiveItemInstall(&ref,&row,flags,origin,angles,row.count);',"""    ok=LiveItemInstall(&ref,&row,flags,origin,angles,row.count);
    if(ok&&row.immediate)ok=ScriptItemLinkBorn(&ref);"""),
    ('LiveItemError(error,size,"R216 grenade spawn requires a complete current linked item")','LiveItemError(error,size,why)'),
    (old[begin:end],"""    if(row.ordinary){
        /* An ordinary inventory pickup consumes one item even when count=0
         * requests the definition default. The other service counts units. */
        if(!row.immediate||!activated||!ScriptItemService()||
           !LiveItemResourceCurrent(&row)||!LiveItemCurrent(&cod1LiveItemGuard))goto done;
        serviceResult=cod1LiveItemGuard.services.script_acquire(&item,&player,&accepted,
            LiveItemCurrent,&cod1LiveItemGuard);
        acquired=accepted==1;
        if(acquired&&level.num_entities==cod1LiveItemGuard.count+1&&
           level.num_entities<=ENTITYNUM_MAX_NORMAL)cod1LiveItemGuard.count=level.num_entities;
    }else{
"""+previous+"    }\n"))
revision_headers=json.loads(prior(589,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1942 and len(changes)==7,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
