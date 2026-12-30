/* R230 actual owned PCM voice streams. No RegisterSound cache/fallback.
 * Dedicated slot ownership is maintained until raw output drains. Alias
 * attenuation uses the established port curve; native curve parity is not claimed. */
#include "../game/bg_cod1_voice_stream.h"
#include "snd_cod1_stream_wav.h"
#include <limits.h>
#include <stdlib.h>
#include "snd_cod1_voice_pool.h"
_Static_assert((int)MAX_STREAMING_SOUNDS==SCV_LEGACY&&(int)C1V_AUTO_TRACKS==SCV_AUTO,"voice mixer bounds");
/* Leave room for one transient WAV open within the old nonmusic reader
 * count. Excess simultaneous voices own only their validated PCM span.
 * No global PCM cache and no artificial end-of-voice notification. */
enum { SCV_FILES=SCV_LEGACY-2, SCV_PCM_LIMIT=32*1024*1024 };
typedef struct {
 int active,draining,primed,effectiveRate,lastClock,outputRate,resultIndex;
 fileHandle_t file;
 cod1VoiceRequest request;
 SCVOutput *mix;
 unsigned char *source;
 unsigned sourceBytes,position;
} SCVTrack;
static SCVTrack scvTracks[SCV_CAPACITY+1];
static int scvUpper,scvFiles,scvCount;
static unsigned scvBytes;
extern int FS_Cod1VoiceOpen(const char *,fileHandle_t *,int *);
typedef struct {C1NIdentity identity;int status;} SCVResult;
static SCVResult scvResults[C1V_ENTITY_TRACKS+C1V_AUTO_TRACKS];
static C1VAutoStreams scvAuto;
/* A physical stream can be reused before CGAME polls the drain. Keep
 * independent results for auto events even on a single entity. */
static int SCV_ResultIndex(const C1NPacket *packet,int open){
 C1NIdentity id=C1N_PacketIdentity(packet);
 int i;
 if(packet->sound.channel==3)return (int)id.entity;
 i=open?C1V_AutoOpen(&scvAuto,&id):C1V_AutoFind(&scvAuto,&id);
 return i<0?-1:C1V_ENTITY_TRACKS+i;
}
static void SCV_ResetResults(void){
 memset(scvResults,0,sizeof(scvResults));
 memset(&scvAuto,0,sizeof(scvAuto));
}
static int SCV_Status(const C1NPacket *packet){
 int i=SCV_ResultIndex(packet,0);
 C1NIdentity id=C1N_PacketIdentity(packet);
 int status;
 if(i<0||memcmp(&id,&scvResults[i].identity,sizeof(id)))return -1;
 status=scvResults[i].status;
 if(packet->sound.channel!=3&&status<=0)C1V_AutoClose(&scvAuto,&id);
 return status;
}
static uint64_t scvRevision=1,scvIncarnation,scvEpoch,scvSequence;
static uint32_t scvModule;
/* GSC effects have their own scene epoch (often2); it is not the high32
 * module field used by the unrelated ambient event protocol. */
