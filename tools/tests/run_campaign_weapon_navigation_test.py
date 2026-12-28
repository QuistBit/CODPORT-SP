"""Exercise immutable registry comparisons in adjacent BSP navigation rows.

The MSVC x86 control builds 48 synthetic definitions and 12 item slots.
With --main or --manifest the fixture uses the pickup inventory subset
and repeats one installed BSP weapon across the same test layout. Add
--table for the complete 48-definition SP table via CW_LoadOriginalTable.
Use --full to inject failures at each of the 12 positions.
"""
from pathlib import Path
import tempfile, struct, subprocess, argparse
import run_campaign_health_model_test as health
import run_campaign_weapon_pickup_test as pickup

HEADER=r"""
#include "../qcommon/cod1_model_read.h"
#include "g_cod1_navigation_world.h"
static int scans,compared,adjacent,sideReads,probeReads,bodyReads,scriptReads,failures;
static int agreement,fallbackMutation,gapMutation,forgedModel,selectedSlot,selectedReads;
static uint64_t activeReceipt;
static struct {unsigned bodyByEntity[MAX_GENTITIES];} cod1MapTrees;
static struct {int born;} scriptModelThreads[MAX_GENTITIES];
static int cod1PathWorldPhase;
int G_Cod1ModelReadsActive(void){return agreement;}
#define G_Cod1EntityStorageProtected(...) 0
#define Cod1PathWorldOverlap(...) 0
#define G_Cod1EntityMapEpoch() cod1EntityEpoch
"""

DRIVER=r"""
#define GAP (SLOT+6)
static int slots[]={SLOT,SLOT+2,SLOT+4,SLOT+5,SLOT+6,SLOT+7,SLOT+8,SLOT+9,SLOT+10,SLOT+12,SLOT+13,SLOT+14};
static void setupRows(void){
 int i;
 for(i=0;i<12;i++){
  weaponSlot=slots[i];setup();
  CHECK(cod1PathEntities[weaponSlot].present&&cod1HealthMasks[weaponSlot].phase==4);
 }
 player.inuse=0;weaponSlot=SLOT;activeReceipt=0;
}
static void reset(void){
 scans=compared=queries=adjacent=sideReads=probeReads=bodyReads=scriptReads=selectedReads=failures=0;
}
static void observed(int n,int loads,int reused){
 CHECK(queries==n&&scans==loads&&compared==loads*CW_Count()&&adjacent==reused);
 CHECK(sideReads==n*2&&bodyReads==n&&probeReads==n&&scriptReads==n);
}
static uint64_t start(unsigned mask){
 uint64_t id=0;
 reset();
 CHECK(G_Cod1NavigationWorldBegin(mask,&id)&&id&&!failures);
 if(agreement)observed(24,8,16);
 else observed(24,48,0);
 activeReceipt=id;return id;
}
static int passed;
static void invalid(uint64_t id){
 CHECK(!G_Cod1NavigationWorldCurrent(id));
 CHECK(!cod1NavigationWorld.receipt&&!cod1NavigationWorld.busy&&!G_Cod1NavigationWorldCurrent(id));
 ++passed;
}
#define BAD(x,y) do{unsigned char backup[sizeof(x)];id=start(mask); \
 memcpy(backup,&(x),sizeof(x));(x)=(y);reset();invalid(id); \
 memcpy(&(x),backup,sizeof(x));}while(0)
static void cases(unsigned mask){
 uint64_t id;
 int i,n;
 for(agreement=0;agreement<=1;agreement++){
  id=start(mask);
  reset();CHECK(G_Cod1NavigationWorldCurrent(id));
  observed(12,agreement?4:24,agreement?8:0);
  printf("contract=%d slots=%d masks=%d scans=%d rows=%d adjacent=%d\n",agreement,queries,mask,scans,compared,adjacent);
  G_Cod1NavigationWorldEnd(id);
  /* The selected item has two independent checks around its own callback. */
  id=start(mask);
  selectedSlot=GAP;cod1HealthMasks[GAP].phase=5;
  reset();CHECK(G_Cod1NavigationWorldCurrent(id)&&queries==11&&selectedReads==1);
  n=agreement?5:22;
  CHECK(scans==n+2&&compared==scans*CW_Count());
  G_Cod1NavigationWorldEnd(id);
  selectedSlot=0;cod1HealthMasks[GAP].phase=4;

  for(i=0;i<12;i++){
   unsigned x=slots[i];
   if(!FULL&&x!=GAP)continue;
   BAD(cod1WeaponMaskBindings[x].cwIndex,-1);
   BAD(cod1WeaponMaskBindings[x].nativeItemIndex,0);
   BAD(cod1WeaponMaskBindings[x].revision,0);
   BAD(cod1EntityGeneration[x],cod1EntityGeneration[x]+1);
   BAD(cod1PathEntities[x].entity.slot,0);
   BAD(cod1HealthMasks[x].phase,5);
   BAD(cod1HealthMasks[x].snapshot.s.modelindex2,31);
   BAD(g_entities[x].s.modelindex2,31);
   BAD(g_entities[x].inuse,0);
   BAD(g_entities[x].r.contents,0);
   BAD(g_entities[x].s.eType,ET_GENERAL);
   BAD(g_entities[x].cod1DroppedAmmo,1);
   BAD(g_entities[x].classname,"weapon_unregistered");
   BAD(forgedModel,i+1);
   CHECK(queries==i+1);
  }
  /* No scan may survive the call, the pass or the receipt. */
  BAD(cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1],1);CHECK(!queries&&compared==CW_Count());
  BAD(cwDefs[0].text[CW_TEXT_SIZE-1],1);CHECK(!queries&&compared==1);
  BAD(cod1WeaponMaskDefinitions[CW_Count()-3].owner,CW_Get(0));CHECK(!queries);
  BAD(level.time,level.time+1);
  BAD(level.num_entities,level.num_entities-1);
  /* Off-path providers in the fixture return "not mine" while present.
   * Their claims must nevertheless cut the interval before any call. */
  for(i=0;i<4;i++){
   id=start(mask);
   if(i==0)cod1ActorByEntity[GAP]=1;
   if(i==1)cod1SentientByEntity[GAP]=1;
   if(i==2)cod1MapTrees.bodyByEntity[GAP]=1;
   if(i==3)scriptModelThreads[GAP].born=1;
   reset();CHECK(G_Cod1NavigationWorldCurrent(id));
   observed(12,agreement?6:24,agreement?6:0);
   G_Cod1NavigationWorldEnd(id);
   cod1ActorByEntity[GAP]=cod1SentientByEntity[GAP]=0;
   cod1MapTrees.bodyByEntity[GAP]=scriptModelThreads[GAP].born=0;
  }
  id=start(mask);
  scriptModelThreads[GAP].born=1;gapMutation=1;reset();invalid(id);
  CHECK(queries==4&&scriptReads==5&&cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]==1);
  scriptModelThreads[GAP].born=gapMutation=cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]=0;
  if(!agreement){
   id=start(mask);fallbackMutation=1;reset();invalid(id);
   CHECK(queries==3&&scans==6&&cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]==1);
   fallbackMutation=cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]=0;
   id=start(mask);fallbackMutation=2;reset();invalid(id);
   CHECK(queries==3&&scans==6);
   fallbackMutation=0;
  }
  /* A failed Begin publishes no scan and must not overwrite the caller. */
  id=912;cod1WeaponMaskBindings[GAP].revision++;reset();
  CHECK(!G_Cod1NavigationWorldBegin(mask,&id)&&id==912&&failures==1&&!cod1NavigationWorld.receipt);
  --cod1WeaponMaskBindings[GAP].revision;
  id=start(mask);G_Cod1NavigationWorldEnd(id);
 }
}
int main(void){
 int n;
 load();g_gametype.integer=GT_SINGLE_PLAYER;
 n=word();CHECK(n>0&&CW_Count()>=4&&CW_Count()<=CW_MAX_DEFS);
 printf("definitions=%d\n",CW_Count());
 stringfield(mapName);stringfield(targetName);stringfield(classname);stringfield(model);
 training=field();named=field();flags=field();count=field();
 setupRows();
 cases(0x820011u);cases(0x2820011u);
 CHECK(!cod1NavigationWorld.receipt);
 CHECK(passed==(FULL?700:84));
 printf("refusals=%d final=%d\n",passed,level.num_entities);
 return 0;
}
"""

