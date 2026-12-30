#!/usr/bin/env python3
"""Check campaign weapon drops from the actor's current hand to SP pickup.

Requires the installed SP data via --main or --manifest. No game, saved profile,
diagnostic log or original executable is used. Asset contents stay in memory.
The hand position, world trace, model services, render calls, GSC and entity
lease services are controlled test boundaries. The drop body, pickup ownership,
model configstring checks and retirement use GAME code. No animation sampling or visual claim.
"""
import argparse
from collections import Counter
from pathlib import Path
import re
import struct
import subprocess
import tempfile
import zipfile

import run_campaign_weapon_pickup_test as game

def read(rel):
    root = Path(__file__).resolve().parents[2]
    override = root / "tools/source-revisions/campaign/src" / rel
    source = override if override.is_file() else root / "src" / rel
    return source.read_text(encoding="utf-8")


def data(args):
    archives=list(game.registry.archive_paths(args))
    files={}
    assets=set()
    scripts={}
    for path in archives:
        with zipfile.ZipFile(path) as pak:
            for info in pak.infolist():
                key=info.filename.lower().replace("\\","/")
                if info.is_dir():
                    continue
                assets.add(key)
                if re.fullmatch("weapons/sp/[^/]+",key):
                    if not 0<info.file_size<8202:
                        raise ValueError(key)
                    files[key[11:]]=pak.read(info)
                elif re.fullmatch("(?:aitype/[^/]+|maps/[^/]+|animscripts/weaponlist)[.]gsc",key):
                    raw=pak.read(info).decode("latin1")
                    scripts[key]=re.sub(r"//[^\r\n]*","",re.sub(r"/\*.*?\*/","",raw,flags=re.S))
    profiles={}
    for k,s in scripts.items():
        if not k.startswith("aitype/"):
            continue
        row={}
        for name in ("weapon","secondaryweapon","grenadeweapon"):
            v=re.findall(r'(?im)^\s*self[.]'+name+r'\s*=\s*"([^"]*)"',s)
            if len(v)!=1:
                raise ValueError((k,name))
            row[name]=v[0].lower()
        profiles[k[7:-4]]=row
    names,lookup=game.campaign_index(archives)
    types=Counter()
    for name in names:
        for _,fields in game.entity_rows(lookup,name):
            kind=fields.get(b"classname",b"").lower()
            if kind.startswith(b"actor_"):
                types[kind[6:].decode("ascii")]+=1
    used=Counter()
    for actor,n in types.items():
        used[profiles[actor]["weapon"]]+=n
    active={v for p in profiles.values() for v in p.values() if v}
    scripted={w.lower() for k,s in scripts.items() if k.startswith("maps/")
              for w in re.findall(r'(?i)[.]weapon\s*=\s*"([^"]+)"',s) if w.lower()!="none"}
    ai=active|scripted
    clips={w.lower():int(size) for w,size in re.findall(
        r'(?i)[.]aiweapon\s*\[\s*"([^"]+)"\s*\]\s*\[\s*"clipsize"\s*\]\s*=\s*(\d+)',
        scripts["animscripts/weaponlist.gsc"])}
    carry=[]
    different=[]
    for w,raw in sorted(files.items()):
        f=raw.decode("latin1").split("\\")[1:]
        values=dict(zip(f[::2],f[1::2]))
        if not ("gunModel" in values and "handModel" in values):
            continue
        for key in ("worldModel","hudIcon","ammoIcon"):
            path=values.get(key,"").lower()
            if path and path not in assets:
                # CoD shader lookup probes a DDS carrying the same stem.
                if key=="worldModel" or path.rsplit(".",1)[0]+".dds" not in assets:
                    raise ValueError((w,key,path))
        if w in clips and int(values["clipSize"])!=clips[w]:
            different.append(w)
        carry.append(w)
    if not profiles or not types or not used or not clips:
        raise ValueError("Missing campaign weapon roster")
    if not ai.issubset(carry) or len(files)!=48 or len(carry)!=33:
        raise ValueError(("SP inventory",sorted(ai-set(carry)),len(files),len(carry)))
    print("maps=%d rows=%d types=%d profiles=%d primary=%d ai=%d carry=%d separate_clip_limits=%d"%
          (len(names),sum(used.values()),len(types),len(profiles),len(used),len(ai),len(carry),len(different)),flush=True)
    pack=game.pack
    return (struct.pack("<I",len(files))+
            b"".join(pack(w.encode("ascii"))+pack(v) for w,v in sorted(files.items()))+
            struct.pack("<I",len(carry))+b"".join(pack(w.encode("ascii")) for w in carry))


def line(source,start):
    return next(s for s in source.splitlines() if s.startswith(start))


