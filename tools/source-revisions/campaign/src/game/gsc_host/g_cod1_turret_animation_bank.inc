/* Registration-owned original MG42 actor/gun clips. Root decoder validates
 * the entire source blob. No ordinal, pose, phase or completion is invented. */
#include "../../qcommon/cod1_actor_root_group14.h"
#include "../../qcommon/cod1_actor_bone14.h"
#include "g_cod1_turret_clip_storage612.h"
static Cod1TurretClipTable cod1TurretClips;
static Cod1SealedTurretClips *cod1SealedTurretClips;
#define cod1TurretRoots (cod1TurretClips.roots)
#define cod1TurretGunRoots (cod1TurretClips.gunRoots)
#define cod1TurretBodies (cod1TurretClips.bodies)
#define cod1TurretGunBodies (cod1TurretClips.gunBodies)
static uint64_t cod1TurretBankEpoch,cod1TurretBankBusyEpoch;
static uint64_t cod1TurretProneEpoch;
/* The standing bank has no recovery channel. Keep the unshared prone
 * track under the same map lifetime, outside the two sealed families. */
static c1ar14Root_t *cod1TurretRecoverRoot;
static c1ab14Clip_t *cod1TurretRecoverBody;
/* Storage is immutable from TurretBankLoad's commit until reset.  The
 * inclusive extent can reject disjoint requests; overlap still requires the
 * original precise per-allocation check. Static bank fields are separate. */
