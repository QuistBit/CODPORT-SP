"""Player method versus origin field through Session, GAME, packing and link tail."""
from run_campaign_entity_knob_test import routine
from run_campaign_player_link_test import GAME, TEST, source as link_source, main as run, span


HOST = r"""
static int EntityValidate(void *u,const GscEntityRef *q){return G_Cod1EntitySameAllocation(q);}
#define G_Cod1ItemLifecycleOwns(...) 0
#define G_Cod1ItemLifecycleSetOrigin(...) (abort(),0)
#define G_Cod1ScriptHealthOwner(...) (abort(),0)
#define G_Cod1ScriptHealthPose(...) (abort(),0)
#ifndef G_Cod1BspHealthStatus
#define G_Cod1BspHealthStatus(...) (abort(),0)
#define G_Cod1BspHealthPose(...) (abort(),0)
#endif
#define G_Cod1TurretFactorySetOrigin(...) (abort(),0)
#define G_Cod1VehicleOriginField(...) (abort(),0)
#define G_Cod1SoundBlendCurrent(...) (abort(),0)
#define EntityBrushOrigin(...) (abort(),0)
#undef C1SM_ScriptHull
#define C1SM_ScriptHull(...) (abort(),0)
#define EntityDiagnosticsEnabled() 0
#define G_Cod1PathTriggerRelink(...) (abort(),0)
void G_Cod1TriggerUse(gentity_t *a,gentity_t *b,gentity_t *c){abort();}
void G_Cod1TriggerMultipleTouch(gentity_t *a,gentity_t *b,trace_t *c){abort();}
"""