def server():
    f=game.health.function
    source=game.health.source
    items=source("g_items.c")
    weapon=source("g_weapon.c")
    drop=source("gsc_host/g_cod1_dropped_item.inc")
    actor=source("gsc_host/g_cod1_actor_drop_factory.inc")
    base=game.fixture().split("static void load(void)")[0]
    base=base.replace('#include "g_local.h"','#include "g_local.h"\n#include "g_cod1_dropped_item.h"')
    # The placed-item fixture bypasses the drop lifecycle. Restore the real
    # callbacks here, including identity checks before and after the log trap.
    base,n=re.subn(r"(?m)^#define G_Cod1DroppedItemPickup\w+\(\.\.\.\) [^\n]+\n","",base)
    if n!=6 or base.count("#define G_LogPrintf(...) ((void)0)")!=1:
        raise ValueError("unexpected placed-item callback boundary")
    base=base.replace("#define G_LogPrintf(...) ((void)0)",PICKUP_LOG)
    return "\n".join((
        base,
        PRE,
        f(weapon,"void AddLean("),f(weapon,"void CalcMuzzlePointForActivate("),
        items[items.index("static int G_Cod1PickupFiniteBounds("):items.index("\n#endif",items.index("static int G_Cod1PickupSameBounds("))],
        f(items,"static gentity_t *G_Cod1AimedPickupItem("),
        line(drop,"typedef struct {GscEntityRef ref;c1dfState state;"),
        line(drop,"static struct {uint64_t epoch,key,serial;"),
        SUPPORT,
        line(drop,"typedef struct {const cod1DropPublication_t *native,*adjacent;}"),
        f(drop,"static void DropOwnRegistry("),
        f(drop,"static int DropWorldModel("),
        line(drop,"static int DropPortId("),
        line(drop,"static int DropKind("),
        line(drop,"static void DropApply("),
        "static int queueLookups;",
        "static int measuredRoot(int wp){++queueLookups;return CW_WeaponRoot(wp);}",
        drop[drop.index("/* A coverage scan has"):drop.index("static int DropBody(")].replace(
            "CW_WeaponRoot(", "measuredRoot("),
        line(drop,"static int DropBody("),
        f(actor,"static void DropActorReadEnd("),
        f(drop,"static int DropReadModel("),
        f(drop,"static int DropModelCurrent("),
        drop[drop.index("/* An inventory swap stays"):drop.index("static int cod1DropsStopping;")],
        f(actor,"static int DropActorQueueCovered("),
        drop[drop.index("static int DropUnownedPickup("):drop.index('#include "g_cod1_actor_drop_factory.inc"')],
        actor[actor.index("static int DropActorFinalize("):actor.index("/* DropWeapon reads")],
        FRAME,
        TEST.replace("@RESOLVE@",drop[drop.index("def=CW_Get(q.cwIndex);if(!def)goto done;"):
                                     drop.index("staged.itemIndex=item;")]),
    ))


def client():
    f=game.health.function
    prompt=read("cgame/cg_cod1_prompts.h")
    hud=read("cgame/cg_cod1_hud.h")
    ent=read("cgame/cg_ents.c")
    wp=read("cgame/cg_weapons.c")
    return "\n".join((
        CLIENT,
        wp[wp.index("void CG_RegisterItemVisuals( int itemNum ) {"):
           wp.index("if ( cgs.cod1MapEntities && item->giType == IT_HEALTH )")]+"abort();}",
        f(ent,"static void CG_Cod1WeaponItem("),
        f(read("cgame/cg_draw.c"),"void CG_CheckForCursorHints( void ) {"),
        f(hud,"static const char *CodHud_WeaponPart("),
        prompt[prompt.index("#define COD1_PROMPT_STATUS_X"):prompt.index("/* Also used by")],
        prompt[prompt.index("static float CG_Cod1HintFade("):prompt.index("static const char *CG_Cod1NormalNoticeLocalize(")],
        prompt[prompt.index("static const char *CG_Cod1PromptUseKey("):prompt.index("#endif /* CG_COD1_PROMPTS_H")],
        CLIENT_TEST,
    ))


PRE=r"""
#include "bg_cod1_lean.h"
#include "bg_cod1_ammo_registry.h"
#include "bg_cod1_drop_place.h"
#include "bg_cod1_drop_throw.h"
#define G_Cod1UseSelectionReject() abort()
static int blocked;
int trap_EntitiesInBox(const vec3_t mins,const vec3_t maxs,int *out,int n){
    CHECK(n>0);*out=SLOT;return 1;
}
void trap_Trace(trace_t *tr,const vec3_t start,const vec3_t mins,const vec3_t maxs,const vec3_t end,int skip,int mask){
    CHECK(skip==0 && mask==(CONTENTS_SOLID|CONTENTS_BODY|CONTENTS_CORPSE));
    memset(tr,0,sizeof(*tr));
    tr->entityNum=blocked?ENTITYNUM_WORLD:ENTITYNUM_NONE;
    tr->fraction=blocked?.5f:1;
    VectorCopy(end,tr->endpos);
}
static struct {char name[64],text[CW_TEXT_SIZE];int n;} files[CW_MAX_DEFS];
static int fileCount;
static int current(void *u){return 1;}
static int list(void *u,char *out,int size){
    int i,offset=0;
    for(i=0;i<fileCount;i++){
        int n=(int)strlen(files[i].name)+1;
        CHECK(n<size-offset);
        memcpy(out+offset,files[i].name,n);offset+=n;
    }
    return fileCount;
}
static int readDef(void *u,const char *path,char *out,int size){
    int i;
    CHECK(!strncmp(path,"weapons/sp/",11));
    for(i=0;i<fileCount;i++)if(!Q_stricmp(path+11,files[i].name)){
        CHECK(files[i].n<=size);memcpy(out,files[i].text,files[i].n);return files[i].n;
    }
    return -1;
}
static void nameField(char *out){
    int n=word();CHECK(n<64 && fread(out,1,n,stdin)==n);out[n]='\0';
}
static void load(void){
    cwTableHost_t bank={NULL,current,list,readDef};
    int i,n;
    _setmode(_fileno(stdin),_O_BINARY);
    fileCount=word();CHECK(fileCount==48 && fileCount<=CW_MAX_DEFS);
    for(i=0;i<fileCount;i++){
        nameField(files[i].name);n=word();
        CHECK(n<CW_TEXT_SIZE && fread(files[i].text,1,n,stdin)==n);files[i].n=n;
    }
    CHECK(CW_LoadOriginalTable(&bank)==fileCount);
}
"""

