"""Link sound_blend spawn, assignment, a cross-module thread, wait, notify and delete."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from run_campaign_blend_host_test import source as game_source
from run_campaign_blend_packet_test import headers
from run_campaign_entity_knob_test import ROOT, GAME, routine
from run_campaign_vehicle_event_test import stage

TEST = r"""
static int scenario,threadOwners,deathNotifies;
static int retire(void*u,const GscDeleteTransactionRequest*q,const GscDeleteTransactionServices*h,char*err,size_t n){
 if(q->vehicle_program||!EntityDeleteEligible(&q->entity)||!h->current(h->context))return 0;
 if(scenario==21)return 1; /* Refuse a host that omitted death. */
 if(!h->notify_death(h->context,err,n)||!h->current(h->context))return 0;
 deathNotifies++;
 if(scenario==22)return 0; /* Refuse a host that signalled death but did not free. */
 if(!EntityDeleteInvoke(NULL,&q->entity,q->now_ms,err,n,h->current,h->context))return 0;
 if(scenario==23){
  GscEntityRef next;float point[3]={13,17,19};
  if(!EntitySpawnWithFlags(NULL,"script_model",point,0,&next,err,n))return 0;
  if(next.slot!=q->entity.slot||next.generation<=q->entity.generation)return 0;
 }
 return 1;
}
static int unusedAngles(void*u,const GscEntityRef*e,const float*x,char*m,size_t n){abort();return 0;}
static int cert(uint64_t n){return n==51&&!(scenario==24&&freed);}
static int resolve(void*u,const GscEntityRef*e,GscEntityExecutionCertificate*out,char*err,size_t n){
 if(!ScriptModelThreadCurrent(e,e->generation))return 0;
 memset(out,0,sizeof(*out));out->owner=*e;out->serial=e->generation;
 out->current=ScriptModelThreadCurrent;threadOwners++;return 1;
}
static int lookup(void*u,const char*a,const char*b,GscEntityRef*e,int*f,char*m,size_t n){abort();return 0;}
static int unusedPlayer(void*u,const GscPlayerNativeRequest*q,GscPlayerNativeResult*r,char*err,size_t n,int(*f)(void*),void*c){
 abort();return 0;
}
static int gate(void*u,uint64_t id,int t,int kind,int phase,int*on,char*e,size_t n){*on=0;return 1;}
static int console_emit_test(void*u,uint64_t id,int t,const GscConsoleEvent*v,char*e,size_t n){abort();return 0;}
static int fog(void*u,uint64_t id,int now,const GscFogEvent*e){abort();return 0;}
static int shell(void*u,uint64_t id,int now,const GscShellshockEvent*e,char*m,size_t n){abort();return 0;}
static int script(void*u,const char*path,GscSessionSource*src,char*err,size_t n){
 const char*text=NULL;
 static const char *entry[]={
  "main(){e=spawn(\"sound_blend\",(0,0,0)); e.origin=(2,3,7);"
  "e thread maps\\mixer::listen();level thread maps\\mixer::awaitspawn(e);"
  "level thread maps\\mixer::after(e);e thread maps\\mixer::fade(\"b\");wait 0.05;"
  "e notify(\"go\");e waittill(\"death\");level notify(\"after\");level waittill(\"stillhere\");"
  "r=spawn(\"script_origin\",(2,7,9));}",
  "main(){e=spawn(\"sound_blend\",(2,3,7));e thread maps\\mixer::fade(\"d\");wait 0.05;e notify(\"go\");e waittill(\"death\");r=spawn(\"script_origin\",(2,7,9));}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e setSoundBlend(\"b_low\",\"b\",-0.1);}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e setSoundBlend(\"b_low\",\"b\",1.01);}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e setSoundBlend(\"b_low\",42,1);}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e setSoundBlend(\"b_low\",\"b\",\"1\");}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e setSoundBlend(\"b_low\",\"b\");}",
  "main(){e=spawn(\"script_origin\",(0,0,0));e setSoundBlend(\"b_low\",\"b\",1);}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e setSoundBlend(\"b_low\",\"d\",1);}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e setSoundBlend(\"b_low\",\"b\",1);}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e setSoundBlend(\"b_low\",\"b\",1);}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e setSoundBlend(\"b_low\",\"b\",1);}"};
 static const char*cleanup[]={
  "main(){loader();r=spawn(\"script_origin\",(2,7,9));}"
  "loader(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::prune();}",
  "main(){for(i=0;i<6;i++){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::prune();}"
  "r=spawn(\"script_origin\",(2,7,9));}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e maps\\mixer::late();r=spawn(\"script_origin\",(2,7,9));}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e maps\\mixer::cancel();r=spawn(\"script_origin\",(2,7,9));}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e thread maps\\mixer::prune();}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e maps\\mixer::outer();r=spawn(\"script_origin\",(2,7,9));}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e maps\\mixer::again();r=spawn(\"script_origin\",(2,7,9));}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));x=e maps\\mixer::prune();r=spawn(\"script_origin\",(2,7,9));}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e maps\\mixer::alias(e);r=spawn(\"script_origin\",(2,7,9));}",
  "main(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::prune();wait 0.05;}",
  "main(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::later();r=spawn(\"script_origin\",(2,7,9));}",
  "main(){e=spawn(\"script_model\",(0,0,0));e local();r=spawn(\"script_origin\",(2,7,9));}"
  "local(){self delete();}",
  "main(){e=spawn(\"sound_blend\",(0,0,0));e maps\\mixer::stale();r=spawn(\"script_origin\",(2,7,9));}"};
 /* The receiver's own call is a statement in every case below.
  * Only statements with no expression continuation may drop self. */
 static const char *continuations[]={
  /* 28 and 29. The caller of invoker is awaiting a value. */
  "main(){x=invoker();r=spawn(\"script_origin\",(2,7,9));}"
  "invoker(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::prune();return 1;}",
  "main(){if(isdefined(invoker()))r=spawn(\"script_origin\",(2,7,9));}"
  "invoker(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::prune();return 1;}",
  /* 30. Even the direct parent has no result destination. */
  "main(){x=invoker();r=spawn(\"script_origin\",(2,7,9));}"
  "invoker(){loader();return 1;}"
  "loader(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::prune();}",
  /* 31. Only the now-stale caller alias is passed to isdefined. */
  "main(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::prune();"
  "if(!isdefined(e))r=spawn(\"script_origin\",(2,7,9));}",
  /* 32. The result destination of an inline thread is outside its stack. */
  "main(){x=thread invoker();if(!isdefined(x))r=spawn(\"script_origin\",(2,7,9));}"
  "invoker(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::prune();return 1;}",
  /* 33. Same slot, distinct generations. */
  "main(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::prune();"
  "r=spawn(\"script_origin\",(2,7,9));if(isdefined(e))r.origin=(2,1,0);}",
  /* 34. A death subscription registered by the caller is still binding. */
  "main(){e=spawn(\"script_model\",(0,0,0));e endon(\"death\");"
  "e maps\\mixer::prune();r=spawn(\"script_origin\",(2,7,9));}",
  /* 35. Calling the same invoker as a statement may continue. */
  "main(){invoker();r=spawn(\"script_origin\",(2,7,9));}"
  "invoker(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::prune();return 1;}",
  /* 36. A suspended continuation must still remember its result owner. */
  "main(){x=invoker();r=spawn(\"script_origin\",(2,7,9));}"
  "invoker(){e=spawn(\"script_model\",(0,0,0));e maps\\mixer::later();return 1;}"};
 if(!strcmp(path,"maps/leaving.gsc")){
  if(scenario>=28)text=continuations[scenario-28];
  else if(scenario<12)text=entry[scenario];
  else text=cleanup[scenario==23?9:scenario>=25?scenario-15:scenario>=21?0:scenario-12];
 }
 if(!strcmp(path,"maps/mixer.gsc"))
  text="prune(){self delete();}"
       "later(){wait 0.05;self delete();}"
       "stale(){self delete();return self;}"
       "late(){self delete();x=spawn(\"script_origin\",(0,0,0));}"
       "cancel(){self endon(\"death\");self delete();}"
       "outer(){self prune();}"
       "again(){while(1){self delete();}}"
       "alias(e){e delete();}"
       "fade(name){self endon(\"death\");a=name+\"_low\";self setSoundBlend(a,name,0);self waittill(\"go\");"
       "self setSoundBlend(a,name,0.25,99);wait 0.05;self setSoundBlend(a,name,1);wait 0.05;self delete();}"
  "listen(){level waittill(\"unrelated\");self setSoundBlend(\"late\",\"call\",1);}"
  "awaitspawn(e){e waittill(\"spawned\");e setSoundBlend(\"late\",\"call\",1);}"
  "after(e){level waittill(\"after\");level notify(\"stillhere\");}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void*u,const GscSessionSource*s){}
static int intercept(void*u,const GscLoopSoundRequest*q,char*err,size_t n,int(*current)(void*),void*ctx){
 int ok=GscLoopSoundPrepare(NULL,q,err,n,current,ctx);
 if(scenario==10)((GscLoopSoundRequest*)q)->fraction=0;
 return ok;
}
static int commit(void*u,const GscLoopSoundRequest*q,int publish,char*err,size_t n,int(*current)(void*),void*ctx){
 int ok=GscLoopSoundFinish(NULL,q,publish,err,n,current,ctx);
 if(scenario==11&&publish)((GscLoopSoundRequest*)q)->second[0]='x';
 return ok;
}
static void trial(int stack,int bad){
 char error[1024]={0};uint64_t id,generation;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,EntitySetOrigin,EntityValidate,EntitySpawn,EntitySpawnWithFlags};
 GscEntityAccessHost access={NULL,NULL,EntityGetOrigin,EntityGetAngles,unusedAngles};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,unusedPlayer};
 GscSessionShellshockHost shellshock={NULL,shell};
 GscMapExecutionCertificate map={51,cert};
 GscDeleteTransactionHost transaction={NULL,retire};
 GscEntityDeleteHost del={NULL,EntityDeleteInvoke};
 GscThreadEntityAuthorityHost authority={NULL,resolve};
 GscLoopSoundHost audio={NULL,intercept,commit};
 GscSession*s;int i,ok;
 init();controls.setorigin=EntitySetOrigin;scenario=bad;level.time=500;
 deathNotifies=delivered=freed=reads=releases=linked=threadOwners=0;
 memset(gscSoundIndices,0,sizeof(gscSoundIndices));
 memset(gscSoundOwners,0,sizeof(gscSoundOwners));
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,&shellshock,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d case=%d %s\n",#call,stack,bad,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r198_entity_operations(s,&del,error,sizeof(error)));
 MUST(gsc_session_select_r204_delete_transactions(s,&transaction,error,sizeof(error)));
 MUST(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 MUST(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
 MUST(gsc_session_select_r243_thread_entities(s,&authority,error,sizeof(error)));
 if(bad!=9)MUST(gsc_session_select_loop_sound(s,bad>=10?&audio:GscLoopSoundHostAPI(),error,sizeof(error)));
 ok=gsc_session_load(s,"maps/leaving.gsc",1,&id,error,sizeof(error));
 if(ok){
  if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
  ok=gsc_session_start(s,id,level.time,error,sizeof(error));
 }
 if(bad>=12){
  GscSessionSnapshot view;
  if(bad==23){
   MUST(ok&&freed==1&&deathNotifies==1);
   MUST(g_entities[SLOT].inuse&&g_entities[SLOT].s.origin[1]==17);
   MUST(gsc_session_snapshot(s,&view)&&view.active_threads==1);
  }else if(bad==24){
   MUST(freed==1&&deathNotifies==1&&!g_entities[SLOT].inuse);
   MUST(!ok?error[0]:gsc_session_snapshot(s,&view)&&!view.active_threads);
  }else if(bad==21||bad==22){
   MUST(!ok&&error[0]&&freed==0&&deathNotifies==(bad==22));
  }else{
   int count=bad==13?6:1;
   if(bad==25||bad==36){
    MUST(ok&&!freed&&gsc_session_snapshot(s,&view)&&view.active_threads==1);
    /* Exclusive advance positions the cursor at the next bucket. */
    for(int pass=0;pass<2;pass++){
    level.time+=50;
    MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
    MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
    MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
     if(!pass)MUST(!freed);
    }
   }
   MUST(ok&&deathNotifies==count&&freed==count);
   MUST(gsc_session_snapshot(s,&view)&&!view.active_threads);
   if(bad==12||bad==13||bad==25||bad==26||bad==31||bad==32||bad==33||bad==35){
    MUST(g_entities[SLOT].inuse&&g_entities[SLOT].classname&&!strcmp(g_entities[SLOT].classname,"script_origin"));
    MUST(g_entities[SLOT].s.origin[1]==7);
   }else MUST(!g_entities[SLOT].inuse);
  }
 }else if(bad<2){
  float fractions[]={0,.25f,1};int events=0;
  MUST(ok);
  for(i=0;i<6;i++){
   if(i){
    level.time+=50;
    MUST(gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error)));
    MUST(gsc_session_r237_run_current_bucket(s,id,generation,error,sizeof(error)));
    MUST(gsc_session_r237_advance_exclusive(s,id,generation,error,sizeof(error)));
   }
   G_Cod1GscLoopSoundFrame();
   if(delivered==events)continue;
   MUST(delivered==events+1&&last.live==(events<3));
   if(last.live){
    MUST(last.sound.channel==(unsigned)(bad?3:2)&&last.blend.fraction==fractions[events]);
    MUST(last.sound.origin[0]==2&&last.sound.origin[1]==3&&last.sound.origin[2]==7);
   }
   ++events;report(&last);
  }
  MUST(g_entities[SLOT].classname&&!strcmp(g_entities[SLOT].classname,"script_origin"));
  MUST(g_entities[SLOT].s.origin[1]==7&&g_entities[SLOT].s.number==SLOT&&last.generation<cod1EntityGeneration[SLOT]);
  MUST(events==4&&reads==2&&releases==2&&freed==1&&deathNotifies==1&&g_entities[SLOT].inuse&&threadOwners==(bad?1:2));
  GscSessionSnapshot view;
  MUST(gsc_session_snapshot(s,&view));
  if(view.active_threads)fprintf(stderr,"leftover waiters: %d\n",view.active_threads);
  MUST(!view.active_threads);
 }else{
  MUST(!ok&&error[0]&&!gscLoopSounds[SLOT].present&&!gscSoundIndices[1][0]);
  if(bad==11)MUST(!g_entities[SLOT].r.linked);
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 if(g_entities[SLOT].inuse)G_FreeEntity(g_entities+SLOT);
 MUST(G_Cod1LoopSoundMapCleanup());GscLoopDeliveryReset();
}
int main(void){
 int i,j;for(i=0;i<2;i++)for(j=0;j<37;j++)trial(i,j);
 puts("PASS 2 VM lanes preserve ancestor results, thread results, delayed calls and stale aliases");
 puts("PASS 2 VM lanes, terminal nested delete and repeated allocation, stale receivers and transaction failures");
 puts("PASS 2 VM lanes cancel event owner and suspended self, retain death and unrelated observers");
 puts("PASS 2 VM lanes, 4 linked GSC fades with notify, wait, endon, death, slot reuse and 20 refusals");
 return 0;
}
"""


def source():
    game = game_source()
    spawn = routine(GAME / "gsc_host/g_cod1_entity_host.c", "static int EntitySpawn( void *user,")
    game = game.replace('"a,g/first take.wav', '"b_low,g/first take.wav').replace('"c,g/low.wav', '"d_low,g/low.wav')
    for signature in ("EntityGetPose(", "EntityGetOrigin(", "EntityGetAngles("):
        spawn += routine(GAME / "gsc_host/g_cod1_entity_host.c", "static int " + signature)
    return game + spawn + TEST


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--asan", action="store_true")
    flags = ["/Od", "/fsanitize=address", "/Zi"] if parser.parse_args().asan else ["/O2"]
    with tempfile.TemporaryDirectory() as work:
        path = Path(work)
        stage(path)
        headers(path)
        (path / "test.c").write_text(source(), encoding="utf-8")
        subprocess.run(["cl", "/nologo", "/W3", "/MT", "/std:c11", "/fp:precise", "/Gy", "/Gw", *flags,
                        "/D_CRT_SECURE_NO_WARNINGS", "/Isrc/game", "/Isrc/game/cod1_gsc",
                        "/I", GAME, "/I", ROOT / "src/game", "/I", ROOT / "src/qcommon",
                        "test.c", "src/game/cod1_gsc/gsc_fixture.c", "src/game/cod1_gsc/gsc_session.c",
                        "src/game/cod1_gsc/gsc_native_imports.c",
                        "/link", "/opt:ref", "/incremental:no", "/stack:8388608"], cwd=path, check=True)
        subprocess.run([path / "test.exe"], cwd=path, check=True)


if __name__ == "__main__":
    main()
