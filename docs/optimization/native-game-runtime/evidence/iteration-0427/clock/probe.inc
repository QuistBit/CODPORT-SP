/* Stop at the actual GAME clock predicate. Never fabricate a link. */
static struct {int time;} level;
static int cod1EntityLinkCancelled;
static int EntityLinkMap(void){return 1;}
#include "context.inc"
void G_Printf(const char*fmt,...){(void)fmt;}
static int testChild(void*u,const GscEntityTreeRequest*q,char*e,size_t c,GscEntityTreeCurrent cur,void*p){fputs("unexpected tree association\n",stderr);exit(7);}
static int testParent(void*u,const GscEntityTreeRequest*q,char*e,size_t c,GscEntityTreeCurrent cur,void*p){abort();}
static int seen,clockOK,logical,origin,mode;
static int (*last)(void*);
static void*lastToken;
static int observe(void*u,const GscEntityLinkRequest*q,char*e,size_t cap,int(*cur)(void*),void*p){
 GscSession*s=u;
 CHECK(cur(p)&&s->view.origin_host_ms==origin&&q->now_ms==level.time&&q->child.slot==145);
 if(last)CHECK(!last(lastToken));
 last=cur;lastToken=p;
 if(mode==3)CHECK(q->operation==GSC_ENTITY_UNLINK);
 else CHECK(q->operation==(seen?GSC_ENTITY_LINK_ATTACH:GSC_ENTITY_LINK_CHECK)&&q->parent.slot==144);
 logical=s->view.logical_ms;clockOK=EntityLinkContext(q,cur,p);++seen;
 if(!clockOK){snprintf(e,cap,"clock mismatch");return 0;}
 if(mode==1){((GscEntityLinkRequest*)q)->now_ms++;return 1;}
 if(mode==2){map_live=0;return 1;}
 if(mode==3){snprintf(e,cap,"end of read-only probe");return 0;}
 if(q->operation==GSC_ENTITY_LINK_CHECK)return 1;
 CHECK(q->explicit_offsets==1&&!strcmp(q->tag,"probe_tag")&&q->origin[1]==2&&q->angles[2]==6);
 snprintf(e,cap,"end of read-only probe");return 0;
}
static void run(void){
 GscSession*s=make();CHECK(s);
 GscSessionMapAnimationSelection selection={0};
 GscPlayerNativeHost p={NULL,player};GscEntityTreeHost host={s,testChild,testParent};
 GscEntityLinkHost barrier={s,observe};
 uint64_t id=0,generation=0;map_live=1;
 CHECK(gsc_session_select_r198_execution(s,&p,error,sizeof(error)));
 selection.map_certificate.receipt=77;selection.map_certificate.current=map;
 CHECK(gsc_session_select_root_map(s,&selection.map_certificate,error,sizeof(error)));
 CHECK(gsc_session_select_r237_frame_buckets(s,error,sizeof(error)));
 CHECK(gsc_session_select_r243_thread_start(s,error,sizeof(error)));
 selection.names.count=2;
 strcpy(selection.names.names[0],"generic_human");strcpy(selection.names.names[1],"animation_rig_parachute");
 for(int n=0;n<2;++n){
  FILE*f=fopen(n?"../../iteration-0418/other.atr":"../../iteration-0418/human.atr","rb");CHECK(f);
  selection.catalogs[n].atr_bytes=atr[n];selection.catalogs[n].atr_size=fread(atr[n],1,sizeof(atr[n]),f);CHECK(feof(f));fclose(f);
 }
 CHECK(gsc_session_select_map_animation_namespace(s,&selection,error,sizeof(error)));
 CHECK(gsc_session_select_entity_tree(s,&host,error,sizeof(error)));
 CHECK(gsc_session_select_entity_links(s,&barrier,error,sizeof(error)));
 strcpy(source,"#using_animtree(\"generic_human\");\nmain(){wait 0.05; a=getent(\"actor\",\"targetname\"); b=getent(\"model\",\"targetname\"); a linkto(b,\"probe_tag\",(1,2,3),(4,5,6));}");
 if(mode==3)strcpy(strstr(source,"a linkto"),"a unlink();}");
 CHECK(gsc_session_prepare_program(s,"diagnostic/tree.gsc",1,&id,error,sizeof(error)));
 uint64_t token=gsc_session_prepared_program_identity(s,id);
 GscActorCatalogView early=gsc_runtime_actor_catalog_view(NULL,s->animation_namespace_catalogs[0],token,selection.map_certificate);
 CHECK(early.program==token&&token&&early.source&&early.declared==2077&&!early.instance&&!early.definition);
 CHECK(!gsc_session_map_actor_catalog_view(s,id,89,selection.map_certificate,0).program);
 CHECK(gsc_session_prepare_runtime(s,id,error,sizeof(error)));
 if(backend)CHECK(gsc_session_select_stack_vm(s,id,error,sizeof(error)));
 GscActorCatalogView ready=gsc_runtime_actor_catalog_view(s->runtime,s->animation_namespace_catalogs[0],token,selection.map_certificate);
 CHECK(ready.program==early.program&&ready.source==early.source&&ready.declared==early.declared&&ready.nodes&&ready.instance&&ready.space&&ready.definition);
 CHECK(!gsc_runtime_actor_catalog_view(s->runtime,s->animation_namespace_catalogs[1],token,selection.map_certificate).program);
 CHECK(!gsc_runtime_actor_catalog_view(s->runtime,s->animation_namespace_catalogs[0],token+1,selection.map_certificate).program);
 CHECK(!gsc_session_map_actor_catalog_view(s,id,89,selection.map_certificate,1).program);
 GscMapExecutionCertificate foreign={78,map};
 CHECK(!gsc_runtime_actor_catalog_view(s->runtime,s->animation_namespace_catalogs[0],token,foreign).program);
 char why[256]={0};
 GscAnimationCatalog*other=gsc_animation_catalog_parse("generic_human",atr[0],selection.catalogs[0].atr_size,why,sizeof(why));CHECK(other);
 CHECK(!gsc_runtime_actor_catalog_view(s->runtime,other,token,selection.map_certificate).program);
 gsc_animation_catalog_free(other);
 seen=0;logical=-1;level.time=origin;
 CHECK(gsc_session_start(s,id,origin,error,sizeof(error)));
 for(int i=1;i<=3&&!seen;i++){
  level.time=origin+50*i;
  int ok=gsc_session_r237_frame_begin(s,id,level.time,&generation,error,sizeof(error));
  if(ok)ok=gsc_session_r237_frame_phase_slice(s,id,generation,0,NULL,error,sizeof(error));
  if(ok)ok=gsc_session_r237_frame_phase_slice(s,id,generation,1,NULL,error,sizeof(error));
  CHECK(seen?!ok:ok==1);
 }
 fprintf(stderr,"backend=%d origin=%d logical=%d host=%d clockOK=%d calls=%d\n",backend,origin,logical,level.time,clockOK,seen);
 CHECK(seen==(mode?1:2)&&logical==100&&level.time-origin==logical&&clockOK==1);
 CHECK(last&&!last(lastToken));
 if(mode==0||mode==3)CHECK(strstr(error,"end of read-only probe"));
 map_live=1;
 printf("mode=%d backend=%d origin=%d sourceMatched=1 declared=%u compiled=%u logical=%d host=%d clock=%d callbacks=%d\n",mode,backend,origin,ready.declared,ready.nodes,logical,level.time,clockOK,seen);
 CHECK(gsc_session_destroy(s,NULL,0));
}
int main(void){
 for(backend=0;backend<2;backend++)for(scenario=0;scenario<2;scenario++){
  origin=scenario?17000:0;for(mode=0;mode<4;mode++)run();
 }
 return 0;
}