PICKUP_LOG=r"""
static int checkedLogs,stalePlayer,rejected,recycled,retired;
static void pickupLog(const char *format,int client,const char *name){
    gentity_t *e=g_entities+SLOT;
    CHECK(!strcmp(format,"Item: %i %s\n") && client==0 && e->inuse);
    CHECK(name && e->classname && !strcmp(name,e->classname));
    ++checkedLogs;
    if(stalePlayer)++g_clients[0].ps.persistant[PERS_SPAWN_COUNT];
}
#define G_LogPrintf pickupLog
"""

SUPPORT=r"""
#include "gsc_host/g_cod1_drop_registration.h"
static cod1AmmoRegistryReceipt_t cod1DropTable;
static struct {
    int registered;gentity_t before;
    uint64_t epoch,key,serial;
    cod1DropPublication_t owner;
    const cod1DropPublication_t *publication;
} cod1DropCall;
static struct {
    int cwIndex;GscEntityRef item;
    struct {int allow,approved,count,items;uint64_t registry;} read;
} cod1ActorDrop;
static const char *path;
int trap_Cod1ModelPrecache(const cod1ModelPrecache_t *request){
    CHECK(!Q_stricmp(request->name,path));return 1;
}
int trap_Cod1ModelResourceReference(const cod1ModelResourceReference_t *request,cod1ModelResourceReference_t *out){
    CHECK(!Q_stricmp(request->name,path));*out=*request;out->scene=1;return 1;
}
static int modelSlot(const char *requested,const char **received){
    CHECK(!Q_stricmp(requested,path));*received=requested;return 85;
}
#define G_Cod1ScriptModelResolve modelSlot
#define DropActorFence(...) 1
#define DropFence(...) 1
#define DropFenceRead(prior,covered) ((prior)==NULL && (covered)==NULL && DropFence(NULL))
#define DropBuffers(...) 1
#define DropActorBusy() 0
#define ExchangeBody(...) (abort(),0)
#define DropQuarantine(...) abort()
#define DropBegin(...) 1
#define DropEnd() ((void)0)
static int wrongModel;
static void dropConfig(int index,char *out,int size){
    CHECK(index==CS_MODELS+85 && size>=MAX_QPATH);
    Q_strncpyz(out,wrongModel?"xmodel/changed":path,size);
}
#define trap_GetConfigstring dropConfig
#define LiveItemRefEqual(a,b) (!memcmp((a),(b),sizeof(GscEntityRef)))
"""

FRAME=r"""
static gentity_t *p0=g_entities,*dropped=g_entities+SLOT;
static C1DroppedRow *row;
static int randomValues[3],used;
static int draw(void *u,int *result){CHECK(used<3);*result=randomValues[used++];return 1;}
static int linkState(void *u,const c1dfState *s){
    int i;DropApply(row,s);
    for(i=0;i<3;i++){
        dropped->r.absmin[i]=s->origin[i]-2;
        dropped->r.absmax[i]=s->origin[i]+2;
    }
    return 1;
}
static int think(void *u,c1dfState *s){return 1;}
static int space(void *u,const float *p,int ignore,unsigned mask,int *contents){*contents=0;return 1;}
static int floorTrace(void *u,int capsule,const float *start,const float *mins,const float *maxs,
                      const float *end,int skip,unsigned mask,c1dfTrace *tr){
    int i;
    CHECK(capsule && mins[2]==-1 && maxs[2]==1 && skip==2047 && mask==C1DM_TRACE_MASK);
    memset(tr,0,sizeof(*tr));
    tr->ground=2047;tr->fraction=1;
    VectorCopy(end,tr->end);
    if(end[2]<1){
        tr->fraction=(start[2]-1)/(start[2]-end[2]);
        tr->normal[2]=1;tr->ground=2046;
        for(i=0;i<3;i++)tr->end[i]=start[i]+(end[i]-start[i])*tr->fraction;
    }
    return 1;
}
static void place(void){
    int i;
    const c1dfServices services={NULL,current,floorTrace,linkState,think,space,NULL,draw};
    c1dfState state=row->state;
    used=0;randomValues[0]=16384;
    for(i=0;state.kind && i<35;i++){
        level.time+=50;CHECK(C1DF_Run(&state,level.time,level.time-50,&services));
    }
    CHECK(i>2 && used==1 && state.kind==0 && state.angularKind==0);
    CHECK(dropped->s.pos.trType==TR_STATIONARY && dropped->s.apos.trType==TR_STATIONARY);
    CHECK(dropped->s.groundEntityNum==ENTITYNUM_WORLD);
    CHECK(fabs(dropped->s.origin[2]-1.75f)<.001f);
    CHECK(fabs(dropped->s.angles[0])<.001f && fabs(dropped->s.angles[1]-45)<.001f && fabs(dropped->s.angles[2]-90)<.001f);
}
static void geometry(float distance,float yaw){
    const float *position=dropped->s.origin;
    VectorCopy(position,p0->s.pos.trBase);
    p0->s.pos.trBase[0]-=distance;
    p0->s.pos.trBase[2]-=36;
    VectorSet(p0->client->ps.viewangles,0,yaw,0);
}
static gentity_t *candidate(void){return G_Cod1AimedPickupItem(p0,0,NULL);}
void show(const entityState_t *es,int wp);
void prompt(const entityState_t *es,const playerState_t *ps,int wp);
"""


