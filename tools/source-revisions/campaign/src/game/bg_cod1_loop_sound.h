#ifndef BG_COD1_LOOP_SOUND_H
#define BG_COD1_LOOP_SOUND_H
/* Paired port transport, NOT the original entity snapshot layout. Native
 * evidence: loop alias persists per allocation; client refresh keeps a handle,
 * missing refresh retires it. No sounddone, duration or notify is represented. */
#include "bg_cod1_entity_limits.h"
#include "bg_cod1_script_sound_packet.h"
#include "bg_cod1_loop_parameters.h"
/* Canonical v3 remains byte-identical for auto and retirement.
 * Paired v4 carries one additional, explicit spatial voice channel. */
/* v5 carries a resident auto sample, v7 a resident voice sample with
 * explicit channel 3. Both retain native ranges and the sample clock.
 * Neither can be decoded as a stream or a retirement. */
#define C1L_SAMPLE 2u
/* v6 carries two fixed-volume endpoints for a shared sample at one pitch.
 * A voice stream (3) and resident weapon master (2) are distinct owners.
 * No extra bytes in the CGAME to sound-engine request. */
#define C1L_BLEND 3u
/* v8/v9 keep the sample range and identify the mix role in the
 * parameter word. v9 carries the explicit spatial voice channel. */
#define C1L_SAMPLE_MASTER 4u
#define C1L_SAMPLE_SLAVE 5u
#define C1L_STREAM_MASTER 6u
#define C1L_STREAM_SLAVE 7u
static int C1L_ResidentMode(unsigned mode){
 return mode==C1L_SAMPLE||mode==C1L_SAMPLE_MASTER||mode==C1L_SAMPLE_SLAVE;
}
typedef struct {float first,second,fraction,pitch;} C1LBlend;
#define C1L_SOUND_ARGC 23
#define C1L_CHANNEL_ARGC (C1L_SOUND_ARGC+1)
#define C1L_SOUND_CAPACITY 768
/* native_parameters==1 carries ranges, not a claimed playback gain/pitch.
 * Zero gain/pitch are canonical unused fields in that mode. Mode0 retains
 * the explicit resolved-packet adapter for bounded component compatibility. */
typedef struct {Cod1SoundPacket sound;uint64_t entity_epoch;uint32_t generation;int live;char alias[128];float refresh_gain;unsigned native_parameters;
 union {C1LRange range;C1LBlend blend;};
} C1LPacket;
static int C1L_BlendChannel(const Cod1SSVariant*v){
 if(!v||!memchr(v->channel,0,sizeof(v->channel))||!memchr(v->path,0,sizeof(v->path))||
    v->subtitle[0]||v->probability!=1||v->slave_cap||v->pitch_min!=v->pitch_max||
    v->volume_min!=v->volume_max||!CQ_Finite(v->dist_min)||!CQ_Finite(v->dist_max)||
    v->dist_min<0||v->dist_max<v->dist_min)return 0;
 if(v->streamed==1&&!v->mix_mode&&!strcmp(v->channel,"voice"))return 3;
 if(!v->streamed&&v->mix_mode==1&&!strcmp(v->channel,"weapon")&&memchr(v->path,0,64))return 2;
 return 0;
}
static void C1L_BlendRanges(const C1LBlend*x,C1LRange*a,C1LRange*b){
 a->volume_min=a->volume_max=x->first;b->volume_min=b->volume_max=x->second;
 a->pitch_min=a->pitch_max=b->pitch_min=b->pitch_max=x->pitch;
}
static int C1L_BlendDraws(const C1LBlend*x,unsigned g,unsigned p,C1LParameters*out){
 C1LRange a,b;C1L_BlendRanges(x,&a,&b);
 return C1L_ResolveDraws(&a,&b,x->fraction,g,p,out);
}
/* Resolve both aliases before admitting a pair. A second waveform would
 * need its own decoder and clock. Do not silently drop it. */
