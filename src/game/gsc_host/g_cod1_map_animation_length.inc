#include "../../qcommon/cod1_animation_start_pose14.h"
#include "../../qcommon/cod1_actor_root14.h"
static int GscMapResourceRead(const char*path,size_t limit,void**out,size_t*outSize,int*absent,char*error,size_t size){
 if(absent)*absent=0;
 fileHandle_t file=0;int length,got;void*bytes;*out=NULL;*outSize=0;
 if(!GscTestModuleReadCurrent())return 0;
 length=trap_FS_FOpenFile(path,&file,FS_READ);
 if(absent&&length==-1&&!file&&GscTestModuleReadCurrent())*absent=1;
 if(length<=0||!file||(size_t)length>limit){if(file)trap_FS_FCloseFile(file);return 0;}
 bytes=COD1_GSC_VFS_CALLOC((size_t)length,1);if(!bytes){trap_FS_FCloseFile(file);return 0;}
 got=trap_FS_ReadCount(bytes,length,file);trap_FS_FCloseFile(file);
 if(got!=length||!GscTestModuleReadCurrent()){COD1_GSC_VFS_FREE(bytes);GscTestError(error,size,"map animation full VFS read refused");return 0;}
 *out=bytes;*outSize=length;return 1;
}
/* GetAnimLength, start pose and cycle offset share the exact leaf
 * bindings of this Runtime. Decode a clip once, before script execution.
 * Distinct trees can refer to the same clip without sharing a lookup key. */