TEST=r"""
static int received,ammoCases,full,clipCases,resolved,aliases,swapHints;
static void checkDistribution(const cwDef_t *d,int a,int b,c1daPlan *p){
    int lo=(int)CW_Number(d,"dropAmmoMin"),hi=(int)CW_Number(d,"dropAmmoMax");
    int size=(int)CW_Number(d,"clipSize");
    used=0;randomValues[0]=a;randomValues[1]=b;
    CHECK(C1DA_Plan(lo,hi,size,draw,NULL,p));
    if(lo>0 && hi>lo){
        int total=lo+a%(hi-lo),clip=b%size;
        if(clip>total)clip=total;
        CHECK(p->clip==(clip?clip:-1) && p->reserve==(clip==total?-1:total-clip));
    }
}
/* Duplicate one live moving row into separated slots. The middle slot
 * keeps a different real weapon after the first weapon has been tested. */
static void queueRows(const C1DroppedRow *row){
    static C1DroppedRow previous;
    static gentity_t old;
    const unsigned ids[]={SLOT+2,SLOT+35,SLOT+63};
    int j,expected=previous.ref.epoch&&previous.wp!=row->wp?2:1;
    int count=level.num_entities;
    GscEntityRef keep[32];
    CHECK(count==SLOT+1);
    level.num_entities=ids[2]+1;
    memcpy(keep,cod1Drops.queue,sizeof(keep));
    cod1Drops.queue[0]=row->ref;
    for(j=0;j<3;j++){
        unsigned i=ids[j];
        int alt=j==1&&previous.ref.epoch;
        gentity_t *e=g_entities+i;
        C1DroppedRow *copy=cod1Drops.rows+i;
        CHECK(!e->inuse&&!copy->ref.epoch);
        *copy=alt?previous:*row;*e=alt?old:*dropped;
        e->s.number=i;e->classname=copy->classname;copy->state.number=i;
        ++cod1EntityGeneration[i];
        CHECK(G_Cod1EntityCapture(e,&copy->ref));
        cod1Drops.queue[j+1]=copy->ref;
        CHECK(DropBody(copy));
    }
    int covered=0;
    queueLookups=0;
    CHECK(DropActorQueueCovered(&covered)&&covered&&queueLookups==expected);
    CHECK(DropActorQueueCovered(NULL)&&queueLookups==expected*2);
    /* Standalone reads do not inherit anything from a completed scan. */
    CHECK(DropBody(row)&&DropBody(row)&&queueLookups==expected*2+2);
    for(j=0;j<3;j++){
        unsigned i=ids[j];
        gentity_t *e=g_entities+i;
        C1DroppedRow *copy=cod1Drops.rows+i;
        int wp=copy->wp,index=copy->cwIndex,other=CW_Find(wp==WP_BAR?"thompson":"bar");
        unsigned hash=copy->definitionHash;
        CHECK(other>=0&&CW_FamilyRoot(other)!=CW_FamilyRoot(index));
        ++cod1EntityGeneration[i];CHECK(!DropActorQueueCovered(NULL));--cod1EntityGeneration[i];
        ++copy->definitionHash;CHECK(!DropActorQueueCovered(NULL));copy->definitionHash=hash;
        copy->cwIndex=other;copy->definitionHash=CW_Get(other)->hash;
        CHECK(!DropActorQueueCovered(NULL));copy->definitionHash=hash;copy->cwIndex=index;
        copy->wp=-1;CHECK(!DropActorQueueCovered(NULL));
        copy->wp=WP_NUM_WEAPONS+wp;CHECK(!DropActorQueueCovered(NULL));copy->wp=wp;
        copy->broken=1;CHECK(!DropActorQueueCovered(NULL));copy->broken=0;
        ++e->cod1DropClip;CHECK(!DropActorQueueCovered(NULL));--e->cod1DropClip;
        ++e->s.pos.trTime;CHECK(!DropActorQueueCovered(NULL));--e->s.pos.trTime;
        ((unsigned char*)&e->s.apos.trBase)[0]^=1;CHECK(!DropActorQueueCovered(NULL));
        ((unsigned char*)&e->s.apos.trBase)[0]^=1;
        CHECK(DropActorQueueCovered(NULL));
    }
    /* An unregistered item between two valid owners still invalidates
     * the scan, including when its slot has no entry in the queue. */
    gentity_t *extra=g_entities+SLOT+8;
    CHECK(!extra->inuse);*extra=*dropped;extra->s.number=SLOT+8;
    ++cod1EntityGeneration[SLOT+8];CHECK(!DropActorQueueCovered(&covered)&&!covered);
    {
        gitem_t foreign=*extra->item;
        foreign.giType=0;extra->item=&foreign;
        covered=1;CHECK(DropActorQueueCovered(&covered)&&!covered);
        extra->item=NULL;
    }
    memset(extra,0,sizeof(*extra));CHECK(DropActorQueueCovered(NULL));
    for(j=0;j<3;j++){
        memset(g_entities+ids[j],0,sizeof(gentity_t));
        memset(cod1Drops.rows+ids[j],0,sizeof(C1DroppedRow));
    }
    memcpy(cod1Drops.queue,keep,sizeof(keep));level.num_entities=count;
    previous=*row;old=*dropped;
}
static void checkItem(const char *weaponName,int owned,int a,int b,int pose){
    int i,wp=-1,item=-1,clip,stock,clipOnly,maxClip,maximum,loaded,spare,slot;
    const cwDef_t *def;
    playerState_t *ps;
    c1daPlan ammo={0};c1dtPlan flight={0};
    cod1DroppedItemRequest_t q={0};
    vec3_t owner={0,0,0},mins={-16,-16,0},maxs={16,16,72},center;
    level.maxclients=1;level.clients=g_clients;
    level.time=5000;level.num_entities=SLOT+1;level.spawning=0;
    cod1EntityEpoch=19;cod1EntityGeneration[SLOT]++;cod1EntityGeneration[0]=1;
    inCampaign=1;selected=0;cod1Drops.world=1;
    events=kind=uses=freed=relinked=reuse=ownedLifecycle=blocked=0;
    memset(dropped,0,sizeof(*dropped));dropped->s.number=SLOT;dropped->inuse=1;
    memset(p0,0,sizeof(*p0));memset(g_clients,0,sizeof(gclient_t));
    p0->inuse=qtrue;p0->client=g_clients;p0->health=100;
    p0->client->pers.autoActivate=PICKUP_TOUCH;
    ps=&p0->client->ps;ps->stats[STAT_HEALTH]=100;ps->viewheight=36;
    q.cwIndex=CW_Find(weaponName);CHECK(q.cwIndex>=0);
    @RESOLVE@
    path=CW_String(def,"worldModel");
    row=cod1Drops.rows+SLOT;
    memset(row,0,sizeof(*row));
    CHECK(G_Cod1EntityCapture(dropped,&row->ref));
    CHECK(DropWorldModel(q.cwIndex,row));
    CHECK(cod1DropCall.registered && cod1DropCall.publication==&cod1DropCall.owner &&
          cod1DropCall.owner.table==&cod1DropTable && cod1DropCall.owner.selected==q.cwIndex+1 &&
          !cod1DropCall.owner.typed && CAR_Current(&cod1DropTable));
    CHECK(row->modelSlot==85 && !strcmp(row->classname,CW_String(def,"radiantName")));
    if(pose){
        ++resolved;
        if(strcmp(row->classname,bg_itemlist[item].classname))++aliases;
    }
    dropped->s.eType=ET_ITEM;dropped->s.modelindex=item;dropped->s.modelindex2=row->modelSlot;
    dropped->s.otherEntityNum2=1;dropped->item=bg_itemlist+item;dropped->classname=row->classname;
    dropped->r.contents=CONTENTS_TRIGGER|CONTENTS_ITEM;dropped->r.linked=qtrue;dropped->touch=Touch_Item_Auto;
    dropped->flags=FL_DROPPED_ITEM;dropped->cod1DropOwner=ENTITYNUM_NONE;dropped->cod1DroppedAmmo=1;
    row->state.alive=1;row->state.kind=5;row->state.flags=16;row->state.ground=0;
    row->state.owner=2047;row->state.number=SLOT;row->state.weapon=1;
    for(i=0;i<3;i++){row->state.mins[i]=-C1DM_RADIUS;row->state.maxs[i]=C1DM_RADIUS;}
    row->wp=wp;row->cwIndex=q.cwIndex;row->itemIndex=item;row->definitionHash=def->hash;
    row->state.time=level.time;
    ref=row->ref;
    dropped->r.svFlags=SVF_USE_CURRENT_ORIGIN;dropped->r.ownerNum=ENTITYNUM_NONE;
    VectorCopy(row->state.mins,dropped->r.mins);VectorCopy(row->state.maxs,dropped->r.maxs);
    DropApply(row,&row->state);
    CHECK(DropBody(row));
    cod1ActorDrop.cwIndex=q.cwIndex;cod1ActorDrop.item=row->ref;
    checkDistribution(def,a,b,&ammo);
    q.clip=ammo.clip;q.reserve=ammo.reserve;
    CHECK(C1DP_Center(owner,mins,maxs,center) && center[2]==36);
    VectorSet(q.origin,18,8,45);
    VectorSet(q.angles,0,45,0);
    randomValues[0]=0;randomValues[1]=16384;randomValues[2]=24576;used=0;
    q.angular=1;
    CHECK(C1DP_Angular(draw,NULL,q.angularDelta) && used==3);
    CHECK(q.angularDelta[0]==-50 && q.angularDelta[1]==0 && q.angularDelta[2]==30);
    CHECK(C1DT_Plan(owner,mins[2],maxs[2],q.origin,80,level.time,&flight));
    VectorCopy(flight.velocity,q.velocity);
    cod1ActorDrop.read.allow=cod1ActorDrop.read.approved=1;
    CHECK(DropActorFinalize(&q));
    CHECK(!cod1ActorDrop.read.allow&&!cod1ActorDrop.read.approved);
    loaded=q.clip<0?0:q.clip;spare=q.reserve<0?0:q.reserve;
    CHECK(dropped->cod1DropClip==loaded && dropped->cod1DropReserve==spare);
    CHECK(dropped->s.pos.trType==TR_GRAVITY && dropped->s.apos.trType==TR_LINEAR);
    if(pose)show(&dropped->s,wp);
    place();
    CHECK(DropBody(row));
    if(pose)queueRows(row);
    if(pose)show(&dropped->s,wp);
    clip=BG_FindClipForWeapon(wp);stock=BG_PlayerAmmoIndex(ps,wp);
    maxClip=(int)CW_Number(def,"clipSize");maximum=(int)CW_Number(def,"maxAmmo");
    clipOnly=CW_Number(def,"clipOnly")!=0;
    slot=CW_SlotKind(wp);CHECK(slot>0);
    if(owned){
        COM_BitSet(ps->weapons,wp);ps->weapon=wp;ps->cod1Slots[slot]=wp;
        ps->ammoclip[clip]=clipOnly?(owned==3?maxClip:0):1;
        ps->ammo[stock]=clipOnly?0:owned==1?0:owned==2?maximum-1:maximum;
    }
    geometry(51,0);
    if(owned==3){
        CHECK(!candidate() && !G_Cod1ApplyAimedPickupCandidate(p0,dropped,qtrue));
        CHECK(!G_Cod1ApplyAimedPickupCandidate(p0,dropped,qfalse) && !events);
        CHECK(!freed && !cod1DropPickup.active && !row->touching && DropBody(row));
        ++full;return;
    }
    blocked=1;CHECK(!candidate());blocked=0;
    geometry(51,70);CHECK(!candidate());
    geometry(73,0);CHECK(!candidate());
    geometry(51,0);CHECK(candidate()==dropped);
    dropped->flags|=FL_NODRAW;
    CHECK(!candidate()&&!G_Cod1ApplyAimedPickupCandidate(p0,dropped,qtrue));
    CHECK(!G_Cod1ApplyAimedPickupCandidate(p0,dropped,qfalse)&&!events&&!freed);
    dropped->flags&=~FL_NODRAW;
    if(pose && !owned && slot==CW_SLOT_PRIMARY){
        playerState_t before=*ps;
        int w1=wp==WP_MP40?WP_THOMPSON:WP_MP40;
        int w2=wp==WP_BAR?WP_BREN:WP_BAR;
        COM_BitSet(ps->weapons,w1);COM_BitSet(ps->weapons,w2);
        ps->cod1Slots[1]=ps->weapon=w1;ps->cod1Slots[2]=w2;
        CHECK(candidate()==dropped && G_Cod1ApplyAimedPickupCandidate(p0,dropped,qtrue));
        CHECK(ps->serverCursorHint==HINT_WEAPON && ps->serverCursorHintVal==item);
        prompt(&dropped->s,ps,wp);
        ++swapHints;*ps=before;
    }
    CHECK(G_Cod1ApplyAimedPickupCandidate(p0,dropped,qtrue));
    CHECK(ps->serverCursorHint==(owned?HINT_AMMO:HINT_WEAPON) && ps->serverCursorHintVal==item);
    if(pose || owned==1)prompt(&dropped->s,ps,wp);
    if(pose){
        GscEntityRef probe;
        int logs=checkedLogs;
        /* Same visible item, different generation or different model owner. */
        ++cod1EntityGeneration[SLOT];
        CHECK(G_Cod1DroppedItemPickupBegin(dropped,p0,&probe)==-1);
        --cod1EntityGeneration[SLOT];
        wrongModel=1;
        CHECK(G_Cod1DroppedItemPickupBegin(dropped,p0,&probe)==-1);
        wrongModel=0;
        CHECK(!cod1DropPickup.active && !row->touching && logs==checkedLogs);
        /* The log occurs before inventory commit. A respawn inside this
         * callback must invalidate the player's captured lifetime. */
        stalePlayer=1;
        CHECK(G_Cod1ApplyAimedPickupCandidate(p0,dropped,qfalse));
        stalePlayer=0;
        CHECK(!events && !freed && !uses && !cod1DropPickup.active && !row->touching);
        CHECK(!COM_BitCheck(ps->weapons,wp) && !ps->ammo[stock] && !ps->ammoclip[clip]);
        CHECK(checkedLogs==logs+1 && DropBody(row));++rejected;
    }
    reuse=!owned && !pose && a==32767 && b==32767;
    CHECK(!events && G_Cod1ApplyAimedPickupCandidate(p0,dropped,qfalse));
    CHECK(uses==1 && !cod1DropPickup.active && !row->touching && !G_Cod1EntitySameAllocation(&ref));
    if(reuse){
        CHECK(!freed && dropped->inuse && dropped->s.eType==ET_GENERAL && dropped->r.contents==0x4567);
        ++recycled;
    }else{
        CHECK(freed==1 && !dropped->inuse && !row->ref.epoch);++retired;
    }
    CHECK(events==1 && kind==(owned?EV_COD1_WEAPON_AMMO_PICKUP:EV_ITEM_PICKUP));
    CHECK(COM_BitCheck(ps->weapons,wp) && ps->cod1Slots[slot]==wp);
    if(clipOnly){
        CHECK(!ps->ammo[stock] && ps->ammoclip[clip]==loaded+spare);
        ++clipCases;
    }else if(!owned){
        CHECK(ps->ammoclip[clip]==loaded && ps->ammo[stock]==spare);
    }else{
        int wanted=(owned==1?0:maximum-1)+spare+loaded;
        CHECK(ps->ammoclip[clip]==1 && ps->ammo[stock]==(wanted>maximum?maximum:wanted));
    }
    if(owned)++ammoCases;else ++received;
    return;
done:
    fprintf(stderr,"drop mapping failed %s\n",weaponName);exit(2);
}
int main(void){
    int i,n,a,b,r;char name[64];
    load();g_gametype.integer=GT_SINGLE_PLAYER;
    n=word();CHECK(n==33);
    for(i=0;i<n;i++){
        nameField(name);
        for(r=0;r<4;r++)checkItem(name,r,0,0,r==0);
        checkItem(name,0,32767,32767,0);
        if(!strcmp(name,"kar98k")){
            for(a=0;a<10;a++)for(b=0;b<5;b++)for(r=0;r<4;r++)checkItem(name,r,a,b,0);
        }
    }
    printf("files=%d carried=%d class_alias=%d new=%d duplicate=%d full=%d clip_only=%d swap_hints=%d\n",
           fileCount,resolved,aliases,received,ammoCases,full,clipCases,swapHints);
    printf("drop_logs=%d rejected_respawn=%d recycled=%d retired=%d\n",checkedLogs,rejected,recycled,retired);
    CHECK(checkedLogs==rejected+received+ammoCases && rejected==33 && recycled==33 && retired==249);
    CHECK(received==116 && ammoCases==166 && full==83 && resolved==33 && swapHints>0);
    return 0;
}
"""


