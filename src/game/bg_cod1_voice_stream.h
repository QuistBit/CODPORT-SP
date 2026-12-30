#ifndef BG_COD1_VOICE_STREAM_H
#define BG_COD1_VOICE_STREAM_H
#include "bg_cod1_entity_limits.h"
#include "bg_cod1_sound_notify_packet.h"
enum {C1V_STREAM_PLAY=1,C1V_STREAM_STOP=2,C1V_STREAM_RESET=3,C1V_STREAM_STATUS=4};
typedef struct cod1VoiceRequest_s {unsigned operation;uint64_t incarnation;C1NPacket packet;unsigned mix_mode;float slave_cap;} cod1VoiceRequest;
/* CHAN_AUTO never replaces a stream on the same entity. Keep the
 * event identity through the duration reply, drain or explicit stop.
 * This bounds in-flight bookkeeping like the GAME notify batch. The
 * mixer still chooses from its own physical stream pool. */
enum { C1V_ENTITY_TRACKS=COD1_ENTITY_SLOTS, C1V_AUTO_TRACKS=128 };
typedef struct { C1NIdentity slot[C1V_AUTO_TRACKS];unsigned used; } C1VAutoStreams;
static int C1V_AutoFind(const C1VAutoStreams*s,const C1NIdentity*id){
 unsigned i;
 if(!s||!C1N_Identity(id))return -1;
 for(i=0;i<s->used;i++)
  if(s->slot[i].sequence==id->sequence&&C1N_SameOwner(s->slot+i,id))return (int)i;
 return -1;
}
static int C1V_AutoOpen(C1VAutoStreams*s,const C1NIdentity*id){
 unsigned i;
 if(!s||!C1N_Identity(id)||C1V_AutoFind(s,id)>=0)return -1;
 for(i=0;i<s->used&&s->slot[i].sequence;i++){}
 if(i>=C1V_AUTO_TRACKS)return -1;
 if(i==s->used)++s->used;
 s->slot[i]=*id;
 return (int)i;
}
static int C1V_AutoClose(C1VAutoStreams*s,const C1NIdentity*id){
 int i=C1V_AutoFind(s,id);
 if(i<0)return 0;
 memset(s->slot+i,0,sizeof(s->slot[i]));
 while(s->used&&!s->slot[s->used-1].sequence)--s->used;
 return 1;
}
static int C1V_StreamChannel(unsigned channel,unsigned mix,int subtitle){
 return channel==3||((!channel||channel==5)&&!mix&&!subtitle);
}
/* Return duration only after a real PCM stream has been accepted. Stop/reset
 * return zero on success, -1 on rejection. Identity is never a path command. */
static int C1V_RequestValid(const cod1VoiceRequest *r){
 if(!r||!r->incarnation||r->incarnation==UINT64_MAX||r->mix_mode>2||!CQ_Finite(r->slave_cap)||r->slave_cap<0||(r->mix_mode!=2&&r->slave_cap!=0))return 0;
 if(r->operation==C1V_STREAM_RESET)return r->packet.sound.epoch&&!r->packet.sound.sequence&&!r->packet.session&&!r->packet.generation;
 return (r->operation==C1V_STREAM_PLAY||r->operation==C1V_STREAM_STOP||r->operation==C1V_STREAM_STATUS)&&C1S_Valid(&r->packet.sound)&&r->packet.session&&r->packet.generation&&
  C1V_StreamChannel(r->packet.sound.channel,r->mix_mode,0);
}
#endif
