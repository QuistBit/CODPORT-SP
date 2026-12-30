#include "../cod1_gsc/gsc_declaration_namespace.h"
/* Independent declared-leaf metadata. No Actor/turret bank or playback grant.
 * VFS bytes and the validated root are owned only within one guarded query. */
static int gscDeclarationLengthBusy,gscDeclarationLengthCancelled;
typedef struct {
 GscSession*session;uint64_t id,epoch;int now,count,checking,cancelled;
 const GscAnimationLengthRequest*input;GscAnimationLengthRequest copy;
 int(*current)(void*);void*context;
}GscDeclarationLengthLease;
static int GscDeclarationLengthOverlap(const void*a,size_t na,const void*b,size_t nb){
 uintptr_t x=(uintptr_t)a,y=(uintptr_t)b;return a&&b&&na&&nb&&(x<=y?y-x<na:y-x<nb);
}
static int GscDeclarationLengthPrivate(const void*p,size_t n){
 return GscDeclarationLengthOverlap(p,n,&gscDeclarationLengthBusy,sizeof(gscDeclarationLengthBusy))||GscDeclarationLengthOverlap(p,n,&gscDeclarationLengthCancelled,sizeof(gscDeclarationLengthCancelled));
}
static int GscDeclarationLengthScope(const GscDeclarationLengthLease*l){
 return !l->cancelled&&gscDeclarationLengthBusy&&!gscDeclarationLengthCancelled&&gscTestBusy&&!gscTestStopRequested&&
  l->session&&l->session==gscTestSession&&l->id&&l->id==gscTestId&&l->epoch==G_Cod1EntityMapEpoch()&&
  !level.spawning&&!level.restarted&&l->now==level.time&&l->count==level.num_entities&&
  gsc_session_is_running(l->session,l->id)&&!memcmp(l->input,&l->copy,sizeof(l->copy));
}
static int GscDeclarationLengthCurrent(GscDeclarationLengthLease*l){int ok;
 if(!GscDeclarationLengthScope(l))return 0;if(l->checking){l->cancelled=1;return 0;}l->checking=1;
 ok=GscCampaignProgramCurrent(l->epoch)&&GscDeclarationLengthScope(l)&&l->current(l->context)==1&&GscDeclarationLengthScope(l);
 l->checking=0;return ok;
}
static int GscDeclarationLengthQuery(void*user,const GscAnimationLengthRequest*input,GscAnimationLengthReply*out,char*error,size_t cap,int(*current)(void*),void*context){
 GscDeclarationLengthLease l;GscAnimationLengthReply reply;fileHandle_t file=0;void*bytes=NULL;c1ar14Root_t*root=NULL;
 char path[80];size_t i;int length,got,ok=0;
 if(gscDeclarationLengthBusy){gscDeclarationLengthCancelled=1;return 0;}
 if(!input||!out||!current||(cap&&!error)||GscDeclarationLengthPrivate(input,sizeof(*input))||GscDeclarationLengthPrivate(out,sizeof(*out))||GscDeclarationLengthPrivate(error,cap)||
  GscDeclarationLengthOverlap(input,sizeof(*input),out,sizeof(*out))||GscDeclarationLengthOverlap(input,sizeof(*input),error,cap)||GscDeclarationLengthOverlap(out,sizeof(*out),error,cap))return 0;
 memset(&l,0,sizeof(l));l.session=gscTestSession;l.id=gscTestId;l.epoch=G_Cod1EntityMapEpoch();l.now=level.time;l.count=level.num_entities;l.input=input;l.copy=*input;l.current=current;l.context=context;
 if(user!=l.session||!l.epoch||!l.copy.runtime_identity||!l.copy.ordinal||l.copy.flags||!memchr(l.copy.tree,0,64)||!l.copy.tree[0]||!memchr(l.copy.name,0,64)||!l.copy.name[0])return 0;
 for(i=0;l.copy.name[i];i++){unsigned char c=l.copy.name[i];if(!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_'))return 0;}
 Com_sprintf(path,sizeof(path),"xanim/%s",l.copy.name);gscDeclarationLengthBusy=1;gscDeclarationLengthCancelled=0;
 if(!GscDeclarationLengthCurrent(&l))goto done;
 length=trap_FS_FOpenFile(path,&file,FS_READ);
 if(!GscDeclarationLengthCurrent(&l)||length<=0||(size_t)length>C1AR14_CLIP_LIMIT||!file)goto done;
 bytes=COD1_GSC_VFS_CALLOC((size_t)length,1);if(!bytes||!GscDeclarationLengthCurrent(&l))goto done;
 got=trap_FS_ReadCount(bytes,length,file);if(!GscDeclarationLengthCurrent(&l))goto done;
 trap_FS_FCloseFile(file);file=0;
 if(got!=length||!GscDeclarationLengthCurrent(&l)||!C1AR14_DecodeMetadata(bytes,(size_t)length,&root)||!GscDeclarationLengthCurrent(&l))goto done;
 if(root->intervals>4095||!root->fps||root->fps>120)goto done;
 reply.frames=root->intervals;reply.fps=root->fps;
 if(!GscDeclarationLengthCurrent(&l))goto done;*out=reply;ok=1;
done:
 if(file)trap_FS_FCloseFile(file);
 COD1_GSC_VFS_FREE(bytes);C1AR14_Free(root);gscDeclarationLengthBusy=0;
 if(!ok)GscTestError(error,cap,"declared XAnim metadata unavailable or query owner retired");return ok;
}
static int GscTestSelectDeclarationLength(char*error,size_t cap){
 GscDeclarationAnimationLengthSelection selection;memset(&selection,0,sizeof(selection));
 selection.host.user=gscTestSession;selection.host.query=GscDeclarationLengthQuery;
 selection.profile.precision_bits=53;selection.profile.rounding=GSC_FLOAT_ROUND_NEAREST;
 return gsc_session_select_declaration_animation_length(gscTestSession,&selection,error,cap);
}