CLIENT=r"""
#undef GAMEDLL
#define CGAMEDLL 1
#include "cg_local.h"
#include "../game/bg_cod1_inventory.h"
#include "../game/bg_cod1_viewprofile.h"
#include "../ui/keycodes.h"
#include "cg_cod1_keylabels.h"
#include "cg_cod1_weapon_flight.h"
#include <stdio.h>
#include <math.h>
#define CHECK(x) do { if(!(x)) { fprintf(stderr,"CGAME line %d: %s\n",__LINE__,#x); exit(2); } } while(0)
cg_t cg;
cgs_t cgs;
centity_t cg_entities[MAX_GENTITIES];
itemInfo_t cg_items[MAX_ITEMS];
vmCvar_t cg_gameType,cg_cursorHints,cg_hintFadeTime,cg_hudAlpha,cg_paused;
static snapshot_t snap;
static int modelCalls,weaponCalls,shaderCalls,iconCalls,pictures;
static refEntity_t submitted;
static const cwDef_t *weapon;
static const char *path,*icon;
static char drawn[256];
static float width;
#define cg_renderTestActive 0
#define cg_actorDropTrace 0
#define CG_RenderTestObserved(...) abort()
const char *CG_ConfigString(int index){CHECK(index==CS_MODELS+85);return path;}
qhandle_t trap_R_RegisterModel(const char *s){
    CHECK(!Q_stricmp(s,path));modelCalls++;return 316;
}
qhandle_t trap_R_RegisterShader(const char *s){
    CHECK(!Q_stricmp(s,CW_String(weapon,"hudIcon")));shaderCalls++;return 314;
}
void CG_RegisterWeapon(int w){CHECK(CW_WeaponDef(w)==weapon);weaponCalls++;}
void trap_R_AddRefEntityToScene(const refEntity_t *re){submitted=*re;pictures++;}
void CG_TraceCapsule(trace_t *tr,const vec3_t start,const vec3_t mins,const vec3_t maxs,
                     const vec3_t end,int skip,int mask){
    CHECK(mins[2]==-1 && maxs[2]==1 && mask==C1DM_TRACE_MASK);
    memset(tr,0,sizeof(*tr));tr->fraction=1;
}
const char *CG_Cod1LocaleLookup(const char *s){return NULL;}
const char *CG_Cod1LocaleLookupObjective(const char *s){abort();return NULL;}
const char *CG_Cod1MessageLocalize(const char *s){abort();return NULL;}
const char *CG_translateString(const char *s){return s;}
int trap_Key_GetKey(const char *s){CHECK(!strcmp(s,"+activate"));return 'f';}
void trap_R_SetColor(const float *rgba){}
static float CodHud_Width(void){return 640;}
static float CG_Cod1PromptTextWidth(const char *s,float scale){return (float)strlen(s);}
static float CG_Cod1PromptTextHeight(const char *s,float scale){return 10;}
static void CG_Cod1PromptText(float x,float y,const char *s,float scale,float alpha,const float *rgb){
    CHECK(alpha>0);Q_strncpyz(drawn,s,sizeof(drawn));
}
qhandle_t trap_R_RegisterShaderNoMip(const char *s){CHECK(!Q_stricmp(s,icon));return 235;}
static void CodHud_Pic(float x,float y,float w,float h,qhandle_t shader){
    CHECK(shader==235 && y==325 && h==40 && x+0.5f*w==320);width=w;iconCalls++;
}
"""

