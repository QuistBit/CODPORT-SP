#ifndef COD1_ACTOR_GENERIC_METADATA14_H
#define COD1_ACTOR_GENERIC_METADATA14_H
#include "cod1_actor_notetrack_metadata14.h"
/* Same retained 4781A0 metadata representation, now including authored
 * marks in looping clips. This adds resources, not playback or VM events.
 * The old named-clock validators remain unchanged and still reject them. */
/* A zero-length authored string is a real payload. ENGINE interns it
 * just like any other mark. A zero token terminates the array after end.
 * A one-frame nonloop can carry marks at phase zero without advancing. */
static int C1AGM14_Valid(const c1anm14Metadata_t*m){
 unsigned i;const char*end;
 if(!m||m->magic!=C1ANM14_MAGIC||!m->count||m->count>C1ANC14_MAX_NOTES||
    m->authoredCount+1!=m->count||m->loop>1||!C1ATL14_Finite(m->frequency)||m->frequency<0||m->frequency>120||
    (!m->frequency&&m->loop))return 0;
 for(i=0;i<m->count;i++){
  end=memchr(m->payload[i],0,128);
  if(!end||(!m->frequency&&i<m->authoredCount&&m->notes[i].phase!=0)||m->notes[i].token!=i+1||!C1ATL14_Finite(m->notes[i].phase)||
     m->notes[i].phase<0||m->notes[i].phase>1||(i&&m->notes[i].phase<m->notes[i-1].phase))return 0;
 }
 return m->notes[m->count-1].phase==1&&!strcmp(m->payload[m->count-1],"end");
}
static int C1AGM14_BuildInner(const c1ar14Root_t*r,c1anm14Metadata_t*m,int allowDeltaOnly){
 unsigned i;const char*end;
 if(r->magic!=C1AR14_MAGIC||!r->frames||r->frames>4095||r->bones>128||
    (!r->bones&&(!allowDeltaOnly||!(r->flags&2u)||(!r->rotationKeys&&!r->translationKeys)||
      r->rotationKeys>r->serializedFrames||r->translationKeys>r->serializedFrames))||
    (r->flags&~3u)||!r->fps||r->fps>120||r->serializedFrames!=r->frames+(r->flags&1u)||
    r->intervals+1!=r->serializedFrames||r->noteCount>C1AR14_NOTES||r->noteCount>=C1ANC14_MAX_NOTES)return 0;
 for(i=0;i<r->noteCount;i++){
  end=memchr(r->notes[i].name,0,128);
  if(!end||r->notes[i].frame>r->intervals||(i&&r->notes[i].frame<r->notes[i-1].frame))return 0;
 }
 memset(m,0,sizeof(*m));m->count=r->noteCount+1;m->authoredCount=r->noteCount;m->loop=r->flags&1u;
 m->frequency=r->intervals?(float)((double)r->fps/r->intervals):0;
 for(i=0;i<r->noteCount;i++){
  m->notes[i].token=(uint16_t)(i+1);m->notes[i].phase=r->intervals?(float)((double)r->notes[i].frame/r->intervals):0;
  strcpy(m->payload[i],r->notes[i].name);
 }
 m->notes[i].token=(uint16_t)(i+1);m->notes[i].phase=1;strcpy(m->payload[i],"end");m->magic=C1ANM14_MAGIC;
 return C1AGM14_Valid(m);
}
static int C1AGM14_BuildTracks(const c1ar14Root_t*r,c1anm14Metadata_t*out,int allowDeltaOnly){
 c1anm14Metadata_t value;int ok;
 if(!r||!out||C1ANC14_Overlap(r,sizeof(*r),out,sizeof(*out)))return 0;
#if defined(_MSC_VER)&&defined(_M_IX86)
 {unsigned char saved[108];uint32_t mx,nearest=0x1f80;const unsigned short cw=0x027f;
 __asm fnsave saved
 __asm stmxcsr mx
 __asm fldcw cw
 __asm ldmxcsr nearest
 ok=C1AGM14_BuildInner(r,&value,allowDeltaOnly);
 __asm ldmxcsr mx
 __asm frstor saved
 }
#else
 ok=C1AGM14_BuildInner(r,&value,allowDeltaOnly);
#endif
 if(!ok)return 0;*out=value;return 1;
}
static int C1AGM14_Build(const c1ar14Root_t*r,c1anm14Metadata_t*out){
 return C1AGM14_BuildTracks(r,out,0);
}
/* A dynamic clock reads delta movement and authored timing independently
 * of the body's skeleton. This entry does not supply a pose or bone map. */
static int C1AGM14_BuildClock(const c1ar14Root_t*r,c1anm14Metadata_t*out){
 return C1AGM14_BuildTracks(r,out,1);
}
#endif