def one(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected exactly one occurrence of {old!r}")
    return text.replace(old, new)


def fixture(full):
    c = pickup.fixture()
    c=c[:c.index("static int contacts(void)")]
    setup=c[c.index("static gitem_t *setup(void)"):]
    c=c[:-len(setup)]+"static unsigned weaponSlot;\n"+setup.replace("SLOT","weaponSlot")
    mask=health.source("g_cod1_weapon_mask.inc")
    mask=one(mask," /* Earlier dynamic radiantName rows affect original first-match dispatch. */"," ++scans;")
    mask=one(mask,"  if(c->revision!=b->revision||","  ++compared;if(c->revision!=b->revision||")
    mask=one(mask,"  /* Adjacent complete image already checked. */","  ++adjacent;")
    c=one(c,'#include "g_cod1_weapon_mask.inc"',HEADER+mask)
    c=one(c," strcpy(out,model);",r"""
 ++queries;
 if(!agreement&&queries==3){
  if(fallbackMutation==1)cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]^=1;
  if(fallbackMutation==2)CHECK(!G_Cod1NavigationWorldCurrent(activeReceipt));
 }
 strcpy(out,queries==forgedModel?"xmodel/changed":model);
""")
    c=one(c,"#define G_Cod1ActorPathRead(...) 0","#define G_Cod1ActorPathRead(...) (++sideReads,0)")
    c=one(c,"#define G_Cod1ActorPresenceRead(r,a,err,n) (*(a)=0,1)",
             "#define G_Cod1ActorPresenceRead(r,a,err,n) (++probeReads,*(a)=0,1)")
    c=one(c,"#define G_Cod1MapBodyPhysical(...) 0","#define G_Cod1MapBodyPhysical(...) (++bodyReads,0)")
    c=one(c,"#define G_Cod1RuntimeScriptContents(...) (-1)",r"""
static int runtimeContents(const GscEntityRef*r){
 ++scriptReads;
 if(gapMutation&&scriptModelThreads[r->slot].born)cwDefs[CW_Count()-1].text[CW_TEXT_SIZE-1]^=1;
 return -1;
}
#define G_Cod1RuntimeScriptContents runtimeContents""")
    c=one(c,"#define G_Cod1ItemLifecycleOwns(r) ownedLifecycle",
            "#define G_Cod1ItemLifecycleOwns(r) (ownedLifecycle||((r)->slot==selectedSlot))")
    c=one(c,"#define G_Cod1ItemLifecycleMaskCurrent(...) 0",
            "#define G_Cod1ItemLifecycleMaskCurrent(...) (++selectedReads,1)")
    c=one(c,"#define G_Printf(...) abort()","#define G_Printf(...) (++failures)")
    nav=health.source("g_cod1_navigation_world.inc")
    helpers=health.function(health.source("gsc_host/g_cod1_entity_host.c"),"int G_Cod1WeaponItemReadersIdle(")+"\n"
    helpers+=health.function(nav,"static int C1NW_WeaponCandidate(")+"\n"
    c=one(c,"static int Cod1NavigationObserveRun(",helpers+"static int Cod1NavigationObserveRun(")
    rows=nav[nav.index("static int C1NW_Visit("):nav.index('#include "g_cod1_contact_world.inc"')]
    c=one(c,"#define player g_entities[0]",rows+"\n#define player g_entities[0]")
    return "#define FULL %d\n"%full+c+DRIVER


def synthetic():
    blob=pickup.inputs(argparse.Namespace(main=None,manifest=None))
    n=struct.unpack_from("<I",blob,4)[0]
    start=12+n
    stop=start+struct.unpack_from("<I",blob,start-4)[0]
    parsed=blob[start:stop]
    defs=b"".join(pickup.pack(("fixture%d"%i).encode())+
                   pickup.pack(parsed.replace(b"m1garand",("fixture%d"%i).encode())) for i in range(47))
    return struct.pack("<I",48)+blob[4:stop]+defs+blob[stop:]


def original_table(source, raw, args):
    """Feed all game definitions through the mounted weapon-table loader."""
    import run_campaign_weapon_image_test as image

    # Keep the BSP rows supplied by the pickup fixture. Replace just its
    # filtered inventory definitions with the local table input stream.
    count = struct.unpack_from("<I", raw)[0]
    offset = 4
    for _ in range(2 * count):
        offset += 4 + struct.unpack_from("<I", raw, offset)[0]
    records = image.payload(image.archive_paths(args))
    reader = image.READER.replace("static void load(void)", "static void load_rows(void)")
    reader += r"""
static int WRCurrent(void*u){(void)u;return 1;}
static void load(void){
 cwTableHost_t host={NULL,WRCurrent,WRList,WRRead};
 load_rows();
 CHECK(CW_LoadOriginalTable(&host)==48&&CW_Count()==48);
}
"""
    old = health.function(source, "static void load(void)")
    return one(source, old, reader), records + raw[offset:]


def run(args):
    raw=pickup.inputs(args) if args.main or args.manifest else synthetic()
    src=fixture(args.full)
    if args.table:
        src,raw=original_table(src,raw,args)
    with tempfile.TemporaryDirectory(prefix="c1_navigation_") as name:
        work=Path(name)
        pickup.stage(work)
        game=work/"game"
        (game/"bg_misc.c").write_text(health.source("bg_misc.c"),encoding="utf-8")
        (game/"test.c").write_text(src,encoding="utf-8")
        mode=["/Od","/Zi","/fsanitize=address"] if args.asan else ["/O2"]
        includes=["/I"+str(base / folder) for base in (health.GAME, health.SRC)
            for folder in ("","gsc_host","cod1_gsc")]
        cmd=["cl","/nologo","/std:c11","/MT","/W3","/DWIN32","/DGAMEDLL","/Gy","/Gw",
             "/I.","/I../qcommon",*includes,*mode,"test.c","bg_misc.c","q_math.c","q_shared.c",
             "/link","/OPT:REF","/incremental:no"]
        subprocess.run(cmd,cwd=game,check=True)
        subprocess.run([game/"test.exe"],input=raw,cwd=game,check=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    source=parser.add_mutually_exclusive_group()
    source.add_argument("--main",type=Path)
    source.add_argument("--manifest",type=Path)
    parser.add_argument("--asan",action="store_true")
    parser.add_argument("--full",action="store_true")
    parser.add_argument("--table", action="store_true")
    args = parser.parse_args()
    if args.table and not (args.main or args.manifest):
        parser.error("--table requires --main or --manifest")
    run(args)