CLIENT_TEST=r"""
static centity_t *client(const entityState_t *es,int wp){
    centity_t *cent=cg_entities+es->number;
    memset(&cg,0,sizeof(cg));memset(&snap,0,sizeof(snap));
    memset(cent,0,sizeof(*cent));
    cgs.gametype=cg_gameType.integer=GT_SINGLE_PLAYER;cgs.cod1MapEntities=qtrue;
    cg_cursorHints.integer=3;cg_hintFadeTime.integer=100;cg_hudAlpha.value=1;
    cg.snap=&snap;snap.numEntities=1;snap.entities[0]=*es;
    snap.serverTime=5000;cg.time=5050;
    cent->currentState=*es;
    VectorCopy(es->origin,cent->lerpOrigin);VectorCopy(es->angles,cent->lerpAngles);
    weapon=CW_WeaponDef(wp);CHECK(weapon);
    path=CW_String(weapon,"worldModel");
    CHECK(es->modelindex>0 && es->modelindex<bg_numItems &&
          bg_itemlist[es->modelindex].giTag==wp && es->modelindex2==85);
    return cent;
}
void show(const entityState_t *es,int wp){
    centity_t *cent=client(es,wp);
    gitem_t *item=bg_itemlist+es->modelindex;
    vec3_t axis[3];
    int i,j,flight=es->pos.trType==TR_GRAVITY;
    pictures=modelCalls=weaponCalls=shaderCalls=0;
    CHECK(CG_Cod1WeaponFlight(cent)==flight);
    if(flight){
        CHECK(fabs(cent->lerpAngles[0]+2.5f)<.001f);
        CHECK(fabs(cent->lerpAngles[1]-45)<.001f && fabs(cent->lerpAngles[2]-1.5f)<.001f);
    }else CHECK(fabs(cent->lerpAngles[2]-90)<.001f);
    AnglesToAxis(cent->lerpAngles,axis);
    cgs.gameModels[85]=317;
    CG_Cod1WeaponItem(cent,item);
    CHECK(pictures==1 && submitted.hModel==317 && submitted.entityNum==es->number);
    CHECK(!modelCalls && !weaponCalls && !shaderCalls);
    CHECK(!submitted.customSkin && !submitted.customShader && !submitted.renderfx);
    for(i=0;i<3;i++){
        CHECK(submitted.origin[i]==cent->lerpOrigin[i] && submitted.oldorigin[i]==cent->lerpOrigin[i]);
        for(j=0;j<3;j++)CHECK(submitted.axis[i][j]==axis[i][j]);
    }
    cgs.gameModels[85]=0;
    CG_Cod1WeaponItem(cent,item);CHECK(pictures==1 && !modelCalls);
    cent->currentState.modelindex2=0;
    memset(cg_items+es->modelindex,0,sizeof(cg_items[0]));
    CG_Cod1WeaponItem(cent,item);CG_Cod1WeaponItem(cent,item);
    CHECK(pictures==3 && submitted.hModel==316 && modelCalls==1 && weaponCalls==1 && shaderCalls==1);
}
void prompt(const entityState_t *es,const playerState_t *ps,int wp){
    centity_t *cent=client(es,wp);
    int more=ps->serverCursorHint==HINT_AMMO;
    snap.ps=*ps;
    icon=CW_String(weapon,more?"ammoIcon":"hudIcon");
    if(!*icon)icon="hintActivate";
    Q_strncpyz(cgs.itemPrintNames[es->modelindex],"unexpected item name",MAX_QPATH);
    VectorCopy(cent->lerpOrigin,cg.refdef.vieworg);
    cg.refdef.vieworg[0]-=51;
    drawn[0]=0;iconCalls=0;
    CG_Cod1DrawUsePrompt();
    CHECK(iconCalls==1 && strstr(drawn,"[F]") && strstr(drawn,CW_String(weapon,"displayName")));
    if(!more && ps->weapon){
        CHECK(strstr(drawn,"swap") && strstr(drawn," for "));
        CHECK(strstr(drawn,CW_String(CW_WeaponDef(ps->weapon),"displayName")));
    }else{
        CHECK(strstr(drawn,more?" ammo":"pick up"));
    }
    CHECK(width==(!more && CW_Number(weapon,"wideListIcon")?80:40));
    iconCalls=0;drawn[0]=0;
    cg.refdef.vieworg[0]=cent->lerpOrigin[0]-129;
    CG_Cod1DrawUsePrompt();CHECK(!iconCalls && !drawn[0]);
    cg.refdef.vieworg[0]+=78;snap.numEntities=0;
    CG_Cod1DrawUsePrompt();CHECK(!iconCalls && !drawn[0]);
    snap.numEntities=1;snap.ps.serverCursorHint=more?HINT_WEAPON:HINT_AMMO;
    CG_Cod1DrawUsePrompt();CHECK(!iconCalls && !drawn[0]);
}
"""


