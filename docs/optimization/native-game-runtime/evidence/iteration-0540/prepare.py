from pathlib import Path
import shutil,json,hashlib
w=Path('build/native-game-runtime/iteration-0540')
prev=w.parent/'iteration-0539'
root=w/'candidate-src'
base=prev/'candidate-src'
d=Path('docs/optimization/native-game-runtime/evidence')
b=json.loads((d/'iteration-0539/BUILD_INPUTS.json').read_bytes())
assert b['experiment']=='E0541' and b['source']['after']['sha256']=='451ee0aeb6b265dfb0d277789973e64ed35fdf2639dc05a5e89549362b88108b'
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
edit('src/game/g_cod1_path_entity_host.h',
 ("void G_Cod1PathTriggerMultipleBorn(",
  '''uint32_t G_Cod1TriggerMultipleContents(int);
int G_Cod1PathTriggerMultipleCurrent(const GscEntityRef *);
void G_Cod1PathTriggerMultipleBorn('''))
edit('src/game/g_cod1_path_entity_registry.inc',
 ("entityShared_t shape;int model,type,spawnflags,takedamage;",
  '''entityShared_t shape;int model,type,spawnflags,takedamage;
 float multipleWait,multipleRandom;'''),
 (" r->birth=r->kind?2:4;",
  ''' if(r->kind==2){
  r->spawnflags=ent->spawnflags;
  if(ent->model&&strlen(ent->model)<sizeof(r->modelName))memcpy(r->modelName,ent->model,strlen(ent->model)+1);
 }
 r->birth=r->kind?2:4;'''),
 ('''void G_Cod1PathTriggerMultipleBorn(gentity_t*ent,const GscEntityRef*ref){
 C1PathEntityRecord*r=Cod1PathEntityPending(ent,ref,2);
 if(!r||!ent->classname||strcmp(ent->classname,"trigger_multiple")||ent->spawnflags||
    !ent->r.bmodel||ent->s.modelindex<=0||ent->s.eType!=ET_INVISIBLE||
    ent->r.contents!=CONTENTS_TRIGGER)return;
 /* Native43A60/43890/43910 keep allocation flags134, set contents40000000
  * for this exact flags-zero branch. Trigger-use/lookat are not admitted. */
 r->flags=0;r->present=1;r->birth=3;
}
''',
  '''/* Freeze only construction data. A real triggerOff/On may relink the same
 * brush at another origin, but may not exchange its model or channel mask. */
static int Cod1MultipleBound(const C1PathEntityRecord*r,const gentity_t*e){
 return !e->client&&e->classname&&!strcmp(e->classname,"trigger_multiple")&&
  e->s.eType==ET_INVISIBLE&&(e->r.svFlags&SVF_NOCLIENT)&&e->r.bmodel&&e->r.linked&&
  e->model&&!strcmp(e->model,r->modelName)&&e->s.modelindex==r->model&&r->model>0&&
  e->spawnflags==r->spawnflags&&(unsigned)e->spawnflags<=31u&&
  e->wait==r->multipleWait&&e->random==r->multipleRandom&&
  r->nativeContents==G_Cod1TriggerMultipleContents(e->spawnflags)&&
  (uint32_t)e->r.contents==r->nativeContents&&
  !memcmp(e->r.mins,r->shape.mins,sizeof(e->r.mins))&&!memcmp(e->r.maxs,r->shape.maxs,sizeof(e->r.maxs))&&
  !e->use&&((e->spawnflags&8)?!e->touch:e->touch==G_Cod1TriggerMultipleTouch);
}
int G_Cod1PathTriggerMultipleCurrent(const GscEntityRef*ref){
 C1PathEntityRecord*r;
 if(!G_Cod1EntitySameAllocation(ref))return 0;r=cod1PathEntities+ref->slot;
 return r->present&&r->birth==3&&r->kind==2&&!r->flags&&
  r->entity.epoch==ref->epoch&&r->entity.generation==ref->generation&&r->entity.slot==ref->slot&&
  Cod1MultipleBound(r,g_entities+ref->slot);
}
void G_Cod1PathTriggerMultipleBorn(gentity_t*ent,const GscEntityRef*ref){
 C1PathEntityRecord*r=Cod1PathEntityPending(ent,ref,2);
 if(!r||!r->zeroAngles||!r->modelName[0])return;
 r->nativeContents=G_Cod1TriggerMultipleContents(r->spawnflags);
 r->shape=ent->r;r->model=ent->s.modelindex;
 r->multipleWait=ent->wait;r->multipleRandom=ent->random;
 if(!Cod1MultipleBound(r,ent))return;
 /* 43A60 never alters the path bits of the original BSP allocation. */
 r->flags=0;r->present=1;r->birth=3;
}
'''),
 (" if(r->kind==6&&!G_Cod1SpawnPointCurrent",
  ''' if(r->kind==2&&!G_Cod1PathTriggerMultipleCurrent(&ref))return 0;
 if(r->kind==6&&!G_Cod1SpawnPointCurrent'''),
 ("else if(r->kind==2){if(e->r.contents!=CONTENTS_TRIGGER||!e->r.bmodel||e->spawnflags)return 0;}",
  "else if(r->kind==2){if((uint32_t)e->r.contents!=r->nativeContents)return 0;}"))
