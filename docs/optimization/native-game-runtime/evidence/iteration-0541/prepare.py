from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0541')
prev=w.parent/'iteration-0540'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0540/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0542' and b['source']['after']['sha256']=='4f56c41219330b29f1bc74268c39eae14a6b8ea40af06f77da33efe20fe92e1e'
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
assert aggregate(before)==b['source']['after'] and len(before)==1939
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

def block(name,a,b):
    s=read(base/name);start=s.index(a)
    return s[start:s.index(b,start)]
edit('src/game/g_cod1_path_entity_registry.inc',
 ("(!strcmp(ent->classname,\"weapon_m1carbine\")||!strcmp(ent->classname,\"weapon_thompson\")||!strcmp(ent->classname,\"weapon_springfield\")||!strcmp(ent->classname,\"weapon_fraggrenade\"))?9:",
  '''/* A possible dynamic row. Completion requires an exact first table
   * match, a real inventory slot and a live registered model. */
  !strncmp(ent->classname,"weapon_",7)?9:'''))
edit('src/game/g_cod1_weapon_mask.inc',
 ("#include \"bg_cod1_weapondef.h\"",
  "#include \"bg_cod1_inventory.h\""),
 ('''static const char*Cod1WeaponMaskName(const char*classname,int*slot){
 if(!classname)return NULL;
 if(!strcmp(classname,"weapon_m1carbine")){*slot=WP_M1CARBINE;return "m1carbine";}
 if(!strcmp(classname,"weapon_thompson")){*slot=WP_THOMPSON;return "thompson";}
 if(!strcmp(classname,"weapon_springfield")){*slot=WP_SPRINGFIELD;return "springfield";}
 if(!strcmp(classname,"weapon_fraggrenade")){*slot=WP_GRENADE_PINEAPPLE;return "fraggrenade";}
 return NULL;
}
''',
  ""),
 (''' const char*name;const cwDef_t*d=NULL;unsigned revision=CW_RegistryRevision();
 int slot,index,i,count=CW_Count(),radiant,model;char path[MAX_QPATH];const char*world;
 name=Cod1WeaponMaskName(e->classname,&slot);
 if(!name||!revision||count<1||count>CW_MAX_DEFS||item->giType!=IT_WEAPON||item->giTag!=slot)return 0;
 if(!Cod1WeaponRegistrySnapshot(revision,count))return 0;
 for(index=0;index<count;index++){
  d=CW_Get(index);if(!d||!memchr(d->name,0,sizeof(d->name)))return 0;
  if(!strcmp(d->name,name))break;
 }
 if(index==count)return 0;
''',
  ''' const cwDef_t*d;unsigned revision=CW_RegistryRevision();
 int index,i,count=CW_Count(),radiant,model;char path[MAX_QPATH];const char*world;
 if(!e->classname||!revision||count<1||count>CW_MAX_DEFS||item->giType!=IT_WEAPON)return 0;
 if(!Cod1WeaponRegistrySnapshot(revision,count))return 0;
 /* Aliases retain the original BSP class. A port inventory slot resolves
  * the definition root independently of its position in the file list. */
 index=CW_WeaponRoot(item->giTag);
 if(index<0||index>=count)return 0;
 d=CW_Get(index);if(!d||!d->name[0])return 0;
'''))
edit('src/game/g_cod1_health_mask.inc',
 (" const char*name;char nameText[128];",
  " const char*name;char nameText[128],modelText[MAX_QPATH],classText[MAX_QPATH];"),
 (''' if(!strcmp(name,"weapon_m1carbine"))return "xmodel/weapon_m1carbine";
 if(!strcmp(name,"weapon_thompson"))return "xmodel/weapon_thompson";
 if(!strcmp(name,"weapon_springfield"))return "xmodel/weapon_springfield";
 if(!strcmp(name,"weapon_fraggrenade"))return "xmodel/weapon_mk2fraggrenade";
''',
  ""),
 (''' if(r->kind!=8)return r->kind==9;
 if(h->phase<1||h->phase>4||e->targetname!=h->name||
    (e->targetname&&strcmp(e->targetname,h->nameText))||
    e->item!=bg_itemlist+h->itemIndex||memcmp(e->item,&h->item,sizeof(h->item))||
    e->item->giType!=IT_HEALTH||!e->classname||!e->item->classname||
    strcmp(e->item->classname,e->classname))return 0;
 model=Cod1HealthModel(e->classname);
 return model&&e->model&&!strcmp(model,e->model);
''',
  ''' if((r->kind!=8&&r->kind!=9)||h->phase<1||h->phase>4||e->targetname!=h->name||
    (e->targetname&&strcmp(e->targetname,h->nameText))||
    e->item!=bg_itemlist+h->itemIndex||memcmp(e->item,&h->item,sizeof(h->item))||
    !e->classname||!e->item->classname||strcmp(h->classText,e->classname)||
    !e->model||strcmp(h->modelText,e->model))return 0;
 if(r->kind==9){
  /* Read-only resource verification fences the complete registry on
   * both sides of the lookup. Construction also guards other calls. */
  return e->item->giType==IT_WEAPON&&
   ((h->phase==2||h->phase==4)||Cod1WeaponMaskCurrent(ref->slot));
 }
 model=Cod1HealthModel(e->classname);
 return e->item->giType==IT_HEALTH&&!strcmp(e->item->classname,e->classname)&&
  model&&!strcmp(model,e->model);
'''),
 ("expected=Cod1HealthModel(before.classname);",
  "expected=h->modelText;"),
 ("if((r->kind==9&&!Cod1WeaponMaskCurrent(ref->slot))||!expected||!before.model",
  "if((r->kind==9&&!Cod1WeaponMaskCurrent(ref->slot))||!*expected||!before.model"),
 (" cod1HealthReadBusy=1;trap_GetConfigstring(",
  " memset(path,0xff,sizeof(path));cod1HealthReadBusy=1;trap_GetConfigstring("),
 ("&&!strcmp(path,expected);",
  "&&memchr(path,0,sizeof(path))&&!strcmp(path,expected);"),
 (" model=Cod1HealthModel(e->classname);index=Cod1HealthItemIndex(item);",
  " model=r->kind==8?Cod1HealthModel(e->classname):e->model;index=Cod1HealthItemIndex(item);"),
 (" if(!model||index<=0||!item->classname||",
  ''' if(!model||!*model||strlen(model)>=sizeof(h->modelText)||index<=0||!item->classname||
    !e->classname||strlen(e->classname)>=sizeof(h->classText)||'''),
 ("(e->targetname&&(r->kind!=8||!*e->targetname",
  "(e->targetname&&(!*e->targetname"),
 (" if(e->targetname){h->name=",
  ''' memcpy(h->classText,e->classname,strlen(e->classname)+1);memcpy(h->modelText,model,strlen(model)+1);
 if(e->targetname){h->name='''),
 ("if((r->kind==8&&level.time<h->due)||memcmp(e,&expected",
  "if(level.time<h->due||memcmp(e,&expected"))