static uint64_t SCV_EffectsEpoch(void){uint64_t epoch=0;int at=cl.gameState.stringOffsets[CS_COD1_SCRIPT_EFFECTS];if(at<=0||at>(int)sizeof(cl.gameState.stringData)-COD1_SCRIPT_QUAKE_METADATA_CAPACITY)return 0;return CQ_DecodeMetadata(cl.gameState.stringData+at,&epoch)?epoch:0;}
static int scvBusy;
typedef struct {uint64_t revision,incarnation,epoch;uint32_t server;int clock,rate,mute,started;void *lock;fileHandle_t file;uint32_t position;} SCVLease;
static void SCV_Advance(void){if(scvRevision!=UINT64_MAX)++scvRevision;}
static int SCV_Reserved(int i){return i>0&&i<=scvUpper&&scvTracks[i].active;}
int S_Cod1VoiceMixerUpper(void){return scvUpper;}
const SCVOutput *S_Cod1VoiceMixerAt(int i){
 return SCV_Reserved(i)?scvTracks[i].mix:NULL;
}
static int SCV_SourceActive(const SCVTrack*t){
 return t->active&&t->mix&&t->mix->stream.file==t->file&&
   (t->file?!t->source:(t->source&&t->sourceBytes&&t->position<=t->sourceBytes));
}
static void SCV_CutEntity(int entity,int channel){
 int i;
 for(i=1;i<=scvUpper;i++)if(SCV_Reserved(i)){
  SCVOutput *v=scvTracks[i].mix;
  if(v->stream.entnum!=entity||(channel>=0&&v->stream.channel!=channel))continue;
  v->stream.kill=1;
  if(channel<0){v->end=0;ALab_ResetStream(SCV_LEGACY+i-1);}
 }
}
static SCVLease SCV_Lease(void){SCVLease l;l.revision=scvRevision;l.incarnation=scvIncarnation;l.server=CL_Cod1AmbientServerId();l.epoch=SCV_EffectsEpoch();l.clock=s_soundtime;l.rate=dma.speed;l.mute=snd.s_soundMute;l.started=snd.s_soundStarted;l.lock=crit;l.file=0;l.position=0;return l;}
static int SCV_Current(void *u){SCVLease *l=u;return l&&l->revision==scvRevision&&scvRevision!=UINT64_MAX&&l->incarnation==scvIncarnation&&l->server==CL_Cod1AmbientServerId()&&l->epoch&&l->epoch==SCV_EffectsEpoch()&&l->clock==s_soundtime&&l->rate==dma.speed&&l->mute==snd.s_soundMute&&l->started==snd.s_soundStarted&&l->lock==crit&&crit&&snd.s_soundStarted&&cls.state==CA_ACTIVE&&CL_Cod1AmbientAuthorityReady();}
/* The inherited ZIP backend aborts on nonzero seeks >=65536. Traverse the
 * original RIFF chunks through bounded sequential reads; only rewind at zero. */
