#include "../cod1_gsc/gsc_declaration_namespace.h"
#include "../../qcommon/cod1_actor_root14.h"
#include "../../qcommon/cod1_animation_start_pose14.h"
/* Sample phase zero and, for cycle displacement, phase one of the same leaf. */
static int gscDeclarationPoseBusy,gscDeclarationPoseCancelled;
typedef struct {
 GscSession*session;uint64_t id,epoch;int now,count,checking,cancelled;
 const GscStartOriginRequest*input;GscStartOriginRequest copy;
 int(*current)(void*);void*context;
}GscDeclarationPoseLease;
static int GscDeclarationPoseOverlap(const void*a,size_t na,const void*b,size_t nb){
 uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;return a&&b&&na&&nb&&(x<=y?y-x<na:y-x<nb);
}
static int GscDeclarationPosePrivate(const void*p,size_t n){
 return GscDeclarationPoseOverlap(p,n,&gscDeclarationPoseBusy,sizeof(gscDeclarationPoseBusy))||GscDeclarationPoseOverlap(p,n,&gscDeclarationPoseCancelled,sizeof(gscDeclarationPoseCancelled));
}
static int GscDeclarationPoseScope(const GscDeclarationPoseLease*l){
 return !l->cancelled&&gscDeclarationPoseBusy&&!gscDeclarationPoseCancelled&&gscTestBusy&&!gscTestStopRequested&&
  l->session&&l->session==gscTestSession&&l->id&&l->id==gscTestId&&l->epoch==G_Cod1EntityMapEpoch()&&
  !level.spawning&&!level.restarted&&l->now==level.time&&l->count==level.num_entities&&
  gsc_session_is_running(l->session,l->id)&&!memcmp(l->input,&l->copy,sizeof(l->copy));
}
static int GscDeclarationPoseCurrent(GscDeclarationPoseLease*l){int ok;
 if(!GscDeclarationPoseScope(l))return 0;if(l->checking){l->cancelled=1;return 0;}l->checking=1;
 ok=GscCampaignProgramCurrent(l->epoch)&&GscDeclarationPoseScope(l)&&l->current(l->context)==1&&GscDeclarationPoseScope(l);
 l->checking=0;return ok&&!l->cancelled;
}
static int GscDeclarationPoseQuery(void*user,const GscStartOriginRequest*input,GscStartOriginReply*out,char*error,size_t cap,int(*current)(void*),void*context){
 GscDeclarationPoseLease l;GscStartOriginReply reply;c1ar14Sample_t sample;
 fileHandle_t file=0;void*bytes=NULL;c1ar14Root_t*root=NULL;char path[80];size_t i;int length,got,ok=0;
 if(gscDeclarationPoseBusy){gscDeclarationPoseCancelled=1;return 0;}
 if(!input||!out||!current||(cap&&!error)||GscDeclarationPosePrivate(input,sizeof(*input))||GscDeclarationPosePrivate(out,sizeof(*out))||GscDeclarationPosePrivate(error,cap)||
    GscDeclarationPoseOverlap(input,sizeof(*input),out,sizeof(*out))||GscDeclarationPoseOverlap(input,sizeof(*input),error,cap)||GscDeclarationPoseOverlap(out,sizeof(*out),error,cap))return 0;
 memset(&l,0,sizeof(l));l.session=gscTestSession;l.id=gscTestId;l.epoch=G_Cod1EntityMapEpoch();l.now=level.time;l.count=level.num_entities;l.input=input;l.copy=*input;l.current=current;l.context=context;
 if(user!=l.session||!l.epoch||!l.copy.runtime_identity||!l.copy.catalog_identity||!l.copy.ordinal||l.copy.flags||
    (l.copy.query_kind<1||l.copy.query_kind>3)||l.copy.now_ms!=l.now||!memchr(l.copy.tree,0,64)||!l.copy.tree[0]||!memchr(l.copy.name,0,64)||!l.copy.name[0])return 0;
 for(i=0;l.copy.name[i];i++){unsigned char c=l.copy.name[i];if(!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_'))return 0;}
 Com_sprintf(path,sizeof(path),"xanim/%s",l.copy.name);gscDeclarationPoseBusy=1;gscDeclarationPoseCancelled=0;
 if(!GscDeclarationPoseCurrent(&l))goto done;
 length=trap_FS_FOpenFile(path,&file,FS_READ);
 if(!GscDeclarationPoseCurrent(&l)||length<=0||(size_t)length>C1AR14_CLIP_LIMIT||!file)goto done;
 bytes=COD1_GSC_VFS_CALLOC((size_t)length,1);if(!bytes||!GscDeclarationPoseCurrent(&l))goto done;
 got=trap_FS_ReadCount(bytes,length,file);if(!GscDeclarationPoseCurrent(&l))goto done;
 trap_FS_FCloseFile(file);file=0;
 if(got!=length||!GscDeclarationPoseCurrent(&l)||!C1AR14_DecodeMetadata(bytes,(size_t)length,&root)||
    !C1AR14_SampleRaw(root,0,&sample)||!GscDeclarationPoseCurrent(&l))goto done;
 if(l.copy.query_kind==3){
  c1ar14Sample_t end;
  if(!C1AR14_SampleRaw(root,1,&end)||
     !C1ASP14_Cycle(l.copy.angles,sample.translation,end.translation,reply.vector))goto done;
 }else if(!C1ASP14_Query(l.copy.query_kind,l.copy.origin,l.copy.angles,sample.q2,sample.translation,reply.vector))goto done;
 if(!GscDeclarationPoseCurrent(&l))goto done;
 *out=reply;ok=1;
done:
 if(file)trap_FS_FCloseFile(file);COD1_GSC_VFS_FREE(bytes);C1AR14_Free(root);gscDeclarationPoseBusy=0;
 if(!ok)GscTestError(error,cap,"declared XAnim start pose unavailable or owner retired");return ok;
}
static int GscTestSelectDeclarationStartPose(char*error,size_t cap){
 GscStartOriginHost host={gscTestSession,GscDeclarationPoseQuery};
 return gsc_session_select_declaration_start_pose(gscTestSession,&host,error,cap);
}
