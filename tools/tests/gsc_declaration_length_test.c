/* Whole production VM/Session and actual GAME metadata query/clip decoder.
 * Early authority/VFS endpoints are fixtures. Original XAnim stays private. */
#define GSC_GAME_DECLARATION_PROVIDER_MAIN inherited_game_provider_main
#include "gsc_game_declaration_provider_test.c"
static unsigned char*length_clip;static unsigned length_frames,length_fps;
static void length_case(int stack,int k,unsigned pc,unsigned rc){
 Trial t;GscDeclarationAnimationLengthSelection selection;GscSessionSnapshot snap;int selected,ok,expected;
 init(&t,"declaration_length",stack?"stack":"legacy","length");
 gp_fault=k==10?21:k;gp_opens=gp_closes=gp_reads=gp_allocs=gp_frees=gp_file=gp_resources=0;gp_nested=-1;
 gp_clip=length_clip;gscTestSession=t.session;gscTestId=0;gscTestMapEpoch=G_Cod1EntityMapEpoch();gscTestBusy=1;gscTestPreparingEarly=0;gscTestStopRequested=0;gscTestEntityMode=43;
 memset(&level,0,sizeof(level));level.num_entities=1;g_gametype.integer=GT_SINGLE_PLAYER;
 strcpy(gp_expected,"*");strcpy(gscTestEarlyProgram.declarationTrees,gp_expected);
 if(k==16)fill(&t,8);
 strcpy(t.atr[k==16?7:0],"ladder_climbup\n");t.input.catalogs[k==16?7:0].atr_size=strlen(t.atr[k==16?7:0]);
 source(&t,k==16?"#using_animtree(\"fixture_h\"); main(){report(getanimlength(%ladder_climbup));}":k==12?"#using_animtree(\"fixture_a\"); main(){wait 0.05; report(getanimlength(%ladder_climbup));}":k==14?"#using_animtree(\"fixture_a\"); main(){report(getanimlength(\"ladder_climbup\"));}":"#using_animtree(\"fixture_a\"); main(){a=%ladder_climbup;report(getanimlength(a));}");
 check(select_new(&t,&t.input,t.error,sizeof(t.error)),"copied declaration selection");
 memset(&selection,0,sizeof(selection));selection.host.user=t.session;selection.host.query=GscDeclarationLengthQuery;selection.profile.precision_bits=pc;selection.profile.rounding=rc;
 if(k==13){selection.profile.precision_bits=25;check(!gsc_session_select_declaration_animation_length(t.session,&selection,t.error,sizeof(t.error)),"invalid explicit profile refused without consuming selector");selection.profile.precision_bits=pc;}
 selected=gsc_session_select_declaration_animation_length(t.session,&selection,t.error,sizeof(t.error));check(selected,"real independent Session duration selection");
 selection.host.query=NULL;selection.profile.precision_bits=25;
 check(!gsc_session_select_map_source_float(t.session,t.error,sizeof(t.error)),"duration grants no map arithmetic");
 check(prepare(&t,stack),"real Program/Runtime prepared");gscTestId=t.id;t.phase=3;
 if(k==11)t.live=0;
 ok=t.started=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));
 if(k==12&&ok){t.phase=4;level.time=50;t.advanced=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));ok=t.advanced;}
 if(k==15&&ok){
  uint64_t old=t.id;check(gsc_session_unload(t.session,t.id,t.error,sizeof(t.error)),"public unload retains selected duration profile");
  check(!gsc_session_advance(t.session,old,50,t.error,sizeof(t.error)),"old Session ID cannot resume unloaded state");
  check(prepare(&t,stack),"reload constructs fresh runtime namespace");gscTestId=t.id;t.phase=3;
  ok=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));check(t.outputs==2&&t.values[0]==t.values[1],"reloaded profile returns same original duration");
 }
 expected=k==0||k==12||k==13||k==15||k==16;
 check(ok==expected&&t.outputs==(expected?(k==15?2:1):0),"actual native duration completion/refusal");
 check(gp_file==0&&gp_allocs==gp_frees&&gp_closes==gp_opens-(k==2?1:0),"owned file/bytes balanced, including retirement");
 check(t.reads==t.releases&&gsc_session_snapshot(t.session,&snap),"public source lifetime/snapshot");
 printf("LENGTH_CASE {\"backend\":\"%s\",\"case\":%d,\"pc\":%u,\"rc\":%u,\"success\":%s,\"outputs\":%d,\"bits\":%u,\"frames\":%u,\"fps\":%u,\"opens\":%d,\"closes\":%d,\"allocations\":%d,\"frees\":%d}\n",stack?"stack":"control",k,pc,rc,ok?"true":"false",t.outputs,t.outputs?t.values[0]:0,length_frames,length_fps,gp_opens,gp_closes,gp_allocs,gp_frees);
 check(gsc_session_destroy(t.session,t.error,sizeof(t.error)),"Session destroyed");active=NULL;
}
int main(int argc,char**argv){FILE*f;long n;c1ar14Root_t*root=NULL;int stack,k,p,rc,cases=0;static const unsigned pcs[]={24,53,64};
 if(argc!=2)return 2;f=fopen(argv[1],"rb");check(f&&!fseek(f,0,SEEK_END)&&(n=ftell(f))>0&&!fseek(f,0,SEEK_SET),"private original XAnim");length_clip=malloc((size_t)n);check(length_clip&&fread(length_clip,1,(size_t)n,f)==(size_t)n&&!fclose(f),"owned private clip read");gp_clip_bytes=(size_t)n;
 check(C1AR14_Decode(length_clip,(size_t)n,&root),"production XAnim decoder");length_frames=root->intervals;length_fps=root->fps;C1AR14_Free(root);
 for(stack=0;stack<2;stack++){
  for(p=0;p<3;p++)for(rc=0;rc<4;rc++){length_case(stack,0,pcs[p],(unsigned)rc);cases++;}
  for(k=2;k<17;k++){length_case(stack,k,53,0);cases++;}
 }
 free(length_clip);printf("LENGTH_RESULT {\"status\":\"passed\",\"cases\":%d,\"actual_GAME_query_and_decoder\":true,\"genuine_GAME_authority\":false}\n",cases);return 0;
}