typedef struct {uintptr_t lo,hi;} TurretClipExtent;
static TurretClipExtent cod1TurretExtent;
static int TurretClipRange(const void *p,size_t n,const void *owner,size_t bytes,TurretClipExtent *build){
 uintptr_t lo=(uintptr_t)owner,hi;
 if(!build)return ActorOverlap(p,n,owner,bytes);
 if(!owner||!bytes)return 0;
 hi=bytes-1>UINTPTR_MAX-lo?UINTPTR_MAX:lo+bytes-1;
 if(lo<build->lo)build->lo=lo;if(hi>build->hi)build->hi=hi;
 return 0;
}
static void TurretBankReset(void){int i,j;
 cod1TurretProneEpoch=0;
 C1AR14_Free(cod1TurretRecoverRoot);cod1TurretRecoverRoot=NULL;
 C1AB14_Free(cod1TurretRecoverBody);cod1TurretRecoverBody=NULL;
 cod1TurretExtent.lo=UINTPTR_MAX;cod1TurretExtent.hi=0;
 if(cod1SealedTurretClips){
  Cod1SealedTurretClips *old=cod1SealedTurretClips;
  cod1SealedTurretClips=NULL;memset(&cod1TurretClips,0,sizeof(cod1TurretClips));
  cod1TurretBankEpoch=cod1TurretBankBusyEpoch=0;TurretClipStorageFree(old);return;
 }
 for(i=0;i<2;i++){
  for(j=0;j<21;j++){C1AR14_Free(cod1TurretRoots[i][j]);cod1TurretRoots[i][j]=NULL;C1AB14_Free(cod1TurretBodies[i][j]);cod1TurretBodies[i][j]=NULL;}
  C1AR14_Free(cod1TurretGunRoots[i]);cod1TurretGunRoots[i]=NULL;C1AB14_Free(cod1TurretGunBodies[i]);cod1TurretGunBodies[i]=NULL;
 }
 cod1TurretBankEpoch=cod1TurretBankBusyEpoch=0;
}
static int TurretBodyRanges(const void *p,size_t n,const c1ab14Clip_t *c,TurretClipExtent *build){unsigned k;
 if(c && c->packedBytes)return TurretClipRange(p,n,c,c->packedBytes,build);
 if(!c)return 0;if(TurretClipRange(p,n,c,sizeof(*c),build))return 1;
 for(k=0;k<c->bones;k++){const c1ab14Bone_t *b=&c->bone[k];
  if(TurretClipRange(p,n,b->qi,b->nq*sizeof(*b->qi),build)||TurretClipRange(p,n,b->q,b->nq*sizeof(*b->q),build)||
     TurretClipRange(p,n,b->ti,b->nt*sizeof(*b->ti),build)||TurretClipRange(p,n,b->t,b->nt*sizeof(*b->t),build))return 1;
 }return 0;
}
static int TurretBodyPrivate(const void *p,size_t n,const c1ab14Clip_t *c){return TurretBodyRanges(p,n,c,NULL);}
static int TurretBankData(const void*p,size_t n,TurretClipExtent *build){int i,j;
 if(TurretBodyRanges(p,n,cod1TurretRecoverBody,build)||
    TurretClipRange(p,n,cod1TurretRecoverRoot,sizeof(c1ar14Root_t),build))return 1;
 for(i=0;i<2;i++){
  for(j=0;j<21;j++)if(TurretBodyRanges(p,n,cod1TurretBodies[i][j],build)||TurretClipRange(p,n,cod1TurretRoots[i][j],sizeof(c1ar14Root_t),build))return 1;
  if(TurretBodyRanges(p,n,cod1TurretGunBodies[i],build)||TurretClipRange(p,n,cod1TurretGunRoots[i],sizeof(c1ar14Root_t),build))return 1;
 }
 return 0;
}
static int TurretBankPrivate(const void *p,size_t n){uintptr_t start=(uintptr_t)p;
 if(ActorOverlap(p,n,&cod1SealedTurretClips,sizeof(cod1SealedTurretClips))||
    (cod1SealedTurretClips&&ActorOverlap(p,n,cod1SealedTurretClips,cod1SealedTurretClips->bytes)))return 1;
 if(ActorOverlap(p,n,&cod1TurretExtent,sizeof(cod1TurretExtent))||ActorOverlap(p,n,cod1TurretBodies,sizeof(cod1TurretBodies))||ActorOverlap(p,n,cod1TurretGunBodies,sizeof(cod1TurretGunBodies))||ActorOverlap(p,n,cod1TurretRoots,sizeof(cod1TurretRoots))||
    ActorOverlap(p,n,cod1TurretGunRoots,sizeof(cod1TurretGunRoots))||
    ActorOverlap(p,n,&cod1TurretBankEpoch,sizeof(cod1TurretBankEpoch))||
    ActorOverlap(p,n,&cod1TurretProneEpoch,sizeof(cod1TurretProneEpoch))||
    ActorOverlap(p,n,&cod1TurretRecoverRoot,sizeof(cod1TurretRecoverRoot))||
    ActorOverlap(p,n,&cod1TurretRecoverBody,sizeof(cod1TurretRecoverBody))||
    ActorOverlap(p,n,&cod1TurretBankBusyEpoch,sizeof(cod1TurretBankBusyEpoch)))return 1;
 if(cod1TurretBankEpoch && cod1TurretExtent.lo<=cod1TurretExtent.hi && p && n &&
    (start>cod1TurretExtent.hi || (start<cod1TurretExtent.lo && n<=cod1TurretExtent.lo-start)))return 0;
 return TurretBankData(p,n,NULL);
}
/* These tracks become immutable before publication. Keeping the track bytes with
 * their owner makes a single range check exact for the entire lifetime. */