edit('src/game/g_cod1_health_fence.inc',
 ("/* Static GAME item rows 67..69. Only the validated map owner reaches",
  "/* Dynamic rows and static GAME rows 67..69. Only a validated owner reaches"),
 ("static void Cod1HealthBounds(gentity_t*e){",
  '''static void Cod1HealthBounds(gentity_t*e,const gitem_t*item){
 if(item->giType==IT_WEAPON){VectorSet(e->r.mins,-1,-1,-1);VectorSet(e->r.maxs,1,1,1);return;}'''),
 ("C1DS_Surface(e->s.angles,tr.plane.normal,0,angle)",
  "C1DS_Surface(e->s.angles,tr.plane.normal,e->item->giType==IT_WEAPON,angle)"))
edit('src/game/g_items.c',
 ("int mapHealth=0;",
  "int nativeMapItem=0;"),
 ('''mapHealth=healthOwned&&ent->item->giType==IT_HEALTH;
    if(mapHealth){
        Cod1HealthBounds(ent);''',
  '''nativeMapItem=healthOwned;
    if(nativeMapItem){
        Cod1HealthBounds(ent,ent->item);'''),
 ("        if(mapHealth){",
  "        if(nativeMapItem){"),
 ("a native map health item at 1C080.",
  "a registered native map item at 1C080."),
 ("ent->targetname && !mapHealth",
  "ent->targetname && !nativeMapItem"),
 ("if(healthOwned&&item->giType==IT_HEALTH)Cod1HealthBounds(ent);",
  "if(healthOwned)Cod1HealthBounds(ent,item);"))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==5,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