edit('src/game/g_spawn.c',
 ("e->touch==G_Cod1TriggerMultipleTouch && !e->use && !e->spawnflags;",
  '''e->touch==G_Cod1TriggerMultipleTouch && !e->use && !(e->spawnflags&8) &&
        G_Cod1PathTriggerMultipleCurrent(ref);'''))
edit('src/game/g_trigger.c',
 ("#include <limits.h>",
  '''#include <limits.h>
#include <math.h>'''),
 ("Only explicit inline models and flags zero are admitted. The model count",
  "USE retains flags zero. TOUCH uses the native channel mask. The model count"),
 ("static void G_Cod1SpawnEventTrigger(",
  '''/* 43A60 -> 43890 -> 43910, after the inline model has been bound.
 * Bit 3 removes the player channel. Bits 0..2 and 4 are independent.
 * A zero mask is possible and still denotes a linked brush. */
uint32_t G_Cod1TriggerMultipleContents(int f){
 return ((f&8)?0u:0x40000000u)|((uint32_t)(f&7)<<18)|((f&16)?8u:0u);
}
typedef struct {gentity_t body;char model[MAX_QPATH];} C1MultipleInput;
static int Cod1MultipleCapture(C1MultipleInput*b,const gentity_t*e){
 size_t n;
 if(!e->model||!e->classname||strcmp(e->classname,"trigger_multiple")||
    e->client||e->r.linked||!VectorCompare(e->s.angles,vec3_origin))return 0;
 n=strlen(e->model);if(!n||n>=sizeof(b->model))return 0;
 b->body=*e;memcpy(b->model,e->model,n+1);return 1;
}
static int Cod1MultipleSame(const C1MultipleInput*b,const GscEntityRef*ref,
                            const gentity_t*e,int stage,int index){
 gentity_t now;int i;
 if(!G_Cod1EntitySameAllocation(ref)||e!=g_entities+ref->slot||
    !e->classname||strcmp(e->classname,"trigger_multiple")||
    !e->model||strcmp(e->model,b->model))return 0;
 now=*e;
 if(stage){
  /* SV_SetBrushModel binds the checked index, obtains CM bounds and calls
   * SV_LinkEntity. The final explicit link may change only link-owned data. */
  if(!e->r.bmodel||e->s.modelindex!=index)return 0;
  if(stage==1){
   for(i=0;i<3;i++)if(!isfinite(e->r.mins[i])||!isfinite(e->r.maxs[i])||e->r.mins[i]>e->r.maxs[i])return 0;
   now.s.modelindex=b->body.s.modelindex;now.r.bmodel=b->body.r.bmodel;
   VectorCopy(b->body.r.mins,now.r.mins);VectorCopy(b->body.r.maxs,now.r.maxs);
   if(now.r.contents!=CONTENTS_TRIGGER||now.r.svFlags!=SVF_NOCLIENT)return 0;
   now.r.contents=b->body.r.contents;now.r.svFlags=b->body.r.svFlags;
  }else if(!e->r.linked)return 0;
  now.s.solid=b->body.s.solid;now.r.linked=b->body.r.linked;now.r.linkcount=b->body.r.linkcount;
  VectorCopy(b->body.r.absmin,now.r.absmin);VectorCopy(b->body.r.absmax,now.r.absmax);
 }
 return !memcmp(&now,&b->body,sizeof(now));
}
static void G_Cod1SpawnEventTrigger('''),
 ('''	G_Cod1TriggerInert( ent );
	/* Native43910: flags24 means no-player + vehicle-only (contents8).
	 * Publish its real brush for vehicle overlap queries. Native touch/action
	 * dispatch remains a checked vehicle boundary, never the player callback. */
	if ( ent->spawnflags && (useBridge || ent->spawnflags != 24) ) {
		G_Cod1TriggerRejected( ent, ref, "unsupported spawnflags", useBridge );
		return;
	}
''',
  '''    C1MultipleInput input;int profile=0;
    G_Cod1TriggerInert(ent);
    if(!useBridge){
        if(!Cod1MultipleCapture(&input,ent)){G_Cod1TriggerRejected(ent,ref,"invalid multiple input",0);return;}
        if(ent->spawnflags&&ent->spawnflags!=24){
            profile=G_Cod1GscFeature47(C1CP47_F_MODE);
            if(!Cod1MultipleSame(&input,ref,ent,0,0))return;
        }
    }
    if((useBridge&&ent->spawnflags)||(!useBridge&&
       ((unsigned)ent->spawnflags>31u||(ent->spawnflags&&ent->spawnflags!=24&&(profile<40||profile>43))))){
        G_Cod1TriggerRejected(ent,ref,"unsupported spawnflags",useBridge);
        return;
    }
'''),
 ('''	if ( useBridge ) {
		ent->use = G_Cod1TriggerUse;
	} else {
		ent->touch = G_Cod1TriggerMultipleTouch;
	}
	InitTrigger( ent );
	if ( !G_Cod1EntitySameAllocation( ref ) ) {
		return;
	}
	if (!useBridge && ent->spawnflags == 24) {ent->r.contents=8;ent->touch=NULL;}
	trap_LinkEntity( ent );
	if ( !G_Cod1EntitySameAllocation( ref ) ) {
		return;
	}
	/* Separate bounded admission evidence; contacts themselves never log. */
	if ( !useBridge && !ent->use && ent->touch == G_Cod1TriggerMultipleTouch ) {
		G_Cod1PathTriggerMultipleBorn( ent, ref );
	}
''',
  '''    if(useBridge){
        ent->use=G_Cod1TriggerUse;
    }else{
        if(!Cod1MultipleSame(&input,ref,ent,0,index))return;
        G_SpawnFloat("wait","0.5",&ent->wait);
        G_SpawnFloat("random","0",&ent->random);
        if(!isfinite(ent->wait)||!isfinite(ent->random))return;
        if(ent->random>=ent->wait&&ent->wait>=0){
            ent->random=ent->wait-100.0f;
            input.body=*ent;G_Printf("trigger_multiple has random >= wait\\n");
            if(!Cod1MultipleSame(&input,ref,ent,0,index))return;
        }
        ent->touch=G_Cod1TriggerMultipleTouch;
        input.body=*ent;
    }
    InitTrigger(ent);
    if(!G_Cod1EntitySameAllocation(ref))return;
    if(!useBridge){
        if(!Cod1MultipleSame(&input,ref,ent,1,index))return;
        ent->r.contents=(int)G_Cod1TriggerMultipleContents(ent->spawnflags);
        /* Non-player channels never enter the player callback. Vehicle
         * dispatch retains its own checked overlap and action boundary. */
        if(ent->spawnflags&8)ent->touch=NULL;
        input.body=*ent;
    }
    trap_LinkEntity(ent);
    if(!G_Cod1EntitySameAllocation(ref))return;
    if(!useBridge){
        if(!Cod1MultipleSame(&input,ref,ent,2,index))return;
        G_Cod1PathTriggerMultipleBorn(ent,ref);
    }
'''),
 ("inline=%d flags=0\\n",
  "inline=%d flags=%d\\n"),
 ("ent->targetname : \"<NULL>\", ent->s.modelindex );",
  "ent->targetname : \"<NULL>\", ent->s.modelindex, ent->spawnflags );"),
 ("self->touch != G_Cod1TriggerMultipleTouch || self->spawnflags ||",
  '''self->touch != G_Cod1TriggerMultipleTouch || (self->spawnflags&8) ||
         !G_Cod1PathTriggerMultipleCurrent(&selfRef) ||'''),
 ('''		GscEntityRef ref;
		int selected;
		if ( !G_Cod1EntityCapture( ent, &ref ) ) {
			return;
		}
		selected = G_Cod1GscTestEntityEventsEnabled();
		if ( !G_Cod1EntitySameAllocation( &ref ) ) {
			return;
		}
		if ( selected ) {
''',
  '''		GscEntityRef ref;
		int selected;
        gentity_t dispatch;
		if ( !G_Cod1EntityCapture( ent, &ref ) ) {
			return;
		}
		dispatch=*ent;
        selected = G_Cod1GscTestEntityEventsEnabled();
		if ( !G_Cod1EntitySameAllocation( &ref ) || memcmp(ent,&dispatch,sizeof(dispatch)) ) {
			return;
		}
		if ( selected ) {
'''))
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