static int SCV_Position(SCVLease *l,uint32_t at){unsigned char discard[8192];uint32_t n;if(!SCV_Current(l)||at>INT_MAX)return 0;if(at<l->position){if(FS_Seek(l->file,0,FS_SEEK_SET)<0||!SCV_Current(l))return 0;l->position=0;}while(l->position<at){n=at-l->position;if(n>sizeof(discard))n=sizeof(discard);if(FS_Read(discard,(int)n,l->file)!=(int)n||!SCV_Current(l))return 0;l->position+=n;}return 1;}
static int SCV_ReadAt(void *u,uint32_t at,void *out,size_t n){SCVLease *l=u;if(n>INT_MAX||!SCV_Position(l,at))return 0;if(FS_Read(out,(int)n,l->file)!=(int)n||!SCV_Current(l))return 0;l->position+=(uint32_t)n;return 1;}
static int SCV_Close(int i){
 SCVTrack old;
 uint64_t retired;
 if(!SCV_Reserved(i))return 1;
 old=scvTracks[i];
 scvResults[old.resultIndex].status=-1;
 memset(scvTracks+i,0,sizeof(*scvTracks));
 --scvCount;
 if(old.file)--scvFiles;
 scvBytes-=old.sourceBytes;
 while(scvUpper&&!scvTracks[scvUpper].active)--scvUpper;
 SCV_Advance();retired=scvRevision;
 free(old.source);free(old.mix);
 ALab_ResetStream(SCV_LEGACY+i-1);
 if(old.file){Sys_EndStreamedFile(old.file);FS_FCloseFile(old.file);}
 return retired==scvRevision&&retired!=UINT64_MAX;
}
static int SCV_ClearOwned(void){int i;SCV_Advance();for(i=1;i<=scvUpper;i++)if(!SCV_Close(i))return 0;return scvRevision!=UINT64_MAX;}
static void S_Cod1VoiceClear(void){int old=scvBusy;scvBusy=1;SCV_ClearOwned();scvBusy=old;}
void S_Cod1VoiceModuleReset(void){void *lock=crit;int old=scvBusy;uint64_t operation;scvBusy=1;SCV_Advance();operation=scvRevision;if(lock)Sys_EnterCriticalSection(lock);if(operation==scvRevision&&SCV_ClearOwned()){scvIncarnation=scvEpoch=scvSequence=0;scvModule=0;SCV_ResetResults();}if(lock)Sys_LeaveCriticalSection(lock);scvBusy=old;}
static int SCL_DisplaceLoop(const cod1VoiceRequest *r);
int S_Cod1VoiceStream(const struct cod1VoiceRequest_s *input){
 cod1VoiceRequest r;SCVLease lease;C1VFile io;C1VPCM pcm;streamingSound_t pending;fileHandle_t file=0;int i,index=0,replace=0,length,duration=-1,rate,resultIndex;uint64_t after;void *lock;
 SCVOutput *mix=NULL;
 unsigned char *source=NULL;
 int begun=0,retain=0;
#ifdef COD1_VOICE_TRACE
 extern int FS_Cod1VoiceProbeFree(void);
 const char *why="lease";
 int voices=0,automatic=0,ambient=0,loops=0,legacy=0,music=0,freeSlots=0,bytes=0;
 int vfsBefore=-1,vfsAfter=-1,readers=0,owned=0,memory=0,rawBytes=0,otherFree=0;
#define SCV_TRACE_STAGE(label) (why=(label))
#else
#define SCV_TRACE_STAGE(label) ((void)0)
#endif
 if(!input)return -1;r=*input;if(!C1V_RequestValid(&r)||!crit||!snd.s_soundStarted||cls.state!=CA_ACTIVE||!CL_Cod1AmbientAuthorityReady())return -1;
 if(r.operation!=C1V_STREAM_RESET&&(r.incarnation!=scvIncarnation||r.packet.sound.epoch!=scvEpoch||(r.packet.sound.epoch!=SCV_EffectsEpoch()||scvModule!=CL_Cod1AmbientServerId())))return -1;
 if(r.operation==C1V_STREAM_RESET){int previous=scvBusy;uint64_t operation;if(r.incarnation<=scvIncarnation||r.packet.sound.epoch!=SCV_EffectsEpoch())return -1;lock=crit;scvBusy=1;SCV_Advance();operation=scvRevision;Sys_EnterCriticalSection(lock);if(operation==scvRevision&&SCV_ClearOwned()){scvIncarnation=r.incarnation;scvEpoch=r.packet.sound.epoch;scvModule=CL_Cod1AmbientServerId();scvSequence=0;SCV_ResetResults();duration=0;}operation=scvRevision;Sys_LeaveCriticalSection(lock);if(operation!=scvRevision)duration=-1;scvBusy=previous;return duration;}
 if(scvBusy||(r.operation==C1V_STREAM_PLAY&&(snd.s_soundMute||dma.speed<=0)))return -1;
 scvBusy=1;lock=crit;lease=SCV_Lease();Sys_EnterCriticalSection(lock);if(!SCV_Current(&lease))goto done;
 if(r.operation==C1V_STREAM_STATUS){
  duration=SCV_Status(&r.packet);
  goto done;
 }
 if(r.operation==C1V_STREAM_STOP){
  for(i=1;i<=scvUpper;i++)if(SCV_Reserved(i)&&
      !memcmp(&scvTracks[i].request.packet,&r.packet,sizeof(r.packet))){
   if(SCV_Close(i))duration=0;
   break;
  }
  /* A stop may arrive between drain and the next status query. */
  if(r.packet.sound.channel!=3)SCV_Status(&r.packet);
  goto done;
 }
 if(r.packet.sound.channel==3){
  for(i=1;i<=scvUpper;i++)if(SCV_Reserved(i)&&
      scvTracks[i].request.packet.sound.channel==3&&
      scvTracks[i].request.packet.sound.entity==r.packet.sound.entity){replace=i;break;}
 }
#ifdef COD1_VOICE_TRACE
 vfsBefore=FS_Cod1VoiceProbeFree();
#endif
 SCV_TRACE_STAGE("sequence");
 if(r.packet.sound.sequence<=scvSequence)goto done;
 SCV_TRACE_STAGE("displace");
 if(r.packet.sound.channel==3&&(!SCL_DisplaceLoop(&r)||!SCV_Current(&lease)))goto done;
 SCV_TRACE_STAGE("capacity");
 index=replace;
 if(!index){
  for(i=1;i<=SCV_CAPACITY&&SCV_Reserved(i);i++){}
  if(i>SCV_CAPACITY)goto done;
  index=i;
 }
 SCV_TRACE_STAGE("open");
 if(r.packet.sound.channel==5){
  char localPath[COD1_SS_PATH_BYTES];
  /* Use the same validated virtual-file PCM conversion as other MP3
   * streams. The request keeps the original filename for STOP/status. */
  if(!S_Cod1MusicPath(r.packet.sound.path,localPath,sizeof(localPath))||!SCV_Current(&lease))goto done;
  length=FS_Cod1VoiceOpen(localPath,&file,&retain);
 }else length=FS_Cod1VoiceOpen(r.packet.sound.path,&file,&retain);
#ifdef COD1_VOICE_TRACE
 bytes=length;
#endif
 lease.file=file;
 if(!file||length<44||!SCV_Current(&lease))goto done;
 SCV_TRACE_STAGE("inspect");
 io.user=&lease;io.current=SCV_Current;io.read_at=SCV_ReadAt;if(!C1V_Inspect(&io,(uint32_t)length,&pcm)||!SCV_Current(&lease))goto done;
 SCV_TRACE_STAGE("duration");
 rate=(int)((double)pcm.rate*r.packet.sound.pitch+0.5);duration=C1V_Duration(&pcm,rate);if(duration<=0||duration>C1N_MAX_DURATION_MS){duration=-1;goto done;}
 SCV_TRACE_STAGE("position");
 if(!SCV_Position(&lease,pcm.offset)||!SCV_Current(&lease)){duration=-1;goto done;}
 memset(&pending,0,sizeof(pending));pending.file=file;pending.info.format=1;pending.info.channels=pcm.channels;pending.info.width=pcm.width;pending.info.rate=pcm.rate;pending.info.samples=pcm.frames;pending.samples=pcm.frames;pending.entnum=r.packet.sound.entity;pending.channel=r.packet.sound.channel==3?CHAN_VOICE:r.packet.sound.channel==5?CHAN_LOCAL:CHAN_AUTO;Q_strncpyz(pending.name,r.packet.sound.path,sizeof(pending.name));
 /* Build the next stream privately. No current channel is consumed
  * for a failed read, a refused allocation or an unsupported WAV. */
 SCV_TRACE_STAGE("ring-allocation");
 mix=calloc(1,sizeof(*mix));
 if(!mix)goto fail;
 SCV_TRACE_STAGE("begin");
 Sys_BeginStreamedFile(file,0x10000);begun=1;
 if(!SCV_Current(&lease))goto fail;
 if(!retain||scvFiles>=SCV_FILES){
  SCV_TRACE_STAGE("owned-allocation");
  if(pcm.bytes>SCV_PCM_LIMIT-scvBytes||!(source=malloc(pcm.bytes)))goto fail;
  SCV_TRACE_STAGE("owned-read");
  if(Sys_StreamedRead(source,1,(int)pcm.bytes,file)!=(int)pcm.bytes||!SCV_Current(&lease))goto fail;
  SCV_TRACE_STAGE("owned-close");
  Sys_EndStreamedFile(file);begun=0;
  FS_FCloseFile(file);file=0;pending.file=0;
  if(!SCV_Current(&lease))goto fail;
 }
 SCV_TRACE_STAGE("replace");
 if(replace){
  after=scvRevision;
  if(!SCV_Close(replace)||scvRevision!=after+1)goto fail;
  lease.revision=scvRevision;
 }
 if(!SCV_Current(&lease))goto fail;
 SCV_TRACE_STAGE("result");
 resultIndex=SCV_ResultIndex(&r.packet,1);
 if(resultIndex<0)goto fail;
 {
  SCVTrack*t=scvTracks+index;
  t->resultIndex=resultIndex;t->mix=mix;t->source=source;
  t->sourceBytes=source?pcm.bytes:0;
  t->active=1;t->file=file;t->request=r;t->effectiveRate=rate;
  t->lastClock=s_soundtime;t->outputRate=dma.speed;
  mix->stream=pending;mix->end=s_soundtime;
  if(file)++scvFiles;
  scvBytes+=t->sourceBytes;
  ++scvCount;
  if(index>scvUpper)scvUpper=index;
  scvSequence=r.packet.sound.sequence;
  scvResults[resultIndex].identity=C1N_PacketIdentity(&r.packet);
  scvResults[resultIndex].status=1;
  file=0;begun=0;mix=NULL;source=NULL;
 }
 goto done;
 fail:
 duration=-1;
 done:
 if(begun)Sys_EndStreamedFile(file);
 if(file)FS_FCloseFile(file);
 free(source);free(mix);
#ifdef COD1_VOICE_TRACE
 if(r.operation==C1V_STREAM_PLAY){
  if(duration>0)why="play";
  music=streamingSounds[0].file!=0;
  for(i=1;i<MAX_STREAMING_SOUNDS;i++){
   if(SCA_Reserved(i))ambient++;
   else if(SCL_Reserved(i))loops++;
   else if(streamingSounds[i].file)legacy++;
   else otherFree++;
  }
  for(i=1;i<=scvUpper;i++)if(SCV_Reserved(i)){
   ++voices;
   if(scvTracks[i].request.packet.sound.channel!=3)++automatic;
  }
  freeSlots=SCV_CAPACITY-voices;
  readers=scvFiles;memory=(int)scvBytes;
  rawBytes=voices*(int)sizeof(mix->raw);
  owned=duration>0&&SCV_Reserved(index)&&scvTracks[index].source!=NULL;
  vfsAfter=FS_Cod1VoiceProbeFree();
 }
#endif
 after=scvRevision;Sys_LeaveCriticalSection(lock);
 if(after!=scvRevision){duration=-1;SCV_TRACE_STAGE("revision");}
 scvBusy=0;
#ifdef COD1_VOICE_TRACE
 if(r.operation==C1V_STREAM_PLAY)
  Com_Printf("[R227 ENGINE] owner=%u gen=%u seq=%llu ch=%u reason=%s slot=%d replace=%d duration=%d bytes=%d slots=%d voices=%d auto=%d ambient=%d loops=%d legacy=%d free=%d music=%d owned=%d readers=%d pcmBytes=%d rawBytes=%d vfsBefore=%d vfsAfter=%d legacyFree=%d\n",
   r.packet.sound.entity,r.packet.generation,(unsigned long long)r.packet.sound.sequence,r.packet.sound.channel,
   why,index,replace,duration,bytes,SCV_CAPACITY,voices,automatic,ambient,loops,legacy,freeSlots,music,
   owned,readers,memory,rawBytes,vfsBefore,vfsAfter,otherFree);
#endif
#undef SCV_TRACE_STAGE
 return duration;
}
/* Native444B30 scans active/paused voices for alias master35; native444DCD
 * and444E6F cap only slave36 after distance gain, before channel/global gain.
 * Check stream zero separately from the independently leased voices. */
