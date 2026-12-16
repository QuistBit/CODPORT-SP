/* Actual voice and loop readers. Simulated file API and audio device callbacks. */
#include <assert.h>
#include <stdio.h>
#include "snd_local.h"
#include "client.h"
#include "snd_cod1_alias.h"
#include "../game/bg_cod1_loop_sound.h"
#include "../game/bg_cod1_voice_stream.h"
snd_t snd;
dma_t dma;
streamingSound_t streamingSounds[MAX_STREAMING_SOUNDS];
int numStreamingSounds,s_soundtime,s_paintedtime,s_rawend[MAX_STREAMING_SOUNDS],s_rawpainted[MAX_STREAMING_SOUNDS];
portable_samplepair_t s_rawVolume[MAX_STREAMING_SOUNDS];
static cvar_t volume,mute;
cvar_t *s_volume=&volume,*s_mute=&mute;
clientActive_t cl;clientStatic_t cls;
static vec3_t listener_origin;
static void *crit=&snd;
static unsigned module=7;
static int draws,opens,closes,begins,ends,rewinds,depth,drift,rawCalls;
static unsigned long long bytesRead;
static FILE *fs[32];
static int active[32];
#define SOUND_RANGE_DEFAULT 1250
static int SCA_Reserved(int i){return 0;}
static int SCL_Reserved(int i);
static void ALab_ResetStream(int i){assert(i>0&&i<MAX_STREAMING_SOUNDS);}
int CL_Cod1AmbientAuthorityReady(void){return 1;}
unsigned int CL_Cod1AmbientServerId(void){return module;}
static void lock_test(void*x){assert(x==crit);depth++;}
static void unlock_test(void*x){assert(x==crit&&depth>0);depth--;}
static int draw(void){draws++;return 11235;}
static void spatial(float*p,int vol,int*l,int*r,float range){*l=*r=vol;}
static void copy_name(char*out,const char*name,int n){assert(strlen(name)<(size_t)n);strcpy(out,name);}
static void raw_sink(int frames,int rate,int width,int chans,const unsigned char*src,float left,float right,int i){
 assert(frames>0&&rate>0&&width==2&&chans==1&&src&&left>0&&right>0);
 ++rawCalls;s_rawend[i]+=(int)(((int64_t)frames*dma.speed)/rate);
}
#define S_SpatializeOrigin spatial
#define S_RawSamples raw_sink
#define S_ByteSwapRawSamples(a,b,c,d) ((void)0)
#define Q_strncpyz copy_name
#define Sys_EnterCriticalSection lock_test
#define Sys_LeaveCriticalSection unlock_test
#define rand draw
int FS_FOpenFileRead(const char*path,fileHandle_t*out,qboolean uniqueFile){
 int f;long size;const char*base=strrchr(path,'/');char local[128];
 assert(base&&(!strcmp(base,"/radio_bruckner.wav")||!strcmp(base,"/radio_static_loop.wav")));
 sprintf(local,"files%s",base);for(f=1;f<32&&fs[f];f++);assert(f<32);
 fs[f]=fopen(local,"rb");assert(fs[f]);fseek(fs[f],0,SEEK_END);size=ftell(fs[f]);rewind(fs[f]);
 opens++;*out=f;return size;
}
void FS_FCloseFile(fileHandle_t f){assert(fs[f]&&!active[f]);fclose(fs[f]);fs[f]=NULL;closes++;if(drift){drift=0;module++;}}
int FS_Read(void*buf,int n,fileHandle_t f){assert(fs[f]&&!active[f]);return (int)fread(buf,1,n,fs[f]);}
int FS_Seek(fileHandle_t f,long pos,int origin){assert(!pos&&origin==FS_SEEK_SET&&!active[f]);rewinds++;return fseek(fs[f],0,SEEK_SET);}
void Sys_BeginStreamedFile(fileHandle_t f,int n){assert(fs[f]&&!active[f]);active[f]=1;begins++;}
void Sys_EndStreamedFile(fileHandle_t f){assert(fs[f]&&active[f]);active[f]=0;ends++;}
int Sys_StreamedRead(void*buf,int size,int n,fileHandle_t f){
 int got;assert(fs[f]&&active[f]&&size==1);got=(int)fread(buf,1,n,fs[f]);bytesRead+=got;return got;
}
#include "resident.inc"
#include <snd_cod1_voice.inc>
#include <snd_cod1_loop_sound.inc>
#include <snd_cod1_loaded_owner.inc>
static int lane(int entity){
 int i;for(i=1;i<MAX_STREAMING_SOUNDS;i++)if(SCL_Reserved(i)&&streamingSounds[i].entnum==entity)return i;return 0;
}
static void reset_voice(uint64_t epoch){
 cod1VoiceRequest r={0};r.operation=C1V_STREAM_RESET;r.incarnation=scvIncarnation+1;r.packet.sound.epoch=epoch;
 assert(S_Cod1VoiceStream(&r)==0);
}
void pcm_init(void){
 cls.state=CA_ACTIVE;snd.s_soundStarted=1;dma.speed=22050;volume.value=snd.volCurrent=1;
 cl.gameState.stringOffsets[CS_COD1_SCRIPT_EFFECTS]=1;
 assert(CQ_EncodeMetadata(cl.gameState.stringData+1,32,63));
 reset_voice(63);
}
int pcm_active(int a,int b){
 int i=lane(17),j=lane(18);
 if(!!i!=a||!!j!=b)return 0;
 if(a)assert(streamingSounds[i].channel==CHAN_AUTO&&sclTracks[i].effectiveRate==22050);
 if(b)assert(streamingSounds[j].channel==CHAN_VOICE&&sclTracks[j].effectiveRate==11025);
 return 1;
}
void pcm_tick(int n){int i;
 while(n-->0){
  for(i=1;i<MAX_STREAMING_SOUNDS;i++)if(SCL_Reserved(i))assert(SCL_Tick(i));
  s_soundtime+=2048;
 }
}
int pcm_draws(void){return draws;}
int pcm_cursor(int n){int i=lane(n);assert(i);return streamingSounds[i].samples;}
int pcm_file(int n){int i=lane(n);assert(i);return streamingSounds[i].file;}
int pcm_command(const cod1LoopStreamRequest*r){return S_Cod1LoopStream(r);}
static void reset_loops(uint64_t epoch){
 cod1LoopStreamRequest r={0};r.operation=C1L_RESET;r.incarnation=sclIncarnation+1;r.packet.sound.epoch=epoch;
 assert(S_Cod1LoopStream(&r)==1);
}
static cod1VoiceRequest finite(const C1LPacket*p,int slot){
 cod1VoiceRequest r={0};r.operation=C1V_STREAM_PLAY;r.incarnation=scvIncarnation;r.packet.sound=p->sound;
 r.packet.sound.channel=3;r.packet.sound.entity=slot;r.packet.sound.gain=1;r.packet.sound.pitch=1;
 r.packet.sound.sequence=scvSequence+1;r.packet.session=8;r.packet.generation=p->generation;return r;
}
static cod1LoopStreamRequest update(C1LPacket p,uint64_t frame){
 cod1LoopStreamRequest r={0};r.operation=C1L_UPDATE;r.incarnation=sclIncarnation;
 r.frame=frame;r.packet=p;return r;
}
void pcm_check(C1LPacket a,C1LPacket v){
 int i,j,n,slot,before;cod1VoiceRequest f,invalid;cod1LoopStreamRequest p,q;int dists=0,refresh=0;
 assert(rewinds>=2&&rawCalls>0&&bytesRead>=1287168+206492);
 assert(!numStreamingSounds&&!depth);
 /* Test both edges, including one representable offset past each radius. */
 for(i=0;i<2;++i){
  C1LPacket t=i?v:a;
  for(j=-1;j<=1;++j){
   reset_loops(63);reset_voice(63);t.sound.origin[0]=t.sound.dist_max+.125f*j;
   t.sound.origin[1]=t.sound.origin[2]=0;
   p=update(t,1);before=draws;
   assert(pcm_command(&p)==(j>0?C1L_OUT_OF_RANGE:C1L_PLAYING));
   assert(draws==before+(j>0?0:2));dists++;
   if(j>0){listener_origin[0]=1;p.frame++;assert(pcm_command(&p)==1);listener_origin[0]=0;
    assert(draws==before+2);p.frame++;assert(pcm_command(&p)==2&&!lane(t.sound.entity));continue;}
   n=opens;slot=lane(t.sound.entity);assert(slot);
   p.frame++;assert(pcm_command(&p)==1&&slot==lane(t.sound.entity)&&draws==before+2&&opens==n);refresh++;
   q=p;q.packet.sound.channel=i?0:3;assert(!pcm_command(&q)&&lane(t.sound.entity)==slot);
   q=p;q.packet.generation++;q.operation=C1L_STOP;assert(!pcm_command(&q)&&lane(t.sound.entity)==slot);
  }
 }
 for(i=0;i<2;i++)for(j=0;j<2;j++){
  C1LPacket t=i?v:a;int match=i&&j;
  reset_loops(63);reset_voice(63);
  f=finite(&t,j?t.sound.entity:87);assert(S_Cod1VoiceStream(&f)>0);
  p=update(t,1);assert(pcm_command(&p)==1);
  f.operation=C1V_STREAM_STATUS;assert(S_Cod1VoiceStream(&f)==(match?-1:1));
  assert(numStreamingSounds==(match?1:2));
  n=draws;p.frame++;assert(pcm_command(&p)==1&&draws==n);
  assert(!depth);
 }
 /* Voice displaces loop. The rejected identities cannot restore a stream.
  * The exact desired loop can refresh, retiring the nonlooping voice. */
 reset_loops(63);reset_voice(63);p=update(v,1);assert(pcm_command(&p)==1);
 f=finite(&v,v.sound.entity);invalid=f;invalid.packet.generation++;
 assert(S_Cod1VoiceStream(&invalid)==-1&&lane(v.sound.entity));
 assert(S_Cod1VoiceStream(&f)>0&&!lane(v.sound.entity));assert(numStreamingSounds==1);
 q=p;q.frame++;q.packet.sound.origin[0]++;assert(!pcm_command(&q));
 p.frame++;assert(pcm_command(&p)==1&&numStreamingSounds==1);
 f.operation=C1V_STREAM_STATUS;assert(S_Cod1VoiceStream(&f)==-1);
 /* A new alias must perform a new allocation and two draws. */
 p.packet.sound.sequence++;p.frame++;strcpy(p.packet.alias,"other_test");
 before=draws;n=opens;assert(pcm_command(&p)==1&&draws==before+2&&opens==n+1);
 reset_loops(63);reset_voice(63);f=finite(&v,v.sound.entity);assert(S_Cod1VoiceStream(&f)>0);
 p=update(v,1);q=p;q.packet.generation++;
 assert(!pcm_command(&q)&&numStreamingSounds==1);
 scvBusy=1;assert(!pcm_command(&p)&&numStreamingSounds==1);scvBusy=0;
 before=draws;drift=1;assert(!pcm_command(&p)&&draws==before&&!numStreamingSounds&&!depth);
 module=7;reset_loops(63);reset_voice(63);
 p=update(v,1);assert(pcm_command(&p)==1);
 f=finite(&v,v.sound.entity);drift=1;assert(S_Cod1VoiceStream(&f)==-1&&!numStreamingSounds&&!depth);
 module=7;reset_loops(63);reset_voice(63);
 for(i=1;i<32;i++)assert(!fs[i]&&!active[i]);
 assert(opens==closes&&begins==ends);
 printf("pcm boundaries=%d refresh=%d pairs=4 drift=2 opens=%d closes=%d rewinds=%d draws=%d raw=%d bytes=%llu\n",dists,refresh,opens,closes,rewinds,draws,rawCalls,bytesRead);
}
static uint64_t startCookie;
static int epochStart,chosen,pcmFrames;
static int current_sample(void){
 int n=0,slot=-1,i;
 for(i=0;i<MAX_CHANNELS;i++)if(sldLanes[i].active){n++;slot=i;}
 assert(n<=1);return slot;
}
void sample_pre(void){
 assert(!depth&&!S_Cod1LoadedUsesSfx(NULL)&&!numStreamingSounds);
 snd.s_numSfx=1;s_paintedtime=s_soundtime;chosen=draws;epochStart=opens;
 S_Cod1LoadedCacheReset();
}
void sample_owned(C1LPacket p,int stage){
 int i=current_sample(),d=draws-chosen;
 assert(!depth&&opens==epochStart&&!numStreamingSounds);
 if(stage==0){
   assert(i==-1&&!d&&!residentReads&&!registered);
 }else if(stage==1||stage==2||stage==4){
   SLDLane*l;assert(i==0);l=sldLanes+i;
   assert(!l->finite&&l->request.key.entity==17&&l->request.key.generation==4);
   assert(l->request.key.handle==1&&SLD_ResourceCurrent(l)&&S_Cod1LoadedUsesSfx(l->sfx));
   assert(!S_Cod1LoadedInvalidate(l->sfx)&&l->length==144896&&l->channel.cod1Pitch==1);
   assert(l->request.native_channel==0&&l->request.spatial&&l->channel.master_vol==68);
   assert(l->request.frame==sldEndedFrame&&l->request.frame==sclEndedFrame);
   assert(l->request.origin[0]==p.sound.origin[0]);
   assert(registered==(stage==4?2:1)&&residentReads==1);
   assert(d==(stage==4?4:2));
   if(stage==1)startCookie=l->playback;
   else if(stage==2)assert(l->playback==startCookie);
   else assert(l->playback!=startCookie);
 }else{
   assert(i==-1&&!S_Cod1LoadedUsesSfx(NULL)&&d==(stage==3?2:4));
 }
}
void sample_mixer(void){
 FILE*f=fopen("files/german_pissing.wav","rb");short *raw=malloc(579586);
 int i=current_sample(),count,total=0,k,nz=0;
 uint64_t sig=14695981039346656037ULL;
 assert(i==0&&f&&raw&&fseek(f,44,SEEK_SET)==0&&fread(raw,2,289793,f)==289793);fclose(f);
 assert(sldLanes[0].start==s_paintedtime&&sldLanes[0].length==144896);
 while(total<144896*2+911){
   count=1097;if(total+count>144896*2+911)count=144896*2+911-total;
   memset(paintbuffer,0,sizeof(paintbuffer));
   S_Cod1LoadedMix(s_paintedtime,count);
   for(k=0;k<count;k++){
     int expect=raw[2*((total+k)%144896)]*68;
     assert(paintbuffer[k].left==expect&&paintbuffer[k].right==expect);
     sig=(sig^(uint32_t)paintbuffer[k].left)*1099511628211ULL;
     nz+=expect!=0;
   }
   total+=count;s_paintedtime+=count;
 }
 free(raw);pcmFrames=total;
 assert(nz>0&&sldLanes[i].playback==startCookie&&sldLanes[i].last_clock==s_paintedtime);
 printf("loaded frames=%d nonzero=%d wrap=2 blocks=%d digest=%016llx\n",total,nz,blocksUsed,sig);
}
void sample_edges(C1LPacket t,C1LPacket old){
 cod1LoopStreamRequest a,b,end;int i,n,d,prior;
 assert(current_sample()==-1&&pcmFrames==290703&&residentReads==1);
 t.sound.origin[0]=0;
 for(i=0;i<10;i++){
   reset_loops(63);
   a=update(t,1);a.packet.sound.sequence=12;
   assert(pcm_command(&a)==1&&current_sample()==0);
   prior=draws;b=a;b.frame++;
   if(i==0)b.packet.sound.sequence--;
   if(i==1)b.packet.generation++;
   if(i==2)b.packet.sound.origin[1]++;
   if(i==3)b.packet.native_parameters=1;
   if(i==4)b.packet.sound.channel=3;
   if(i==5)b.packet.entity_epoch++;
   if(i==6)b.packet.sound.epoch++;
   if(i==7)b.incarnation++;
   if(i==8){b.operation=C1L_STOP;b.packet.generation++;}
   if(i==9){b.packet.sound.sequence++;strcpy(b.packet.sound.path,"sound/missing.wav");}
   assert(!pcm_command(&b)&&draws==prior&&current_sample()==0&&!depth);
   a.frame=3;assert(pcm_command(&a)==1&&current_sample()==0&&draws==prior);
   end=a;end.operation=C1L_END_FRAME;assert(pcm_command(&end));assert(!pcm_command(&end));
   end.frame++;assert(pcm_command(&end)&&current_sample()==-1);
   a.frame=5;assert(!pcm_command(&a)&&current_sample()==-1);
 }
 reset_loops(63);a=update(t,1);a.packet.sound.sequence=20;
 assert(pcm_command(&a)==1&&current_sample()==0);a.operation=C1L_STOP;
 assert(pcm_command(&a)==1&&current_sample()==-1&&!pcm_command(&a));
 a.frame++;a.operation=C1L_UPDATE;assert(!pcm_command(&a));
 a.packet.generation++;a.packet.sound.sequence++;assert(pcm_command(&a)==1);
 assert(sldLanes[0].request.key.generation==a.packet.generation);
 end=a;end.operation=C1L_END_FRAME;assert(pcm_command(&end));
 /* Swap transport types on the same live entity. EndFrame must remove
  * the superseded source exactly once. */
 b=update(old,3);b.packet.sound.sequence=22;b.packet.generation=a.packet.generation;
 assert(b.packet.sound.entity==a.packet.sound.entity&&pcm_command(&b)==1);
 end.frame=3;assert(pcm_command(&end)&&current_sample()==-1&&lane(17));
 a.frame=4;a.packet.sound.sequence=23;
 assert(pcm_command(&a)==1);end.frame=4;
 assert(pcm_command(&end)&&!lane(17)&&current_sample()==0);
 n=registered;d=draws;
 a.frame=5;a.packet.sound.origin[1]+=1;a.packet.sound.sequence=24;
 assert(pcm_command(&a)==1&&registered==n&&draws==d);
 a.frame=6;a.packet.sound.sequence=25;a.packet.sound.origin[0]=2001;
 assert(pcm_command(&a)==2);
 end.frame=6;assert(pcm_command(&end)&&current_sample()==-1);
 a.frame=7;listener_origin[0]=2;assert(pcm_command(&a)==1);listener_origin[0]=0;
 assert(registered==n+1&&draws==d+2);
 S_Cod1LoopModuleReset();
 assert(current_sample()==-1&&!numStreamingSounds&&!S_Cod1LoadedUsesSfx(NULL));
 assert(S_Cod1LoadedInvalidate(s_knownSfx+1));
 memset(&s_knownSfx[1],0,sizeof(s_knownSfx[1]));memset(snd.sfxHash,0,sizeof(snd.sfxHash));
 snd.s_numSfx=1;
 reset_loops(63);a=update(t,1);driftLoad=1;n=draws;
 assert(!pcm_command(&a)&&!driftLoad&&!depth&&draws==n&&current_sample()==-1);
 module=7;reset_loops(63);
 assert(!numStreamingSounds&&opens==closes&&begins==ends);
 printf("loaded guards=10 deferred=1 expired=1 stop=1 reuse=1 switches=2 register_drift=1 reads=%d\n",residentReads);
}