static void *TurretCopyTrack(unsigned char **next,const void *src,size_t bytes){
    unsigned char *dst=*next;
    if(!bytes)return NULL;
    memcpy(dst,src,bytes);
    *next+=bytes;
    return dst;
}
static void TurretPackDecodedBody(c1ab14Clip_t **body){
    c1ab14Clip_t *src=*body,*packed;
    size_t bytes=sizeof(*src);
    unsigned i;
    unsigned char *next;
    if(!src || src->packedBytes)return;
    for(i=0;i<src->bones;i++){
        const c1ab14Bone_t *b=&src->bone[i];
        /* nq and nt were decoded from uint16_t. Every bone starts on a
         * four-byte boundary for its translation and quaternion samples. */
        size_t stride=b->nq*(sizeof(*b->q)+sizeof(*b->qi))+b->nt*(sizeof(*b->t)+sizeof(*b->ti));
        stride=(stride+3u)&~(size_t)3u;
        if(stride>SIZE_MAX-bytes)return;
        bytes+=stride;
    }
    packed=malloc(bytes);
    if(!packed)return; /* The decoder's allocations are already usable. */
    *packed=*src;
    next=(unsigned char *)(packed+1);
    for(i=0;i<src->bones;i++){
        const c1ab14Bone_t *b=&src->bone[i];
        c1ab14Bone_t *dst=&packed->bone[i];
        dst->t=TurretCopyTrack(&next,b->t,b->nt*sizeof(*b->t));
        dst->q=TurretCopyTrack(&next,b->q,b->nq*sizeof(*b->q));
        dst->ti=TurretCopyTrack(&next,b->ti,b->nt*sizeof(*b->ti));
        dst->qi=TurretCopyTrack(&next,b->qi,b->nq*sizeof(*b->qi));
        if(((uintptr_t)next&3u)!=0)next+=2;
    }
    packed->packedBytes=bytes;
    *body=packed;
    C1AB14_Free(src);
}
static int ActorPlacedFileCurrent(void);
/* The installed prone and standing gun tracks can have different names
 * but identical data. Only share the two gun channels after comparing
 * the complete VFS bytes that were used to decode this bank. */