CASES = r"""
static int script(void *u,const char *path,GscSessionSource *src,char *error,size_t n){
 const char *text=NULL;
 if(!strcmp(path,"maps/trip.gsc"))
    text="main(){p=getent(\"p\",\"targetname\");m=getent(\"m\",\"targetname\");maps\\vehicle::ride(p,m);}";
 if(!strcmp(path,"maps/vehicle.gsc"))
    text=scenario ? "ride(p,m){p.origin=(4.25,2.5,30.125);}" :
      "ride(p,m){p setorigin((4.25,2.5,30.125));p playerlinkto(m,\"tag_test\",(1,1,1));}";
 if(!text)return 0;
 src->data=text;src->size=strlen(text);src->token=NULL;return 1;
}
static void release(void *u,const GscSessionSource *src){}

static void setup(void){
 playerState_t *ps=&g_clients->ps;
 init();badLink=0;cod1PlayerLifeActivity=cod1PlayerLife->activity;
 ps->velocity[0]=23.25f;ps->commandTime=471;ps->pm_time=53;
 ps->viewangles[0]=13.75f;ps->eFlags=EF_NODRAW;
 ps->events[0]=11;ps->eventParms[0]=19;ps->eventSequence=1;
 ps->groundEntityNum=37;
 g_entities->s.origin[0]=197;g_entities->r.linkcount=6;
 /* A local tag at (4,0,0) on this parent gives the exact method input. */
 g_entities[CAR].r.currentOrigin[0]=0.25f;
 g_entities[CAR].r.currentOrigin[1]=2.5f;
 g_entities[CAR].r.currentOrigin[2]=30.125f;
}

static void trip(int stack,int field){
 char error[1024]={0};uint64_t id;
 GscSessionHost source={1,NULL,script,release,fog};
 GscEntityHost entities={NULL,lookup,EntitySetOrigin,valid};
 GscEntityAccessHost access={0};
 GscEntityControlHost controls={0};
 GscSessionConsoleHost console={NULL,gate,console_emit_test,console_emit_test};
 GscPlayerNativeHost p={NULL,player};
 GscMapExecutionCertificate map={51,cert};
 GscSession *s;playerState_t *ps=&g_clients->ps,before;gentity_t *e=g_entities;
 C1PlayerLinkRead stale;float feet[3],method[3];vec3_t second={13,12,11};
 setup();scenario=field;before=*ps;assert(Cod1LinkPlayerRead(&man,&stale));
 controls.setorigin=EntityControlSetOrigin;controls.setorigin_field=EntityControlOriginField;
 access.getorigin=EntityGetOrigin;
 s=gsc_session_create_with_dynamic_randomfloat(&source,&entities,&access,&controls,
   NULL,NULL,NULL,NULL,NULL,NULL,&console,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,
   NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,NULL,error,sizeof(error));
 #define MUST(call) do{if(!(call)){fprintf(stderr,"%s mode=%d field=%d %s\n",#call,stack,field,error);abort();}}while(0)
 MUST(s&&gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 MUST(gsc_session_select_root_map(s,&map,error,sizeof(error)));
 MUST(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 MUST(gsc_session_select_entity_links(s,G_Cod1EntityLinkHost(),error,sizeof(error)));
 MUST(gsc_session_load(s,"maps/trip.gsc",1,&id,error,sizeof(error)));
 if(stack)MUST(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 MUST(gsc_session_start(s,id,level.time,error,sizeof(error)));
 MUST(!Cod1LinkPlayerCurrent(&stale)&&cod1PlayerLife->activity==2);
 MUST(EntityGetOrigin(NULL,&man,feet,error,sizeof(error)));
 MUST(EntityOriginMethod(NULL,&man,method,error,sizeof(error)));
 MUST(!memcmp(feet,method,sizeof(feet))&&feet[0]==4.25f&&feet[1]==2.5f);
 MUST(!memcmp(e->s.pos.trBase,e->r.currentOrigin,12)&&e->s.origin[0]==197);
 if(field){
  MUST(!memcmp(ps,&before,sizeof(before))&&e->s.pos.trType==TR_STATIONARY);
  MUST(e->r.currentOrigin[2]==54.125f&&feet[2]==30.125f&&updates==1&&!reads);
  MUST(!G_Cod1EntityLinkPlayerBound(&man));
 }else{
  C1EntityLink edge=cod1EntityLinks[0];
  MUST(!updates&&e->r.linkcount==6&&e->s.pos.trType==TR_INTERPOLATE);
  MUST(e->s.apos.trType==TR_INTERPOLATE&&e->s.apos.trBase[0]==13.75f&&!e->r.currentAngles[0]);
  MUST(ps->origin[2]==55.125f&&feet[2]==31.125f&&!memcmp(ps->origin,e->r.currentOrigin,12));
  MUST(ps->eFlags==(EF_NODRAW^EF_TELEPORT_BIT)&&e->s.eFlags==ps->eFlags);
  MUST(ps->commandTime==471&&ps->pm_time==53&&ps->velocity[0]==23.25f);
  MUST(e->s.groundEntityNum==37&&e->s.eventSequence==1&&e->s.events[0]==11&&e->s.eventParms[0]==19);
  MUST(ps->oldEventSequence==1&&G_Cod1EntityLinkPlayerBound(&man)&&edge.named&&edge.local[11]==1);
  MUST(EntitySetOrigin(NULL,&man,second,error,sizeof(error)));
  MUST(!updates&&!memcmp(&edge,cod1EntityLinks,sizeof(edge))&&ps->eFlags==EF_NODRAW);
  MUST(e->s.eventSequence==1&&ps->origin[2]==36&&!ps->cod1LinkMode);
  g_entities[CAR].r.currentOrigin[0]+=10;g_entities[CAR].r.currentOrigin[2]+=2.5f;
  level.time+=50;level.framenum++;
  MUST(G_Cod1PlayerLinkEndFrame(e)&&updates==1&&ps->cod1LinkMode==1);
  MUST(ps->origin[0]==14.25f&&ps->origin[1]==2.5f&&ps->origin[2]==57.625f);
 }
 MUST(gsc_session_destroy(s,error,sizeof(error)));
 #undef MUST
}

static void refusals(void){
 char why[256]={0};vec3_t v={1,2,3};gentity_t *e=g_entities;
 for(int k=0;k<14;k++){
  GscEntityRef q=man;gentity_t before;playerState_t old;
  setup();v[2]=3;
  switch(k){
   case 0:q.generation++;break;
   case 1:q.epoch++;break;
   case 2:cod1PlayerLife->receipt.completion=0;break;
   case 3:g_clients->sess.sessionTeam=TEAM_SPECTATOR;break;
   case 4:g_clients->pers.connected=CON_DISCONNECTED;break;
   case 5:g_clients->ps.persistant[PERS_SPAWN_COUNT]++;break;
   case 6:g_clients->ps.clientNum=1;break;
   case 7:g_clients->ps.mins[2]=NAN;break;
   case 8:v[2]=INFINITY;break;
   case 9:e->tagParent=g_entities+CAR;break;
   case 10:e->r.svFlags|=SVF_BOT;break;
   case 11:e->client=g_clients+1;break;
   case 12:level.restarted=1;break;
   case 13:cod1PlayerLife->link.revision=0;break;
  }
  before=*e;old=g_clients->ps;
  assert(!EntityControlSetOrigin(NULL,&q,v,why,sizeof(why))&&why[0]);
  assert(!memcmp(&before,e,sizeof(before))&&!memcmp(&old,&g_clients->ps,sizeof(old))&&!updates);
  level.restarted=0;
 }
 setup();assert(!G_Cod1PlayerSetOrigin(&dummy,v,1));
 assert(!G_Cod1PlayerSetOrigin(&man,NULL,1));
 assert(!G_Cod1PlayerSetOrigin(&cod1PlayerLife->born,v,1));
 e->r.linked=0;
 assert(EntityControlOriginField(NULL,&man,v,why,sizeof(why))&&!updates&&e->r.currentOrigin[2]==27);
 setup();badLink=1;
 assert(!EntityControlOriginField(NULL,&man,v,why,sizeof(why))&&updates==1);
 assert(!cod1PlayerLife->receipt.completion&&g_clients->ps.origin[2]==24);
 setup();g_clients->ps.mins[2]=-18.5f;
 assert(EntitySetOrigin(NULL,&man,v,why,sizeof(why))&&g_clients->ps.origin[2]==22.5f);
}

int main(void){
 refusals();
 for(int s=0;s<2;s++){
  trip(s,0);trip(s,1);
  printf("PASS mode=%d player setorigin, packing, preserved binding, raw field and lifetime refusals\n",s);
 }
 return 0;
}
"""


