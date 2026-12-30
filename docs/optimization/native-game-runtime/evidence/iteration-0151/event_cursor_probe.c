/* SPDX-License-Identifier: GPL-3.0-or-later
 * Real production event TU and E0152 regression fixture, plus authored engine
 * callbacks that reenter actual snapshot reset/transition writers. */
#define C1EventProbe C1ArgumentRegression
#define probeTrap C1BaseTrap
#include "event_dispatch_probe.c"
#undef probeTrap
#undef C1EventProbe
#include <setjmp.h>
void C1SnapshotTransitionFixture(centity_t *cent);
void C1SnapshotResetFixture(centity_t *cent);
static int cursorAction,cursorDone,cursorAbortReady,cursorError;
static jmp_buf cursorAbort;
static intptr_t QDECL C1CursorTrap(intptr_t code,...) {
 va_list ap;intptr_t r=0;va_start(ap,code);
 if(code==CG_ERROR){const char *text=va_arg(ap,const char*);va_end(ap);if(cursorAbortReady){cursorError=1;longjmp(cursorAbort,1);}return C1BaseTrap(code,text);}
 if(code==CG_PRINT){const char *text=va_arg(ap,const char*);va_end(ap);return C1BaseTrap(code,text);}
 if(code==CG_S_STARTSOUND) {
  const void *origin=va_arg(ap,const void*);int e=va_arg(ap,int),c=va_arg(ap,int),h=va_arg(ap,int);
  r=C1BaseTrap(code,origin,e,c,h);
  if(cursorAction&&!cursorDone) {
   int action=cursorAction;cursorDone=1;
   if(action==1)CG_CheckEvents(probeCent);
   if(action==2){probeCent->nextState=probeCent->currentState;probeCent->nextState.eventParms[1]=6;C1SnapshotTransitionFixture(probeCent);}
   if(action==3)C1SnapshotResetFixture(probeCent);
   if(action==4){centity_t copy=*probeCent;C1SnapshotResetFixture(probeCent);*probeCent=copy;}
   if(action==5){
#ifdef C1_OWNED_CURSOR
    CG_EventSnapshotChanged();
#endif
    memset(probeCent,0,sizeof(*probeCent));probeCent->currentValid=qtrue;probeCent->currentState.number=80;
    probeCent->currentState.clientNum=0;probeCent->currentState.eventSequence=2;
    probeCent->currentState.events[0]=probeCent->currentState.events[1]=EV_GENERAL_SOUND;
    probeCent->currentState.eventParms[0]=5;probeCent->currentState.eventParms[1]=6;
   }
   if(action==6)++cg.snap->serverTime;
   if(action==7)longjmp(cursorAbort,1);
  }
 }else if(code==CG_S_UPDATEENTITYPOSITION&&cursorAction==8&&!cursorDone) {
  cursorDone=1;C1SnapshotResetFixture(probeCent);
 }else r=C1BaseTrap(code);
 va_end(ap);return r;
}
static void cursorBegin(int action) {
 begin();strictSource=0;cursorAction=action;cursorDone=cursorError=0;cursorAbortReady=0;
 probeCent->currentState.eventSequence=2;
 probeCent->currentState.events[0]=probeCent->currentState.events[1]=EV_GENERAL_SOUND;
 probeCent->currentState.eventParms[0]=1;probeCent->currentState.eventParms[1]=2;
 before();dllEntry(C1CursorTrap);
}
static void expected(int candidate,int control,const char *label) {
#ifdef C1_OWNED_CURSOR
 check(candidate,label);(void)control;
#else
 check(control,label);(void)candidate;
#endif
}
__declspec(dllexport) int C1EventProbe(void) {
 int baseCases,baseChecks,r=C1ArgumentRegression();if(r)return r;baseCases=cases;baseChecks=checks;
 cursorBegin(1);CG_CheckEvents(probeCent);
 expected(soundCount==2,soundCount==4,"same-source reentry consumes each prefix once");check(probeCent->previousEventSequence==2,"nested completion cursor");
 cursorBegin(2);CG_CheckEvents(probeCent);
 expected(soundCount==2&&handles[0]==1001&&handles[1]==1006,soundCount==4&&handles[0]==1001&&handles[1]==1001&&handles[2]==1006&&handles[3]==1006,"actual transition writer owns its continuation");
 check(probeCent->currentState.eventParms[1]==6&&probeCent->previousEventSequence==2,"new source cursor retained");
 cursorBegin(3);CG_CheckEvents(probeCent);
 expected(soundCount==1&&probeCent->previousEventSequence==1,soundCount==2&&probeCent->previousEventSequence==2,"actual reset invalidates outer cursor");
 CG_CheckEvents(probeCent);check(soundCount==2&&probeCent->previousEventSequence==2,"next source resumes remaining prefix");
 cursorBegin(4);CG_CheckEvents(probeCent);
 expected(soundCount==1&&probeCent->previousEventSequence==1,soundCount==2&&probeCent->previousEventSequence==2,"byte-identical centity restore does not restore writer revision");
 check(!memcmp(&probeBefore,&probeCent->currentState,sizeof(probeBefore)),"ABA test retains exact packet bytes");
 CG_CheckEvents(probeCent);check(soundCount==2,"ABA subsequent scope delivers remainder once");
 cursorBegin(5);CG_CheckEvents(probeCent);
 expected(soundCount==1&&probeCent->previousEventSequence==0,soundCount==2&&probeCent->previousEventSequence==2,"whole source clear cannot inherit outer completion");
 CG_CheckEvents(probeCent);
 expected(soundCount==3&&handles[1]==1005&&handles[2]==1006,soundCount==2,"new source events are not skipped by old completion");
 cursorBegin(6);CG_CheckEvents(probeCent);
 expected(soundCount==1&&probeCent->previousEventSequence==1,soundCount==2&&probeCent->previousEventSequence==2,"changed snapshot metadata invalidates continuation");
 CG_CheckEvents(probeCent);check(soundCount==2,"new snapshot scope resumes suffix");
 cursorBegin(7);cursorAbortReady=1;
 if(!setjmp(cursorAbort))CG_CheckEvents(probeCent);
 cursorAbortReady=0;expected(probeCent->previousEventSequence==1,probeCent->previousEventSequence==0,"attempt prefix survives authored nonlocal unwind");
 CG_CheckEvents(probeCent);expected(soundCount==2,soundCount==3,"no replay after authored unwind");
 cursorBegin(8);CG_CheckEvents(probeCent);
 expected(soundCount==0&&probeCent->previousEventSequence==0,soundCount==2&&probeCent->previousEventSequence==2,"position-preparation callback invalidates before dispatch");
 CG_CheckEvents(probeCent);check(soundCount==2,"preparation reset leaves source available");
#ifdef C1_OWNED_CURSOR
 cursorBegin(0);cursorAbortReady=1;cgEventRevision=UINT64_MAX;
 if(!setjmp(cursorAbort))CG_EventSnapshotChanged();
 cursorAbortReady=0;check(cursorError&&cgEventRevision==UINT64_MAX&&cgEventSnapshotRevision!=0,"revision saturation is fatal and cannot wrap");
#endif
 printf("CURSOR cases=%d checks=%d failures=%d\n",cases-baseCases,checks-baseChecks,trapFailures);
 return trapFailures?1:0;
}