static int C1L_BlendPair(const Cod1SSVariant*a,const Cod1SSVariant*b,float fraction,C1LBlend*out){
 C1LBlend x;C1LParameters valid;int channel=C1L_BlendChannel(a);
 if(!channel||!out||C1L_BlendChannel(b)!=channel||strcmp(a->path,b->path)||
    a->pitch_min!=b->pitch_min||a->dist_min!=b->dist_min||a->dist_max!=b->dist_max)return 0;
 x.first=a->volume_min;x.second=b->volume_min;x.fraction=fraction;x.pitch=a->pitch_min;
 if(!C1L_BlendDraws(&x,0,0,&valid))return 0;
 *out=x;return channel;
}
static int C1L_IsSample(const C1LPacket*p){
 return C1L_ResidentMode(p->native_parameters)||(p->native_parameters==C1L_BLEND&&p->sound.channel==2);
}
static int C1L_Valid(const C1LPacket*p){
 Cod1SoundPacket zero;
 if(!p||!p->sound.epoch||!p->sound.sequence||!p->entity_epoch||!p->generation||p->sound.entity>=COD1_ENTITY_SLOTS||(p->live!=0&&p->live!=1))return 0;
 if(p->native_parameters>C1L_STREAM_SLAVE)return 0;
 if(p->native_parameters==C1L_BLEND){
  Cod1SoundPacket v=p->sound;C1LParameters params;
  if(!p->live||(v.channel!=2&&v.channel!=3)||(v.channel==2&&!memchr(v.path,0,64))||
     v.dist_max<v.dist_min||CQ_FloatBits(v.gain)||CQ_FloatBits(v.pitch)||
     !C1L_BlendDraws(&p->blend,0,0,&params)||
     CQ_FloatBits(p->refresh_gain)!=CQ_FloatBits(params.refresh_gain))return 0;
  v.pitch=params.pitch;v.gain=params.gain;
  return C1S_Valid(&v)&&Cod1SS_Token(p->alias,sizeof(p->alias));
 }
 if(C1L_ResidentMode(p->native_parameters) && (!p->live||(p->sound.channel&&p->sound.channel!=3)||
    !memchr(p->sound.path,0,64)))return 0;
 if(p->live){Cod1SoundPacket v=p->sound;C1LRange z;memset(&z,0,sizeof(z));
  if(p->native_parameters){if(!C1L_RangeValid(&p->range)||CQ_FloatBits(v.gain)||CQ_FloatBits(v.pitch)||CQ_FloatBits(p->refresh_gain)!=CQ_FloatBits((float)((double)p->range.volume_min*(double).8f)))return 0;v.pitch=1;}
  else if(memcmp(&z,&p->range,sizeof(z)))return 0;
  return C1S_ValidPlayback(&v,p->native_parameters==1||p->native_parameters==C1L_STREAM_MASTER||
      p->native_parameters==C1L_STREAM_SLAVE)&&(!v.channel||(v.channel==3&&p->native_parameters))&&
      Cod1SS_Token(p->alias,sizeof(p->alias))&&CQ_Finite(p->refresh_gain)&&p->refresh_gain>=0&&p->refresh_gain<=C1S_GAIN_MAX;
 }
 memset(&zero,0,sizeof(zero));zero.epoch=p->sound.epoch;zero.sequence=p->sound.sequence;zero.entity=p->sound.entity;
 {C1LRange z;memset(&z,0,sizeof(z));return !memcmp(&zero,&p->sound,sizeof(zero))&&!p->alias[0]&&CQ_FloatBits(p->refresh_gain)==0&&!p->native_parameters&&!memcmp(&z,&p->range,sizeof(z));}
}
/* Each canonical version selects exactly one transport and field count. */
static char C1L_Version(const C1LPacket*p){
 if(p->native_parameters==C1L_BLEND)return '6';
 if(p->native_parameters==C1L_SAMPLE)return p->sound.channel?'7':'5';
 if(C1L_ResidentMode(p->native_parameters))return p->sound.channel?'9':'8';
 if(p->native_parameters==C1L_STREAM_MASTER||p->native_parameters==C1L_STREAM_SLAVE)
    return p->sound.channel?'b':'a';
 return p->sound.channel?'4':'3';
}
static int C1L_Encode(char*out,size_t cap,const C1LPacket*p){
 char text[C1L_SOUND_CAPACITY];uint64_t fields[6];float vals[12];size_t at=6,n;int i;
 if(!out||!C1L_Valid(p))return 0;memcpy(text,"c1o 0 ",6);text[4]=C1L_Version(p);
 fields[0]=p->sound.epoch;fields[1]=p->sound.sequence;fields[2]=p->entity_epoch;fields[3]=p->sound.entity;fields[4]=p->generation;fields[5]=p->live;
 for(i=0;i<6;i++){int w=i<3?16:8;CQ_WriteHex(text+at,w,fields[i]);at+=w;text[at++]=' ';}
 n=p->live?strlen(p->alias):1;memcpy(text+at,p->live?p->alias:"-",n);at+=n;text[at++]=' ';
 if(p->live&&strchr(p->sound.path,' '))text[at++]='"';
 n=p->live?strlen(p->sound.path):1;memcpy(text+at,p->live?p->sound.path:"-",n);at+=n;
 if(p->live&&strchr(p->sound.path,' '))text[at++]='"';
 memcpy(vals,p->sound.origin,12);vals[3]=p->sound.gain;vals[4]=p->sound.pitch;vals[5]=p->sound.dist_min;vals[6]=p->sound.dist_max;
 vals[7]=p->refresh_gain;if(p->native_parameters==C1L_BLEND)memcpy(vals+8,&p->blend,sizeof(p->blend));
 else memcpy(vals+8,&p->range,sizeof(p->range));
 for(i=0;i<12;i++){text[at++]=' ';CQ_WriteHex(text+at,8,CQ_FloatBits(vals[i]));at+=8;}text[at++]=' ';CQ_WriteHex(text+at,8,p->native_parameters);at+=8;
 if(p->sound.channel){text[at++]=' ';CQ_WriteHex(text+at,8,p->sound.channel);at+=8;}
 text[at]=0;
 if(at>=cap)return 0;memcpy(out,text,at+1);return 1;
}
static int C1L_Decode(int argc,const char*const*a,C1LPacket*out){
 C1LPacket p;uint64_t f[6],v;float vals[12];size_t n;int i;
 if(!a||!out||(argc!=C1L_SOUND_ARGC&&argc!=C1L_CHANNEL_ARGC))return 0;for(i=0;i<argc;i++)if(!a[i])return 0;
 if(strcmp(a[0],"c1o")||!a[1][0]||a[1][1])return 0;memset(&p,0,sizeof(p));
 if(argc==C1L_CHANNEL_ARGC){
  if(!CQ_ParseHex(a[C1L_SOUND_ARGC],8,&v)||(v!=3&&v!=2))return 0;
  p.sound.channel=(uint32_t)v;
 }
 for(i=0;i<6;i++)if(!CQ_ParseHex(a[i+2],i<3?16:8,&f[i]))return 0;
 p.sound.epoch=f[0];p.sound.sequence=f[1];p.entity_epoch=f[2];p.sound.entity=(uint32_t)f[3];p.generation=(uint32_t)f[4];p.live=(int)f[5];
 if(p.live==1){if(!Cod1SS_Length(a[8],sizeof(p.alias),&n))return 0;memcpy(p.alias,a[8],n+1);if(!Cod1SS_Length(a[9],sizeof(p.sound.path),&n))return 0;memcpy(p.sound.path,a[9],n+1);}
 else if(strcmp(a[8],"-")||strcmp(a[9],"-"))return 0;
 for(i=0;i<12;i++){if(!CQ_ParseHex(a[10+i],8,&v))return 0;vals[i]=CQ_FloatFromBits((uint32_t)v);}
 memcpy(p.sound.origin,vals,12);p.sound.gain=vals[3];p.sound.pitch=vals[4];p.sound.dist_min=vals[5];p.sound.dist_max=vals[6];
 p.refresh_gain=vals[7];if(!CQ_ParseHex(a[22],8,&v))return 0;p.native_parameters=(unsigned)v;
 if(C1L_Version(&p)!=a[1][0])return 0;
 if(p.native_parameters==C1L_BLEND)memcpy(&p.blend,vals+8,sizeof(p.blend));
 else memcpy(&p.range,vals+8,sizeof(p.range));
 if(!C1L_Valid(&p))return 0;*out=p;return 1;
}
enum {C1L_RESET=1,C1L_UPDATE=2,C1L_STOP=3,C1L_END_FRAME=4};
enum {C1L_PLAYING=1,C1L_OUT_OF_RANGE=2};
typedef struct cod1LoopStreamRequest_s {unsigned operation;uint64_t incarnation,frame;C1LPacket packet;} cod1LoopStreamRequest;
static int C1L_RequestValid(const cod1LoopStreamRequest*r){
 if(!r||!r->incarnation||r->incarnation==UINT64_MAX||!r->packet.sound.epoch)return 0;
 if(r->operation==C1L_RESET)return !r->frame;
 if(r->operation==C1L_END_FRAME)return r->frame&&r->frame!=UINT64_MAX;
 return (r->operation==C1L_UPDATE||r->operation==C1L_STOP)&&r->frame&&r->frame!=UINT64_MAX&&r->packet.live&&C1L_Valid(&r->packet);
}
#endif