def source():
    host = GAME / "gsc_host/g_cod1_entity_host.c"
    life = GAME / "g_cod1_player_lifetime.inc"
    bg = GAME / "bg_misc.c"
    link = link_source().split("static int lookup(")[0]
    link = link.replace(span(link, "void G_SetOrigin(", "void G_SetAngle("),
                        routine(GAME / "g_utils.c", "void G_SetOrigin( gentity_t *ent,"))
    link = link.replace("void trap_LinkEntity(", "static int badLink;\nvoid trap_LinkEntity(")
    link = link.replace("updates++;e->r.linked=1;",
                        "updates++;e->r.linked=1;if(badLink)e->client->ps.persistant[PERS_SPAWN_COUNT]++;")
    assert "if(badLink)" in link
    return "\n".join([
        link, HOST,
        routine(bg, "static void BG_CopyPlayerEventRing("),
        routine(bg, "void BG_PlayerStateToEntityState("),
        routine(life, "void G_Cod1PlayerLifetimeActivity("),
        routine(life, "int G_Cod1PlayerSetOrigin("),
        routine(host, "static int EntitySetOrigin("),
        routine(host, "static int EntityGetPose("),
        routine(host, "static int EntityGetOrigin("),
        routine(host, "static int EntityOriginMethod("),
        routine(host, "static int EntityTriggerOriginEligible("),
        routine(host, "static int EntityControlSetOrigin("),
        routine(host, "static int EntityControlOriginField("),
        span(TEST, "static int lookup(", "static int script("),
        span(TEST, "static void init(void)", "static void trial("),
        CASES,
    ])


if __name__ == "__main__":
    run(source)
