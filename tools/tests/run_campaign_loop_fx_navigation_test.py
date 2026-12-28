"""Verify GAME loop owners and all live tag-parent relations during movement.

Uses the complete production loop owner and physical gentity_t. No assets
or running script VM are needed. Other roles use the static-item fixture.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

import run_campaign_static_ammo_table_test as table

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / "tools/source-revisions/campaign/src/game"


def source():
    def between(s, start, stop):
        i = s.index(start)
        return s[i:s.index(stop, i)]

    def host(name):
        p = GAME / "gsc_host" / name
        return (p if p.exists() else ROOT / "src/game/gsc_host" / name).read_text(encoding="utf-8")

    s = table.source()
    s = s[:s.index("static int navigationRun(")]
    fx = host("g_cod1_fx_host.inc")
    loop = host("g_cod1_loop_fx_host.inc")
    declaration = (GAME / "cod1_gsc/gsc_fixture.h").read_text(encoding="utf-8")
    request = (ROOT / "src/game/cod1_gsc/gsc_loop_fx.h").read_text(encoding="utf-8")
    world = (GAME / "g_cod1_navigation_world.inc").read_text(encoding="utf-8")
    epoch = between(host("g_cod1_entity_host.c"), "uint64_t G_Cod1EntityMapEpoch(", "\n}") + "\n}\n"
    body = '#include "bg_cod1_loop_fx.h"\n'
    body += 'typedef struct Session GscSession;\nstatic GscSession *gscTestSession;\nstatic uint64_t gscTestId;\n'
    body += between(declaration, "enum { GSC_FX_NAME_CAPACITY=", ";") + ";\n"
    body += between(request, "typedef struct {uint64_t runtime,operation;", "\n") + "\n"
    body += between(fx, "typedef struct {", "static void GscTestTagFxReset(")
    body += between(fx, "static int GscTestFxSceneSame(", "static int GscTestFxCurrent(")
    body += between(loop, "typedef struct {", "static int GscTestLoopResource(")
    body += between(world, "uint64_t G_Cod1LoopFxNavigation(", "int G_Cod1RuntimeScriptContents(")
    s = s.replace("#define G_Cod1EntityMapEpoch() cod1EntityEpoch", epoch)
    s = s.replace("static uint64_t loop_probe(const GscEntityRef*);", "")
    s = s.replace("#define G_Cod1LoopFxNavigation(ref) loop_probe(ref)", body)
    s = s.replace("#define G_Cod1TeleportEffectCurrent(...) 0", BARRIER)
    s = s.replace("#define G_Printf(...) (++refuses)",
                  "static unsigned refusedSlot;\n#define G_Printf(fmt,slot,...) (refusedSlot=(slot),++refuses)")
    return s


BARRIER = r"""
static int reparent;
static unsigned parent,child;
static int G_Cod1TeleportEffectCurrent(const GscEntityRef*ref){
 if(reparent){
  if(reparent==2)g_entities[ref->slot].freeAfterEvent=qfalse;
  reparent=0;
  g_entities[child].tagParent=g_entities+parent;
 }
 return 0;
}
"""

SETUP = r"""
enum { START=831, WIDTH=48, END=START+WIDTH, LAST=END-1 };
static void prepare(unsigned start,unsigned end){
 static int session;
 level.num_entities=(int)end;
 level.time=1050;
 useProof=1;
 gscTestId=31;
 gscTestSession=(GscSession*)&session;
 gscTestFx.session=gscTestSession;gscTestFx.id=gscTestId;
 gscTestFx.map_epoch=cod1EntityEpoch;gscTestFx.owned=1;
 gscTestFx.incarnation=17;gscTestFx.epoch=5;
 for(unsigned i=start;i<end;i++){
  GscTestLoopFxRow*r=gscTestLoops+i;
  gentity_t*e=g_entities+i;
  memset(e,0,sizeof(*e));
  e->s.number=(int)i;e->inuse=qtrue;e->r.linked=qtrue;e->r.svFlags=SVF_NOCLIENT;
  e->s.eType=ET_GENERAL;e->classname=(char*)gscTestLoopClass;
  e->s.eFlags=EF_NODRAW;e->flags|=FL_NODRAW;e->scriptStatusCurrent=e->scriptStatus;
  cod1EntityGeneration[i]=3;
  memset(r,0,sizeof(*r));
  assert(G_Cod1EntityCapture(e,&r->entity));
  r->scene=gscTestFx;r->request.operation=190+i;r->request.runtime=45;
  r->committed=r->present=1;r->body=*e;
 }
}
"""

CHECKS = r"""
static void relation(unsigned index,gentity_t*target){
 g_entities[index].tagParent=target;
 gscTestLoops[index].body.tagParent=target;
}
static void valid(unsigned mask){
 uint64_t id=0;
 assert(G_Cod1NavigationWorldBegin(mask,&id)&&id);
 assert(G_Cod1NavigationWorldCurrent(id));
 G_Cod1NavigationWorldEnd(id);
}
static void denied(unsigned mask,unsigned slot){
 uint64_t untouched=17;
 refusedSlot=0;
 assert(!G_Cod1NavigationWorldBegin(mask,&untouched)&&untouched==17);
 assert(refusedSlot==slot&&!cod1NavigationWorld.receipt&&!cod1NavigationWorld.busy);
}
static void verify(unsigned mask){
 unsigned mid=START+WIDTH/2;
 uint64_t id;
 prepare(START,END);
 valid(mask);
 for(unsigned i=START;i<END;i++){
  const unsigned childSlot=i==LAST?START:LAST;
  GscTestLoopFxRow*r=gscTestLoops+i;
  C1NWRow single;
  assert(G_Cod1LoopFxNavigation(&r->entity)==r->request.operation);
  assert(Cod1NavigationWorldRow(i,mask,&single)&&single.loopOperation==r->request.operation);
  assert(G_Cod1NavigationWorldBegin(mask,&id));
  relation(childSlot,g_entities+i);
  assert(!G_Cod1LoopFxNavigation(&r->entity)&&!GscTestLoopBody(r));
  assert(!Cod1NavigationWorldRow(i,mask,&single));
  assert(!G_Cod1NavigationWorldCurrent(id));
  denied(mask,i);
  relation(childSlot,NULL);
 }
 /* First child in array order can refer to a later parent. Self counts too. */
 relation(START,g_entities+LAST);relation(LAST,g_entities+mid);denied(mask,mid);
 relation(START,NULL);relation(LAST,NULL);
 relation(mid,g_entities+mid);denied(mask,mid);relation(mid,NULL);
 /* Pointer identity, not a bucket, s.number, generation or inuse shortcut. */
 relation(LAST,g_entities+START-1);valid(mask);
 relation(LAST,g_entities+END);valid(mask);
 relation(LAST,(gentity_t*)((char*)(g_entities+mid)+16));valid(mask);
 relation(LAST,NULL);
 g_entities[0].tagParent=g_entities+mid;
 g_entities[END].inuse=qtrue;g_entities[END].tagParent=g_entities+mid;
 valid(mask);
 memset(g_entities+END,0,sizeof(gentity_t));g_entities[0].tagParent=NULL;
 /* The second run must reject children on either side of an empty slot. */
 g_entities[mid].inuse=qfalse;valid(mask);
 relation(START,g_entities+LAST);denied(mask,LAST);relation(START,NULL);
 g_entities[mid].inuse=qtrue;
 /* A competing event probe changes an already visited child's relation.
  * Neither the ambiguous row nor its successor may use the old proof. */
 gscTestLoops[mid].body.freeAfterEvent=g_entities[mid].freeAfterEvent=qtrue;
 for(unsigned i=mid;i<=mid+1;i++){
  child=START;parent=i;reparent=1;
  denied(mask,i);assert(!reparent);relation(START,NULL);
 }
 /* A probe may clear its own flag on return. The pre-probe run still
  * ended, even if the body now looks like a normal adjacent effect. */
 gscTestLoops[mid].body.freeAfterEvent=qfalse;
 for(unsigned i=mid;i<=mid+1;i++){
  g_entities[mid].freeAfterEvent=qtrue;
  child=START;parent=i;reparent=2;
  denied(mask,i);assert(!reparent&&!g_entities[mid].freeAfterEvent);
  relation(START,NULL);
 }
 valid(mask);
 for(unsigned i=0;i<16;i++){
  gentity_t*e=g_entities+mid;GscTestLoopFxRow*r=gscTestLoops+mid;
  assert(G_Cod1NavigationWorldBegin(mask,&id));
  switch(i){
   case 0:r->entity.generation++;break;
   case 1:r->scene.id++;break;
   case 2:r->scene.incarnation++;break;
   case 3:r->request.runtime=0;break;
   case 4:r->committed=0;break;
   case 5:r->retiring=1;break;
   case 6:r->present=0;break;
   case 7:r->death=1;break;
   case 8:r->request.operation=0;break;
   case 9:r->body.s.number++;break;
   case 10:e->r.linked=qfalse;break;
   case 11:e->r.svFlags=r->body.r.svFlags=0;break;
   case 12:e->s.eType=r->body.s.eType=ET_MOVER;break;
   case 13:cod1EntityGeneration[mid]++;break;
   case 14:e->takedamage=r->body.takedamage=qtrue;break;
   case 15:e->s.modelindex++;break;
  }
  assert(!G_Cod1NavigationWorldCurrent(id));denied(mask,mid);
  prepare(mid,mid+1);level.num_entities=END;
 }
 assert(G_Cod1NavigationWorldBegin(mask,&id));
 gscTestLoops[mid].request.operation++;
 assert(!G_Cod1NavigationWorldCurrent(id));valid(mask);
}
int main(void){
 verify(0x820011);verify(0x2820011);
 puts("PASS contiguous FX, 48 parents, direct rows, gaps, ambiguous event, replay and owner failures on both masks");
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        (path / "loops.c").write_text(source() + SETUP + CHECKS, encoding="utf-8")
        flags = ["/Od", "/fsanitize=address", "/Zi"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/I" + str(GAME), "/I" + str(ROOT / "src/game"),
                        "/I" + str(ROOT / "src/qcommon"), "loops.c", "/link", "/incremental:no"],
                       check=True, cwd=path)
        subprocess.run([path / "loops.exe"], check=True, cwd=path)


if __name__ == "__main__":
    main()
