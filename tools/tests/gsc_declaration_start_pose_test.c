/* Actual VM/Session, GAME VFS query, C1AR sample0 and existing pose kernel.
 * Authored map/VFS leaves; original resource bytes remain private. */
#include "gsc_fixture.h"
static int PoseRecord(void*,const GscEntityRef*,const float[3],char*,size_t);
#define GSC_GAME_DECLARATION_PROVIDER_MAIN inherited_game_provider_main
#include "gsc_game_declaration_provider_test.c"
#include "../../src/game/gsc_host/g_cod1_declaration_start_pose.inc"
static unsigned char*poseClip;static c1ar14Sample_t poseSample;
static float poseValues[16][3];static int poseFault,poseCatalogReads,poseCatalogReleases;
static int PoseRecord(void*u,const GscEntityRef*r,const float v[3],char*error,size_t cap){
 Trial*t=u;int result=record(u,r,v,error,cap);if(result)memcpy(poseValues[t->outputs-1],v,3*sizeof(float));return result;
}
static int PoseWrapped(void*u,const GscStartOriginRequest*q,GscStartOriginReply*out,char*e,size_t n,int(*current)(void*),void*ctx){
 int ok=GscDeclarationPoseQuery(u,q,out,e,n,current,ctx);uint32_t nan=0x7fc00000;
 if(poseFault==9)memcpy(out->vector+1,&nan,4);
 if(poseFault==10)((GscStartOriginRequest*)q)->origin[0]+=1;
 return poseFault==11?2:ok;
}
static int PoseCatalogRead(void*u,const char*tree,GscSessionSource*out,char*e,size_t cap){
 Trial*t=active;(void)e;(void)cap;check(u==t->session&&!strcmp(tree,"fixture_a"),"automatic retained declaration name");
 out->data=t->atr[0];out->size=strlen(t->atr[0]);out->token=(void*)out->data;poseCatalogReads++;return 1;
}
static void PoseCatalogRelease(void*u,const GscSessionSource*s){check(u==active->session&&s->data==s->token,"owned automatic catalog lease");poseCatalogReleases++;}
static void PoseCase(int stack,int k,unsigned kind,unsigned pc,unsigned rc){
 Trial t;GscStartOriginHost host;GscDeclarationNamespaceProvider provider;char body[768];float expected[3],origin[3]={10,20,30},angles[3]={0,90,0};
 unsigned short oldCW,selectedCW,afterCW;uint32_t oldMX,selectedMX,afterMX;int ok=0,good,i;
 init(&t,"declaration_pose",stack?"stack":"control","pose");poseFault=k;poseCatalogReads=poseCatalogReleases=0;memset(poseValues,0,sizeof(poseValues));
 gp_fault=k==1?2:k==2?5:k==3?6:k==4?7:k==5?8:k==6?9:k==7?21:0;
 gp_opens=gp_closes=gp_reads=gp_allocs=gp_frees=gp_file=gp_resources=0;gp_nested=-1;gp_clip=poseClip;
 gscTestSession=t.session;gscTestId=0;gscTestMapEpoch=G_Cod1EntityMapEpoch();gscTestBusy=1;gscTestPreparingEarly=0;gscTestStopRequested=0;gscTestEntityMode=43;
 memset(&level,0,sizeof(level));level.num_entities=1;g_gametype.integer=GT_SINGLE_PLAYER;strcpy(gp_expected,"*");strcpy(gscTestEarlyProgram.declarationTrees,gp_expected);
 if(k==17)fill(&t,8);
 strcpy(t.atr[k==17?7:0],"ladder_climbup\n");t.input.catalogs[k==17?7:0].atr_size=strlen(t.atr[k==17?7:0]);
 if(k==14){strcpy(t.atr[0],"ladder_climbup { child }\n");t.input.catalogs[0].atr_size=strlen(t.atr[0]);}
 if(k==16){memset(&provider,0,sizeof(provider));provider.user=t.session;provider.read=PoseCatalogRead;provider.release=PoseCatalogRelease;provider.certificate=t.input.map_certificate;check(gsc_session_select_required_declarations(t.session,&provider,t.error,sizeof(t.error)),"automatic preparse declaration intake");}
 else check(select_new(&t,&t.input,t.error,sizeof(t.error)),"copied explicit declaration catalogs");
 host.user=t.session;host.query=PoseWrapped;
 if(k==18){GscStartOriginHost bad=host;bad.query=NULL;check(!gsc_session_select_declaration_start_pose(t.session,&bad,t.error,sizeof(t.error)),"missing provider retry");}
 if(k>=9&&k<=11)check(gsc_session_select_declaration_start_pose(t.session,&host,t.error,sizeof(t.error)),"diagnostic reply/mutation wrapper selection");
 else check(GscTestSelectDeclarationStartPose(t.error,sizeof(t.error)),"actual GAME selector");
 if(k==18)check(GscTestSelectDeclarationLength(t.error,sizeof(t.error)),"independent duration and pose coexist");
 check(!gsc_session_select_declaration_start_pose(t.session,&host,t.error,sizeof(t.error)),"duplicate leaves original provider intact");
 snprintf(body,sizeof(body),"#using_animtree(\"%s\"); main(){%s%se=getent(\"probe\",\"targetname\");e setorigin(%s((10,20,30),(0,90,0),%s));}",k==17?"fixture_h":"fixture_a",k==12?"wait 0.05;":"",k==18?"d=getanimlength(%ladder_climbup);":"",kind==1?"getstartOrigin":"getstartAngles",k==15?"\"ladder_climbup\"":"%ladder_climbup");
 source(&t,body);check(C1ASP14_Query(kind,origin,angles,poseSample.q2,poseSample.translation,expected),"reused already-qualified production kernel reference");
 __asm fnstcw oldCW
 __asm stmxcsr oldMX
 selectedCW=(unsigned short)((oldCW&~0x0f00u)|(pc==24?0:pc==53?0x0200:0x0300)|(rc<<10));selectedMX=(oldMX&~0x6000u)|(rc<<13);
 if(prepare(&t,stack)){
  gscTestId=t.id;t.phase=3;if(k==8)t.live=0;
  __asm fldcw selectedCW
  __asm ldmxcsr selectedMX
  ok=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));
  if(k==12&&ok){t.phase=4;level.time=50;ok=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));}
  if(k==13&&ok){uint64_t old=t.id;check(gsc_session_unload(t.session,t.id,t.error,sizeof(t.error)),"unload pose runtime");check(!gsc_session_advance(t.session,old,50,t.error,sizeof(t.error)),"stale pose Session id");check(prepare(&t,stack),"reload same copied pose provider");gscTestId=t.id;t.phase=3;ok=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));}
 }
 __asm fnstcw afterCW
 __asm stmxcsr afterMX
 __asm fldcw oldCW
 __asm ldmxcsr oldMX
 good=k==0||k==12||k==13||k==16||k==17||k==18;
 check(ok==good&&t.outputs==(good?(k==13?2:1):0),"typed pose completion/refusal");
 if(good){check(afterCW==selectedCW&&(afterMX&~0x3fu)==(selectedMX&~0x3fu),"caller precision/rounding controls preserved");for(i=0;i<t.outputs;i++)check(!memcmp(poseValues[i],expected,sizeof(expected)),"transport equals unchanged phase0/kernel output");}
 check(gp_allocs==gp_frees&&gp_closes==gp_opens-(k==1)&&!gp_file,"all owned XAnim buffers/handles closed");check(t.reads==t.releases&&poseCatalogReads==poseCatalogReleases,"source/catalog leases balanced");
 if(k==7)check(gp_nested==0,"Session reentry refused");if(k==16)check(poseCatalogReads==1,"one postlink catalog acquisition");
 printf("POSE_CASE {\"backend\":\"%s\",\"case\":%d,\"kind\":%u,\"pc\":%u,\"rc\":%u,\"success\":%s,\"outputs\":%d,\"allocations\":%d,\"frees\":%d}\n",stack?"stack":"control",k,kind,pc,rc,ok?"true":"false",t.outputs,gp_allocs,gp_frees);
 check(gsc_session_destroy(t.session,t.error,sizeof(t.error)),"pose Session destroyed");active=NULL;
}
static void PoseProgramOrders(void){
 GscProgram*g;GscModuleFloatArithmeticProfile profile;int reverse;
 memset(&profile,0,sizeof(profile));profile.precision_bits=53;profile.rounding=GSC_FLOAT_ROUND_NEAREST;
 for(reverse=0;reverse<2;reverse++){
  g=gsc_program_create_with_dynamic_randomfloat();check(g&&gsc_program_select_anim_data(g)&&gsc_program_capture_required_declarations(g),"independent pending Program namespace");
  if(reverse)check(gsc_program_select_declaration_animation_length(g,&profile)&&gsc_program_select_declaration_start_pose(g),"duration then pose Program selection");
  else check(gsc_program_select_declaration_start_pose(g)&&gsc_program_select_declaration_animation_length(g,&profile),"pose then duration Program selection");
  gsc_program_free(g);
 }
}
int main(int argc,char**argv){FILE*f;long n;c1ar14Root_t*root=NULL;int stack,k,cases=0;unsigned kind,p,rc;static const unsigned pcs[]={24,53,64};
 if(argc!=2)return 2;f=fopen(argv[1],"rb");check(f&&!fseek(f,0,SEEK_END)&&(n=ftell(f))>0&&!fseek(f,0,SEEK_SET),"private original XAnim");poseClip=malloc((size_t)n);check(poseClip&&fread(poseClip,1,(size_t)n,f)==(size_t)n&&!fclose(f),"owned XAnim read");gp_clip_bytes=(size_t)n;
 check(C1AR14_Decode(poseClip,(size_t)n,&root)&&C1AR14_SampleRaw(root,0,&poseSample),"actual original phase0 C1AR sample");C1AR14_Free(root);
 PoseProgramOrders();for(stack=0;stack<2;stack++){for(kind=1;kind<=2;kind++)for(p=0;p<3;p++)for(rc=0;rc<4;rc++){PoseCase(stack,0,kind,pcs[p],rc);cases++;}for(k=1;k<=18;k++){PoseCase(stack,k,1,53,0);cases++;}}
 free(poseClip);printf("POSE_RESULT {\"status\":\"passed\",\"cases\":%d,\"actual_GAME_query_and_decoder\":true,\"genuine_GAME_authority\":false}\n",cases);return 0;
}
