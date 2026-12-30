"""Run typed Actor turret selection in both GSC VMs. Use the production GAME setter."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_vehicle_event_test import ROOT, stage

CHECK = r"""
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include "gsc_fixture.c"
void __cdecl G_Printf(const char*fmt,...){(void)fmt;}
static int live,writes,calls,scenario,validations,ownerSerial;
static int unused_tree(void*u,const GscEntityTreeRequest*q,char*e,size_t n,GscEntityTreeCurrent f,void*c){
 assert(0);return 0;
}
static int cert(uint64_t serial){return live&&serial==51;}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){
 *f=1;*e=(GscEntityRef){51,17,6};return 1;
}
static int entity_write(void*u,const GscEntityRef*e,const float*p,char*m,size_t n){assert(0);return 0;}
static int valid(void*u,const GscEntityRef*e){return e->slot==17&&e->epoch==51&&e->generation==6;}
static int running(void*u){return 1;}
static int onfog(void*u,const GscFogEvent*g){return 0;}
static int observed(void*u,const GscEntityRef*e,uint64_t serial){
 return valid(u,e)&&serial==ownerSerial;
}
static int presence(void*u,const GscEntityRef*e,uint64_t*serial,char*err,size_t n){
 *serial=ownerSerial;return valid(u,e);
}
static GscActorPresenceHost observers={NULL,presence,observed};
static GscMapExecutionCertificate map={51,cert};
static GscAnimationCatalog*def;
static GscRuntime*rt;
static struct {int busy;} cod1ActorImmediateOperation;
static int cod1MapReview,settled,treeCurrent;
typedef struct {int actorIndex;uint64_t serial;} cod1ActorLease_t;
typedef struct {uint32_t turretAnim11B4;uint64_t turretAnimRuntime,turretAnimCatalog;} cod1ActorRecord_t;
static cod1ActorRecord_t cod1Actors[2];
typedef struct {
 const GscActorAnimationRequest*q;int(*current)(void*);void*ctx;cod1ActorLease_t lease;
} C1ActorMapCommand;
static int G_Cod1ActorReserveSettled(void){return settled;}
static int ActorMapAnimationLease(const GscEntityRef*e,cod1ActorLease_t*l,
 const GscActorAnimationRequest*q,void*look){
 l->actorIndex=1;l->serial=ownerSerial;return e==&q->entity&&!look&&valid(NULL,e);
}
static int ActorGenericBinding(const GscAnimationLengthRequest*a,uint64_t id){
 return a->runtime_identity==id&&a->ordinal&&a->ordinal<=def->count&&
   !strcmp(a->tree,"generic_human")&&!strcmp(a->name,def->entries[a->ordinal-1].name);
}
static int ActorMapCommandCurrent(C1ActorMapCommand*m,const GscActorAnimationRequest*q,
 cod1ActorLease_t*l,int(*current)(void*),void*c){
 GscActorCatalogView v=R232MapValidationData(rt,def,map,&q->entity,current,c,&observers,l->serial,q);
 return treeCurrent&&m->q==q&&m->lease.serial==l->serial&&l->actorIndex==m->lease.actorIndex&&
  v.program&&v.instance==q->runtime_identity&&v.space==q->catalog_identity&&v.command[0].index;
}
@SETTER@
static int check(void*u,const GscEntityRef*e,uint64_t id,int32_t now,
 char*err,size_t n,int(*current)(void*),void*c){
 GscActorCatalogView v=R232MapValidationData(rt,def,map,e,current,c,&observers,ownerSerial,NULL);
 assert(v.program&&v.instance==id&&v.space&&v.declared==3&&current(c));
 validations++;
 if(scenario==5)ownerSerial++;
 if(scenario==6)live=0;
 return scenario!=4;
}
static int select_anim(void*u,const GscActorAnimationRequest*q,char*err,size_t n,
 int(*current)(void*),void*c){
 C1ActorMapCommand m={q,current,c,{1,ownerSerial}};
 cod1ActorRecord_t before=cod1Actors[1];
 int ok;
 assert(q->method==GSC_ACTOR_ANIMATION_SET_TURRET&&q->now_ms==(calls?50:0)&&
        q->animation[0].ordinal==(calls?3:2)&&current(c));
 calls++;
 if(scenario==7){ownerSerial++;}
 if(scenario==8)treeCurrent=0;
 if(scenario==9)settled=0;
 ok=ActorMapSelectTurret(&m);
 if(ok){
  const cod1ActorRecord_t*r=cod1Actors+1;
  assert(r->turretAnimRuntime==gsc_runtime_instance_identity(rt)&&
         r->turretAnimCatalog==rt->animation_namespace.identity&&
         r->turretAnim11B4==q->animation[0].ordinal);
  writes++;
 }else assert(!memcmp(&before,cod1Actors+1,sizeof(before)));
 return ok;
}
static void run(int stack,int bad){
 char error[1024]={0},script[1024];
 GscEntityHost entities={NULL,lookup,entity_write,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscEntityTreeHost tree={NULL,unused_tree};
 GscActorAnimationHost h={NULL,check,select_anim};
 GscMapAnimationNames names={0};
 GscMapAnimationNamespaceSelection resources={0};
 GscProgram*g=gsc_program_create_with_dynamic_randomfloat();
 GscAnimationCatalog*other;
 const char*atr="extra\naim\nfire\n";
 const char*command=bad==1?"self setturretanim(999);":
  bad==2?"self setturretanim(42);":bad==3?"self setturretanim(other\\gun::pick());":
  "self setturretanim(a, \"ignored\", 3, 4, %fire); wait 0.05; self setTurretAnim(%fire);";
 int ok;
 #define MUST(x) do{if(!(x)){fprintf(stderr,"%d %d %d %s %s\n",__LINE__,stack,bad,error,rt?gsc_runtime_error(rt):"");abort();}}while(0)
 scenario=bad;calls=validations=writes=0;ownerSerial=7;
 live=settled=treeCurrent=1;memset(cod1Actors,0,sizeof(cod1Actors));
 strcpy(names.names[0],"generic_human");strcpy(names.names[1],"rig");names.count=2;
 def=gsc_animation_catalog_parse("generic_human",atr,strlen(atr),error,sizeof(error));
 other=gsc_animation_catalog_parse("rig",atr,strlen(atr),error,sizeof(error));
 resources.map_certificate=map;resources.catalogs[0]=def;resources.catalogs[1]=other;
 MUST(g&&def&&other&&gsc_program_select_anim_data(g)&&
      gsc_program_select_map_animation_namespace(g,&names)&&
      gsc_program_select_entity_tree(g)&&gsc_program_select_map_actor_animations(g)&&gsc_program_select_actor_presence(g));
 MUST(gsc_module_compile(g,"caller","#using_animtree(\"generic_human\");"
   "main(){e=getent(\"one\",\"targetname\"); e shared\\use::set(%aim);}",error,sizeof(error)));
 snprintf(script,sizeof(script),"#using_animtree(\"generic_human\"); set(a){%s} %s",
   command,bad==1?"setturretanim(value){return value;}":"");
 MUST(gsc_module_compile(g,"shared/use",script,error,sizeof(error))&&
      gsc_module_compile(g,"other/gun","#using_animtree(\"rig\"); pick(){return %aim;}",error,sizeof(error))&&
      gsc_program_link_with_dynamic_randomfloat(g,"caller",error,sizeof(error)));
 rt=gsc_runtime_new_with_dynamic_randomfloat(g,onfog,NULL,&entities,&access,&controls,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
    NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 MUST(rt&&gsc_runtime_select_anim_data(rt,&map)&&
      gsc_runtime_select_map_animation_namespace(rt,&resources)&&
      gsc_runtime_select_entity_tree(rt,&tree)&&
      gsc_runtime_select_actor_presence(rt,&observers)&&gsc_runtime_select_map_actor_animations(rt,&h));
 if(stack)MUST(gsc_runtime_select_stack_vm(rt,error,sizeof(error)));
 ok=gsc_start_with_map(rt,&map,running,NULL);
 if(!bad){
  MUST(ok&&validations==1&&writes==1&&cod1Actors[1].turretAnim11B4==2);
  MUST(gsc_advance(rt,50)&&validations==2&&writes==2&&calls==2);
 }else if(bad==1){MUST(ok&&!validations&&!calls);}
 else MUST(!ok&&validations==1&&!writes&&calls==(bad>=7)&&!cod1Actors[1].turretAnim11B4);
 MUST(!mapValidationInput);
 live=1;gsc_runtime_free(rt);rt=NULL;gsc_program_free(g);
 gsc_animation_catalog_free(other);gsc_animation_catalog_free(def);
}
int main(void){
 for(int s=0;s<2;s++){
  for(int bad=0;bad<=9;bad++)run(s,bad);
  printf("PASS mode=%d turret selection across modules and wait, shadow and eight refusals\n",s);
 }
 return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        stage(path)
        source = (ROOT / "tools/source-revisions/campaign/src/game/gsc_host/g_cod1_actor_immediate_host.inc").read_text(encoding="utf-8")
        start = source.index("static int ActorMapSelectTurret(")
        setter = source[start:source.index("\n}", start) + 2]
        (path / "turret.c").write_text(CHECK.replace("@SETTER@", setter), encoding="utf-8")
        flags = ["/Od", "/Zi", "/fsanitize=address"] if args.asan else ["/O2"]
        subprocess.run(["cl", "/nologo", "/W3", "/std:c11", "/MT", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "turret.c", "src/game/cod1_gsc/gsc_native_imports.c",
                        "src/game/cod1_gsc/gsc_session.c", "/link", "/opt:ref", "/incremental:no"],
                       cwd=path, check=True)
        subprocess.run([path / "turret.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