#define GSC_MAP_LENGTH_CAPACITY 4096u
typedef struct {
 GscAnimationLengthRequest request;
 GscAnimationLengthReply value;
 c1ar14Sample_t start;
 float endTranslation[3];
 int sampled,sampledEnd;
}GscMapLengthRow;
typedef struct {uint64_t epoch,serial,id,program;GscSession*session;unsigned count;GscMapLengthRow rows[GSC_MAP_LENGTH_CAPACITY];}GscMapLengthBank;
static GscMapLengthBank gscMapLengthBank;
static GscMapLengthBank*gscMapLengthStage;
static uint64_t gscMapLengthSerial;
static int gscMapLengthBusy,gscMapLengthCancelled;
static void GscMapLengthReset(void){if(gscMapLengthBusy)gscMapLengthCancelled=1;memset(&gscMapLengthBank,0,sizeof(gscMapLengthBank));}
static int GscMapLengthPrivate(const void*p,size_t n){return C1V14_Overlap(p,n,&gscMapLengthBank,sizeof(gscMapLengthBank))||C1V14_Overlap(p,n,&gscMapLengthStage,sizeof(gscMapLengthStage))||C1V14_Overlap(p,n,gscMapLengthStage,gscMapLengthStage?sizeof(*gscMapLengthStage):0)||C1V14_Overlap(p,n,&gscMapLengthSerial,sizeof(gscMapLengthSerial))||C1V14_Overlap(p,n,&gscMapLengthBusy,sizeof(gscMapLengthBusy))||C1V14_Overlap(p,n,&gscMapLengthCancelled,sizeof(gscMapLengthCancelled));}
static int GscMapLengthState(uint64_t epoch,GscSession*session,uint64_t id){return gscMapLengthBusy&&!gscMapLengthCancelled&&epoch&&epoch==gscTestMapEpoch&&session&&session==gscTestSession&&id&&id==gscTestId&&GscVehicleMapCurrent(epoch)&&GscTestModuleReadCurrent()&&gscMapLengthBusy&&!gscMapLengthCancelled&&epoch==gscTestMapEpoch&&session==gscTestSession&&id==gscTestId;}
static int GscMapLengthResources(char*error,size_t cap){
 GscMapLengthBank*stage=NULL;GscAnimationLengthRequest q,again;c1ar14Root_t*root=NULL;void*bytes=NULL;size_t length;char path[128];unsigned i,j,unique=0;uint64_t epoch,id,program;GscSession*session;int status,ok=0;
 if(gscMapLengthBusy){gscMapLengthCancelled=1;return 0;}if(gscMapLengthSerial==UINT64_MAX)return 0;
 epoch=G_Cod1EntityMapEpoch();session=gscTestSession;id=gscTestId;program=gsc_session_prepared_program_identity(session,id);if(!epoch||!program)return 0;
 stage=calloc(1,sizeof(*stage));if(!stage)return 0;gscMapLengthStage=stage;gscMapLengthBusy=1;gscMapLengthCancelled=0;
 stage->epoch=epoch;stage->session=session;stage->id=id;stage->program=program;
#define MAP_LENGTH_LOAD_CURRENT (GscMapLengthState(epoch,session,id)&&gsc_session_prepared_program_identity(session,id)==program)
 if(!MAP_LENGTH_LOAD_CURRENT)goto done;
 for(i=0;i<=GSC_MAP_LENGTH_CAPACITY;i++){
  memset(&q,0,sizeof(q));status=gsc_session_map_animation_metadata_request(session,id,i,&q);
  if(status==0)break;if(status!=1||i==GSC_MAP_LENGTH_CAPACITY||!q.runtime_identity||!q.ordinal||q.flags||!memchr(q.tree,0,64)||!memchr(q.name,0,64)||!q.tree[0]||!q.name[0])goto done;
  for(j=0;q.name[j];j++)if(!((q.name[j]>='a'&&q.name[j]<='z')||(q.name[j]>='A'&&q.name[j]<='Z')||(q.name[j]>='0'&&q.name[j]<='9')||q.name[j]=='_'))goto done;
  if(i&&q.runtime_identity!=stage->rows[0].request.runtime_identity)goto done;
  for(j=0;j<i;j++)if(!strcmp(q.name,stage->rows[j].request.name))break;
  stage->rows[i].request=q;
  if(j<i){
   stage->rows[i].value=stage->rows[j].value;
   stage->rows[i].start=stage->rows[j].start;
   stage->rows[i].sampled=stage->rows[j].sampled;
   stage->rows[i].sampledEnd=stage->rows[j].sampledEnd;
   memcpy(stage->rows[i].endTranslation,stage->rows[j].endTranslation,12);
  }
  else{
   Com_sprintf(path,sizeof(path),"xanim/%s",q.name);
   if(!MAP_LENGTH_LOAD_CURRENT||!GscMapResourceRead(path,C1AR14_CLIP_LIMIT,&bytes,&length,NULL,error,cap)||!MAP_LENGTH_LOAD_CURRENT||!C1AR14_DecodeMetadata(bytes,length,&root))goto done;
   stage->rows[i].value.frames=root->intervals;stage->rows[i].value.fps=root->fps;
   /* Independently usable metadata. A clip with no valid root sample
    * must still answer a length query, never supply a default pose. */
   stage->rows[i].sampled=C1AR14_SampleRaw(root,0,&stage->rows[i].start);
   if(stage->rows[i].sampled){
    c1ar14Sample_t end;
    stage->rows[i].sampledEnd=C1AR14_SampleRaw(root,1,&end);
    if(stage->rows[i].sampledEnd)memcpy(stage->rows[i].endTranslation,end.translation,12);
   }
   unique++;
   COD1_GSC_VFS_FREE(bytes);bytes=NULL;C1AR14_Free(root);root=NULL;
  }
  if(!MAP_LENGTH_LOAD_CURRENT||gsc_session_map_animation_metadata_request(session,id,i,&again)!=1||memcmp(&q,&again,sizeof(q)))goto done;
  stage->count=i+1;
 }
 if(!MAP_LENGTH_LOAD_CURRENT)goto done;
 stage->serial=++gscMapLengthSerial;gscMapLengthBank=*stage;ok=1;
 G_Printf("[Campaign] map animation length metadata ready: %u bindings, %u unique XAnim resources\n",stage->count,unique);
done:
#undef MAP_LENGTH_LOAD_CURRENT
 if(bytes)COD1_GSC_VFS_FREE(bytes);C1AR14_Free(root);free(stage);gscMapLengthStage=NULL;gscMapLengthBusy=0;
 if(!ok)GscTestError(error,cap,"map animation length resources unavailable or owner retired");return ok;
}
typedef struct {
 GscSession*session;
 uint64_t epoch,serial,id,program;
 unsigned count,index;
 int time;
 GscMapLengthRow row;
}GscMapClipRead;
static int GscMapClipOutputs(const void*in,size_t ni,void*out,size_t no,char*error,size_t cap){
 return in&&out&&(!cap||error)&&!GscMapLengthPrivate(in,ni)&&!GscMapLengthPrivate(out,no)&&
        !GscMapLengthPrivate(error,cap)&&!C1V14_Overlap(in,ni,out,no)&&
        !C1V14_Overlap(in,ni,error,cap)&&!C1V14_Overlap(out,no,error,cap);
}
static int GscMapClipBegin(const GscAnimationLengthRequest*q,GscMapClipRead*b){
 unsigned i;
 if(!q->runtime_identity||!q->ordinal||q->flags||!memchr(q->tree,0,64)||!memchr(q->name,0,64)||
    !gscMapLengthBank.epoch||!gscMapLengthBank.serial||!gscMapLengthBank.program||
    gscMapLengthBank.count>GSC_MAP_LENGTH_CAPACITY)return 0;
 for(i=0;i<gscMapLengthBank.count;i++)
  if(!memcmp(q,&gscMapLengthBank.rows[i].request,sizeof(*q)))break;
 if(i==gscMapLengthBank.count)return 0;
 b->index=i;b->count=gscMapLengthBank.count;b->time=level.time;
 b->epoch=gscMapLengthBank.epoch;b->serial=gscMapLengthBank.serial;
 b->session=gscMapLengthBank.session;b->id=gscMapLengthBank.id;
 b->program=gscMapLengthBank.program;b->row=gscMapLengthBank.rows[i];
 gscMapLengthBusy=1;gscMapLengthCancelled=0;
 return 1;
}
static int GscMapClipCurrent(const GscMapClipRead*b){
 return GscMapLengthState(b->epoch,b->session,b->id)&&gsc_session_is_running(b->session,b->id)&&
        level.time==b->time&&gscMapLengthBank.epoch==b->epoch&&gscMapLengthBank.serial==b->serial&&
        gscMapLengthBank.session==b->session&&gscMapLengthBank.id==b->id&&
        gscMapLengthBank.program==b->program&&gscMapLengthBank.count==b->count&&
        !memcmp(&gscMapLengthBank.rows[b->index],&b->row,sizeof(b->row));
}
static int GscMapLengthQuery(void*user,const GscAnimationLengthRequest*input,GscAnimationLengthReply*out,
    char*error,size_t cap,int(*current)(void*),void*context){
 GscMapClipRead b;GscAnimationLengthRequest q;int ok=0;
 (void)user;
 if(gscMapLengthBusy){gscMapLengthCancelled=1;return 0;}
 if(!current||!GscMapClipOutputs(input,sizeof(*input),out,sizeof(*out),error,cap))return 0;
 q=*input;if(!GscMapClipBegin(&q,&b))return 0;
#define MAP_LENGTH_CURRENT (GscMapClipCurrent(&b)&&!memcmp(input,&q,sizeof(q)))
 if(!MAP_LENGTH_CURRENT||current(context)!=1||!MAP_LENGTH_CURRENT)goto done;
 if(b.row.value.frames>4095||!b.row.value.fps||b.row.value.fps>120)goto done;
 if(current(context)!=1||!MAP_LENGTH_CURRENT)goto done;
 *out=b.row.value;ok=1;
done:
#undef MAP_LENGTH_CURRENT
 gscMapLengthBusy=0;if(!ok)GscTestError(error,cap,"map length resources or caller retired");return ok;
}
static const GscAnimationLengthHost gscMapLengthHost={NULL,GscMapLengthQuery};