static int SCV_MasterActive(void){int i;
#ifdef C1S_MUSIC_MASTER_READER
 if(S_Cod1MusicMasterActive())return 1;
#endif
#ifdef C1S_AMBIENT_MASTER_READER
 if(SCA_MasterActive())return 1;
#endif
 for(i=1;i<=scvUpper;i++){SCVTrack *t=&scvTracks[i];if(SCV_Reserved(i)&&t->request.mix_mode==1&&SCV_SourceActive(t)&&!t->mix->stream.kill&&(!t->draining||t->mix->end>s_soundtime)&&t->request.incarnation==scvIncarnation&&t->request.packet.sound.epoch==scvEpoch&&scvEpoch==SCV_EffectsEpoch()&&scvModule==CL_Cod1AmbientServerId())return 1;}return 0;}
/* Unpublished GSC actors have no CG_SetEntitySoundPosition update.
 * A voice packet carries the GAME owner's origin from this exact utterance.
 * Only use the interpolated entity position for a current snapshot owner. */
static const float *SCV_Origin(const SCVTrack *track) {
    const C1NPacket *packet = &track->request.packet;
    int first = 0, count = cl.snap.numEntities;
    if (!cl.snap.valid || count < 0 || count > MAX_ENTITIES_IN_SNAPSHOT ||
        cl.snap.parseEntitiesNum < 0 || cl.parseEntitiesNum < cl.snap.parseEntitiesNum ||
        cl.parseEntitiesNum - cl.snap.parseEntitiesNum >= MAX_PARSE_ENTITIES ||
        cl.parseEntitiesNum - cl.snap.parseEntitiesNum < count)
        return packet->sound.origin;
    /* Snapshot entities are sorted by entity number by the delta decoder. */
    while (first < count) {
        int mid = first + (count - first) / 2;
        const entityState_t *entity = &cl.parseEntities[(cl.snap.parseEntitiesNum + mid) & (MAX_PARSE_ENTITIES - 1)];
        if (entity->number < (int)packet->sound.entity)
            first = mid + 1;
        else if (entity->number > (int)packet->sound.entity)
            count = mid;
        else {
            if (entity->cod1TurretActorVersion &&
                (uint32_t)entity->cod1TurretActorGeneration != packet->generation)
                return packet->sound.origin;
            return snd.entityPositions[entity->number];
        }
    }
    return packet->sound.origin;
}
static void SCV_Gains(const SCVTrack *t,float *left,float *right){const Cod1SoundPacket *p=&t->request.packet.sound;float range,gain,atten,scale=1;vec3_t delta,origin;int l,r;
 if(p->channel==5){
  *left=*right=s_mute->value?0:p->gain*s_volume->value*snd.volCurrent;
  return;
 }
 memcpy(origin,SCV_Origin(t),sizeof(origin));
 range=S_Cod1AliasRtcwRange(p->dist_min,p->dist_max,SOUND_RANGE_DEFAULT);S_SpatializeOrigin(origin,255,&l,&r,range);
 gain=p->gain;
 if(t->request.mix_mode==2&&S_Cod1AliasMasterActive()) {VectorSubtract(origin,listener_origin,delta);atten=VectorNormalize(delta)-range*.064f;if(atten<0)atten=0;atten=1-atten/range;if(atten<0)atten=0;
  if(gain*atten>t->request.slave_cap*C1S_ALIAS_GAIN&&gain*atten>0)scale=t->request.slave_cap*C1S_ALIAS_GAIN/(gain*atten);
 }
 gain*=scale*s_volume->value*snd.volCurrent;if(s_mute->value)gain=0;*left=(float)l/255*gain;*right=(float)r/255*gain;
}
static int SCV_Tick(int i){
 SCVTrack *t;streamingSound_t *ss;SCVLease lease;unsigned char raw[8192];int frames,bytes,got;float lv,rv;const Cod1SoundPacket *p;
 if(!SCV_Reserved(i))return 0;if(scvBusy)return 1;t=&scvTracks[i];ss=&t->mix->stream;
 if(!SCV_SourceActive(t)||ss->kill||snd.s_soundMute==1||s_soundtime<t->lastClock||dma.speed!=t->outputRate||!snd.s_soundStarted||cls.state!=CA_ACTIVE||(t->request.packet.sound.epoch!=SCV_EffectsEpoch()||scvModule!=CL_Cod1AmbientServerId())){SCV_Close(i);return 1;}
 /* Already submitted device samples cannot contain a newly accepted voice. */
 if(!t->primed){
  t->mix->end=s_paintedtime>s_soundtime?s_paintedtime:s_soundtime;
  t->primed=1;
 }
 t->lastClock=s_soundtime;SCV_Gains(t,&lv,&rv);t->mix->volume.left=(int)(256*lv);t->mix->volume.right=(int)(256*rv);
 if(t->draining){
  if(t->mix->end<=s_soundtime){
   int resultIndex=t->resultIndex;
   if(SCV_Close(i))scvResults[resultIndex].status=0;
  }
  return 1;
 }
 scvBusy=1;lease=SCV_Lease();p=&t->request.packet.sound;if(t->mix->end<s_soundtime)t->mix->end=s_soundtime;
 while(ss->samples>0&&t->mix->end<s_soundtime+MAX_RAW_SAMPLES){
  frames=(int)(((int64_t)(MAX_RAW_SAMPLES-(t->mix->end-s_soundtime))*t->effectiveRate)/dma.speed);if(frames<=0)break;
  if(frames>ss->samples)frames=ss->samples;if(frames>(int)sizeof(raw)/(ss->info.width*ss->info.channels))frames=sizeof(raw)/(ss->info.width*ss->info.channels);bytes=frames*ss->info.width*ss->info.channels;
  if(t->source){
   if((unsigned)bytes>t->sourceBytes-t->position){SCV_Close(i);break;}
   memcpy(raw,t->source+t->position,bytes);t->position+=bytes;got=bytes;
  }else got=Sys_StreamedRead(raw,1,bytes,ss->file);
  if(!SCV_Current(&lease)){scvBusy=0;return 1;}if(got!=bytes){SCV_Close(i);break;}
  S_ByteSwapRawSamples(frames,ss->info.width,ss->info.channels,(short *)raw);
  SCV_Gains(t,&lv,&rv);
  S_WriteRawSamples(frames,t->effectiveRate,ss->info.width,ss->info.channels,raw,lv,rv,
                    t->mix->raw,&t->mix->end,&t->mix->volume);if(!SCV_Current(&lease)){scvBusy=0;return 1;}
  ss->samples-=frames;if(!ss->samples)t->draining=1;
 }
 scvBusy=0;return 1;
}