def run(args,directory=None):
    raw=data(args)
    with tempfile.TemporaryDirectory(prefix="actor_weapon_pickup_",dir=directory) as tmp:
        root=Path(tmp)
        game.stage(root)
        work=root/"game"
        (work/"bg_misc.c").write_text(game.health.source("bg_misc.c"),encoding="utf-8")
        (work/"test.c").write_text(server(),encoding="utf-8")
        (root/"cgame/client.c").write_text(client(),encoding="utf-8")
        mode=["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        includes=["/I"+str(base / folder) for base in (game.health.GAME,game.health.SRC)
                  for folder in ("","gsc_host","cod1_gsc")]
        cmd=["cl","/nologo","/std:c11","/MT","/W3","/DWIN32","/DGAMEDLL","/Gy","/Gw",
             "/I.","/I../qcommon","/I../renderer","/I../cgame",*includes,*mode,
             "test.c","../cgame/client.c","bg_misc.c","q_math.c","q_shared.c",
             "/link","/OPT:REF","/incremental:no"]
        subprocess.run(cmd,cwd=work,check=True)
        subprocess.run([work/"test.exe"],input=raw,cwd=work,check=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--main",type=Path)
    source.add_argument("--manifest",type=Path)
    parser.add_argument("--asan",action="store_true")
    run(parser.parse_args())
