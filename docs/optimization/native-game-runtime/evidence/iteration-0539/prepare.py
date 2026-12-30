from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0539')
prev=w.parent/'iteration-0537'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0537/BUILD_INPUTS.json').read_bytes())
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
diag=json.loads(prior(538,'source.json'))
assert diag['before']==b['source']['after']==aggregate(before)
assert diag['after']['sha256']=='f96ec85d4a07bc0a93caa4f04f1d3513e8c7483727ea2dd8ec72cf0fadf3879d'
assert len(diag['changes'])==4 and not any(k in diag['changes'] for k in ['src/game/g_items.c','src/game/g_cod1_health_fence.inc','src/game/g_cod1_health_mask.inc','src/game/g_cod1_path_entity_host.h'])
edit('src/game/g_cod1_path_entity_host.h',
 ("int G_Cod1PathHealthFinishStart(",
  '''int G_Cod1PathHealthDataCurrent(const GscEntityRef*);
int G_Cod1PathHealthFinishStart('''))
edit('src/game/g_cod1_health_mask.inc',
 ("int phase,modelIndex,itemIndex,due;",
  '''int phase,modelIndex,itemIndex,due;
 const char*name;char nameText[128];'''),
 ("static int Cod1HealthItemIndex(",
  '''/* 1C5A0/1C080 leave the script name untouched. Keep both identity and
 * bytes across registration, delayed dispatch and engine reentry. */
int G_Cod1PathHealthDataCurrent(const GscEntityRef*ref){
 const C1HealthMask*h;const C1PathEntityRecord*r;const gentity_t*e;const char*model;
 if(!G_Cod1EntitySameAllocation(ref))return 0;
 r=cod1PathEntities+ref->slot;h=cod1HealthMasks+ref->slot;e=g_entities+ref->slot;
 if(r->entity.epoch!=ref->epoch||r->entity.generation!=ref->generation)return 0;
 if(r->kind!=8)return r->kind==9;
 if(h->phase<1||h->phase>4||e->targetname!=h->name||
    (e->targetname&&strcmp(e->targetname,h->nameText))||
    e->item!=bg_itemlist+h->itemIndex||memcmp(e->item,&h->item,sizeof(h->item))||
    e->item->giType!=IT_HEALTH||!e->classname||!e->item->classname||
    strcmp(e->item->classname,e->classname))return 0;
 model=Cod1HealthModel(e->classname);
 return model&&e->model&&!strcmp(model,e->model);
}
static int Cod1HealthItemIndex('''),
 ("if(cod1HealthReadBusy||!G_Cod1EntitySameAllocation(ref))",
  "if(cod1HealthReadBusy||!G_Cod1PathHealthDataCurrent(ref))"),
 ("return G_Cod1EntitySameAllocation(ref)&&r->entity.epoch",
  "return G_Cod1PathHealthDataCurrent(ref)&&r->entity.epoch"),
 ("||e->targetname||e->team",
  '''||
    (e->targetname&&(r->kind!=8||!*e->targetname||strlen(e->targetname)>=sizeof(h->nameText)))||e->team'''),
 (" r->nativeContents=0x407c0108u;",
  ''' if(e->targetname){h->name=e->targetname;memcpy(h->nameText,h->name,strlen(h->name)+1);}
 r->nativeContents=0x407c0108u;'''),
 ("if(memcmp(e,&expected,sizeof(expected))||memcmp(e->item",
  "if((r->kind==8&&level.time<h->due)||memcmp(e,&expected,sizeof(expected))||memcmp(e->item"))