static int TurretBankMatch(const char *name,const unsigned char *data,int bytes){
 fileHandle_t file=0;unsigned char *other=NULL;int match=0;
 int size=trap_FS_FOpenFile(name,&file,FS_READ);
 if(!file)return 0;
 if(size==bytes&&bytes>0&&(other=malloc(bytes))!=NULL){
  trap_FS_Read(other,bytes,file);
  match=!memcmp(data,other,bytes);
 }
 trap_FS_FCloseFile(file);free(other);return match;
}
static int TurretBankReadPair(const char *name,c1ar14Root_t **out,c1ab14Clip_t **body,uint64_t epoch,
 const char *alias,int *paired){
 fileHandle_t file=0;int bytes,ok=0;unsigned char *data;
 bytes=trap_FS_FOpenFile(name,&file,FS_READ);
 if(bytes<9||bytes>(int)C1AR14_CLIP_LIMIT||!file||epoch!=cod1EntityEpoch||!level.spawning||!ActorPlacedFileCurrent()){if(file)trap_FS_FCloseFile(file);return 0;}
 data=malloc(bytes);if(!data){trap_FS_FCloseFile(file);return 0;}
 trap_FS_Read(data,bytes,file);trap_FS_FCloseFile(file);
 if(alias&&paired&&*paired){
  if(epoch!=cod1EntityEpoch||!level.spawning||!cod1EntityActive||!ActorPlacedFileCurrent()){free(data);return 0;}
  *paired=TurretBankMatch(alias,data,bytes);
 }
 if(epoch==cod1EntityEpoch&&level.spawning&&cod1EntityActive&&ActorPlacedFileCurrent())ok=C1AB14_DecodePair(data,bytes,out,body);
 if(ok)TurretPackDecodedBody(body);
 free(data);return ok;
}
static int TurretBankRead(const char *name,c1ar14Root_t **out,c1ab14Clip_t **body,uint64_t epoch){
 return TurretBankReadPair(name,out,body,epoch,NULL,NULL);
}
static int TurretBankLoad(void){
 char prone[96];int paired=1;
 c1ar14Root_t *recoverRoot=NULL;
 c1ab14Clip_t *recoverBody=NULL;
 static const char *yaw[7]={"45left","30left","15left","forward","15right","30right","45right"};
 static const char *height[3]={"15down","level","15up"};
 static const char *role[2]={"aim","fire"};
 c1ar14Root_t *stage[2][21]={{0}},*gun[2]={0};c1ab14Clip_t *body[2][21]={{0}},*gunBody[2]={0};char path[128];uint64_t epoch=cod1EntityEpoch;int i,j,k,ok=0;
 if(epoch&&cod1TurretBankEpoch==epoch)return 1;
 if(!epoch||!level.spawning||!cod1EntityActive||cod1TurretBankBusyEpoch)return 0;
 cod1TurretBankBusyEpoch=epoch;
 for(i=0;i<2;i++){
  for(j=0;j<3;j++)for(k=0;k<7;k++){
   snprintf(path,sizeof(path),"xanim/standMG42gunner_%s_%s_%s",role[i],yaw[k],height[j]);
   if(!TurretBankRead(path,&stage[i][j*7+k],&body[i][j*7+k],epoch)||stage[i][j*7+k]->bones!=55||
      stage[i][j*7+k]->fps!=30||stage[i][j*7+k]->flags!=(unsigned)(i?3:2))goto done;
  }
  snprintf(path,sizeof(path),"xanim/standMG42gun_%s_foward",role[i]);
  snprintf(prone,sizeof(prone),"xanim/proneMG42gun_%s_forward_medium",role[i]);
  if(!TurretBankReadPair(path,&gun[i],&gunBody[i],epoch,prone,&paired)||gun[i]->bones!=9||gun[i]->fps!=30||gun[i]->flags!=(unsigned)(i?3:2))goto done;
 }
 if(paired&&(!TurretBankRead("xanim/proneMG42gun_recover_forward_medium",&recoverRoot,&recoverBody,epoch)||
    recoverRoot->bones!=9||recoverRoot->fps!=30||recoverRoot->flags!=2||recoverRoot->noteCount||
    !recoverRoot->intervals))paired=0;
 if(epoch!=cod1EntityEpoch||!level.spawning||!cod1EntityActive||cod1TurretBankBusyEpoch!=epoch||
    !ActorPlacedFileCurrent()||cod1TurretBankEpoch||cod1TurretRecoverBody||cod1TurretRecoverRoot)goto done;
 if(paired){
  cod1TurretRecoverRoot=recoverRoot;cod1TurretRecoverBody=recoverBody;
  recoverRoot=NULL;recoverBody=NULL;
 }
 memcpy(cod1TurretRoots,stage,sizeof(stage));memcpy(cod1TurretGunRoots,gun,sizeof(gun));
 memcpy(cod1TurretBodies,body,sizeof(body));memcpy(cod1TurretGunBodies,gunBody,sizeof(gunBody));
 cod1SealedTurretClips=TurretClipStorageCreate(&cod1TurretClips,epoch);
 if(cod1SealedTurretClips){
  cod1TurretClips=cod1SealedTurretClips->clips;
  G_Printf("[612 clip storage] sealed %u bytes for current map\n",(unsigned)cod1SealedTurretClips->bytes);
 }else{
  memset(body,0,sizeof(body));memset(gunBody,0,sizeof(gunBody));
  memset(stage,0,sizeof(stage));memset(gun,0,sizeof(gun));
 }
 cod1TurretExtent.lo=UINTPTR_MAX;cod1TurretExtent.hi=0;
 TurretBankData(NULL,0,&cod1TurretExtent);cod1TurretProneEpoch=paired?epoch:0;cod1TurretBankEpoch=epoch;ok=1;
done:
 C1AR14_Free(recoverRoot);C1AB14_Free(recoverBody);
 for(i=0;i<2;i++){for(j=0;j<21;j++){C1AR14_Free(stage[i][j]);C1AB14_Free(body[i][j]);}C1AR14_Free(gun[i]);C1AB14_Free(gunBody[i]);}
 if(cod1TurretBankBusyEpoch==epoch)cod1TurretBankBusyEpoch=0;
 return ok;
}