edit('src/game/g_cod1_health_fence.inc',
 ("#define C1_HEALTH_BEFORE do",
  '''#include "bg_cod1_drop_surface.h"
/* Static GAME item rows 67..69. Only the validated map owner reaches
 * this call. The native capsule is independent of the legacy item radius. */
static void Cod1HealthBounds(gentity_t*e){
 VectorSet(e->r.mins,-1,-1,0);VectorSet(e->r.maxs,1,1,2);
}
static int Cod1HealthFloor(gentity_t*e,const GscEntityRef*ref,trace_t*out){
 int i,attempt,status,now=level.time;cod1SpatialTraceQuery_t q,sent;
 gentity_t before=*e;trace_t tr;
 memset(&q,0,sizeof(q));q.version=COD1_SPATIAL_VERSION;q.bytes=sizeof(q);
 q.contentsMask=0x411u;q.passEntity[0]=(int)ref->slot;q.passEntity[1]=ENTITYNUM_NONE;
 VectorCopy(e->r.mins,q.mins);VectorCopy(e->r.maxs,q.maxs);
 VectorCopy(e->s.origin,q.start);VectorCopy(q.start,q.end);q.end[2]-=4096.0f;
 for(i=0;i<3;i++)if(!isfinite(q.start[i])||!isfinite(q.end[i])||!isfinite(e->s.angles[i]))return 0;
 for(attempt=0;attempt<2;attempt++){
  if(attempt)q.start[2]-=15.0f; /* 1C080 retries against the same end. */
  sent=q;memset(&tr,0,sizeof(tr));
  status=trap_Cod1SpatialCapsuleTrace(&q,&tr);
  if(status!=COD1_SPATIAL_OK||memcmp(&sent,&q,sizeof(q))||level.time!=now||
     !G_Cod1PathHealthDataCurrent(ref)||memcmp(e,&before,sizeof(before)))return 0;
  if(!tr.startsolid)break;
 }
 if(!tr.startsolid){
  if(tr.allsolid||!isfinite(tr.fraction)||tr.fraction<0||tr.fraction>1||
     tr.entityNum<0||tr.entityNum>ENTITYNUM_NONE)return 0;
  for(i=0;i<3;i++)if(!isfinite(tr.endpos[i]))return 0;
  if(tr.fraction<1.0f){
   vec3_t angle;
   if(!C1DS_Surface(e->s.angles,tr.plane.normal,0,angle))return 0;
   G_SetAngle(e,angle);
  }
 }
 *out=tr;return 1;
}
#define C1_HEALTH_BEFORE do'''),
 ("!G_Cod1EntitySameAllocation(&healthRef)",
  "!G_Cod1PathHealthDataCurrent(&healthRef)"),
 ("if(!G_Cod1EntitySameAllocation(ref))return 0;current=*e;",
  "if(!G_Cod1PathHealthDataCurrent(ref))return 0;current=*e;"))
edit('src/game/g_items.c',
 ('''	vec3_t maxs;

#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    GscEntityRef healthRef;''',
  '''	vec3_t maxs;
    int mapHealth=0;

#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
    GscEntityRef healthRef;'''),
 ('''    if(healthOwned<0)return;
#endif

	if ( ent->spawnflags & 1 ) { // suspended''',
  '''    if(healthOwned<0)return;
    mapHealth=healthOwned&&ent->item->giType==IT_HEALTH;
    if(mapHealth){
        Cod1HealthBounds(ent);
    }else
#endif
	if ( ent->spawnflags & 1 ) { // suspended'''),
 ('''		VectorSet( dest, ent->s.origin[0], ent->s.origin[1], ent->s.origin[2] - 4096 );
		C1_HEALTH_BEFORE;''',
  '''#if defined(COD1_GSC_TEST_WIP) && COD1_GSC_TEST_WIP
        if(mapHealth){
            if(!Cod1HealthFloor(ent,&healthRef,&tr))return;
        }else
#endif
        {
		VectorSet( dest, ent->s.origin[0], ent->s.origin[1], ent->s.origin[2] - 4096 );
		C1_HEALTH_BEFORE;'''),
 ('''        C1_HEALTH_AFTER;
		}

		if ( tr.startsolid ) {''',
  '''        C1_HEALTH_AFTER;
		}
        }

		if ( tr.startsolid ) {'''),
 ('''// team slaves and targeted items aren\'t present at start
	if ( ( ent->flags & FL_TEAMSLAVE ) || ent->targetname ) {''',
  '''// A script name does not hide a native map health item at 1C080.
	if ( ( ent->flags & FL_TEAMSLAVE ) || ( ent->targetname && !mapHealth ) ) {'''),
 ("    int healthOwned=G_Cod1PathHealthStart(ent,item,&healthRef);",
  '''    int healthOwned=G_Cod1PathHealthStart(ent,item,&healthRef);
    if(healthOwned&&item->giType==IT_HEALTH)Cod1HealthBounds(ent);'''))
revision_headers=json.loads(prior(520,'BUILD_INPUTS.json'))['source']['revision_headers']
for k,vv in revision_headers.items():assert pin((root/k).read_bytes())==vv==pin((root/'src/game/q_shared.h').read_bytes())
after=scan(root)
changes={k:v for k,v in after.items() if before.get(k)!=v}
assert len(after)==1939 and len(changes)==4,len(changes)
changes=dict(sorted(changes.items()))
for name in ['tools/windows-x86.json','tools/windows-headers.json']:
    assert pin((root/name).read_bytes())==json.loads(prior(496,'BUILD_INPUTS.json'))['inputs'][name]
put(w/'source.json',(json.dumps(dict(before=b['source']['after'],after=aggregate(after),changes=changes,revision_headers=revision_headers),indent=2)+'\n').encode())
print(aggregate(after))
