/* SPDX-License-Identifier: GPL-3.0-or-later
 * Actual ordinary reader/next/commands/source-bank; authored ENGINE trap leaves.
 * Public raw snapshots/centities are deliberately NOT replaced in this stage. */
#define C1EventProbe C1UnusedArgumentRegression
#include "event_dispatch_probe.c"
#undef C1EventProbe
snapshot_t*C1SnapshotReadFixture(void);int C1SnapshotNextFixture(snapshot_t*);unsigned C1SnapshotBankBytes(void);
static snapshot_t seed;static snapshot_t*received;static int action,sourceCalls,commandCalls,inside;
static const char marker[]="c1n 1 0000000000000001 00000001 0000000000000001";
static intptr_t QDECL IntakeTrap(intptr_t code,...){va_list ap;intptr_t r=0;va_start(ap,code);
 if(code==CG_GETSNAPSHOT){int message=va_arg(ap,int);snapshot_t*s=va_arg(ap,snapshot_t*);(void)message;*s=seed;received=s;r=1;}
 else if(code==CG_GETSERVERCOMMAND){int at;cgs.gameState.stringOffsets[CS_SOUNDS]=at=cgs.gameState.dataCount;strcpy(cgs.gameState.stringData+at,action==8?"legacy.wav":marker);cgs.gameState.dataCount+=(int)strlen(cgs.gameState.stringData+at)+1;++commandCalls;r=0;}
 else if(code==C1NF_SYSCALL){const c1nfQuery_t*q=va_arg(ap,const c1nfQuery_t*);c1nfSource_t*v=va_arg(ap,c1nfSource_t*);int i;
  check(commandCalls>0,"source acquisition follows actual reliable command boundary");check(q->version==C1NF_VERSION&&q->message==cgs.processedSnapshotNum&&q->server_time==seed.serverTime&&!strcmp(q->marker,marker),"source request bound to real accepted read");++sourceCalls;
  if(action==1&&q->entity==MAX_CLIENTS){va_end(ap);return 0;}
  memset(v,0,sizeof(*v));v->publication_revision=99+(action==2&&sourceCalls==2);v->kind=action==3||q->entity==MAX_CLIENTS+1?C1NF_UNOWNED:C1NF_NATIVE;
  if(v->kind==C1NF_NATIVE){v->owner.module_revision=1;v->owner.epoch=1;v->owner.serial=1;v->owner.entity=q->entity;v->owner.generation=1;v->owner.time=q->server_time;
   for(i=0;i<seed.numEntities;i++)if(seed.entities[i].number==(int)q->entity){v->state=seed.entities[i];break;}v->state.eventSequence=256;v->state.time=4321;
  }
  if(!inside){inside=1;if(action==4)CG_Cod1NativeSnapshotClear(1);if(action==5)received->entities[0].time++;if(action==6){cg.latestSnapshotNum=cgs.processedSnapshotNum+1;(void)C1SnapshotReadFixture();}inside=0;}
  r=1;
 }else if(code==CG_ERROR||code==CG_PRINT){const char*t=va_arg(ap,const char*);r=probeTrap(code,t);}else r=probeTrap(code);
 va_end(ap);return r;
}
static snapshot_t*read_next(int mode,int count){int i;begin();CG_Cod1NativeSnapshotClear(0);action=mode;sourceCalls=commandCalls=inside=0;memset(&seed,0,sizeof(seed));seed.serverTime=1250;seed.serverCommandSequence=1;seed.numEntities=count;for(i=0;i<count&&i<MAX_ENTITIES_IN_SNAPSHOT;i++){seed.entities[i].number=MAX_CLIENTS+i;seed.entities[i].eventSequence=0;}
 cgs.processedSnapshotNum=0;cg.latestSnapshotNum=1;dllEntry(IntakeTrap);received=C1SnapshotReadFixture();return received;
}
__declspec(dllexport)int C1EventProbe(void){snapshot_t*s,*old;c1nfQuery_t q;c1nfSource_t v;int mode,groups=0;
 s=read_next(0,2);check(s&&C1SnapshotNextFixture(s)&&sourceCalls==2,"actual reader/next source collection");check(CG_Cod1NativeSnapshotPrepared(s,MAX_CLIENTS,&q,&v)==C1NF_NATIVE&&v.state.eventSequence==256&&v.state.time==4321&&v.publication_revision==99,"prepared full native source retained");check(s->entities[0].eventSequence==0&&s->entities[0].time==0&&cg_entities[MAX_CLIENTS].nextState.eventSequence==0,"ordinary raw record and nextState unchanged before installation stage");check(CG_Cod1NativeSnapshotPrepared(s,MAX_CLIENTS+1,&q,&v)==C1NF_UNOWNED,"actual unowned classification retained");++groups;
 for(mode=1;mode<=6;mode++){s=read_next(mode,2);check(s&&C1SnapshotNextFixture(s)==(mode<4),"source refusal keeps raw path; changed CG continuation aborts");check(CG_Cod1NativeSnapshotPrepared(s,MAX_CLIENTS,&q,&v)==(mode==3?C1NF_UNOWNED:-1),"owned refusal/journal mismatch/clear/raw mutation/reentry never publish prepared bank");++groups;}
 s=read_next(8,2);check(s&&C1SnapshotNextFixture(s)&&!sourceCalls&&CG_Cod1NativeSnapshotPrepared(s,MAX_CLIENTS,&q,&v)==0,"legacy namespace bypass unchanged");++groups;
 s=read_next(0,2);check(s&&C1SnapshotNextFixture(s),"bank recovery baseline");old=s;cg.snap=s;seed.serverTime=1300;seed.serverCommandSequence=2;cg.latestSnapshotNum=2;s=C1SnapshotReadFixture();check(s&&s!=old&&C1SnapshotNextFixture(s)&&CG_Cod1NativeSnapshotPrepared(old,MAX_CLIENTS,&q,&v)==C1NF_NATIVE&&CG_Cod1NativeSnapshotPrepared(s,MAX_CLIENTS,&q,&v)==C1NF_NATIVE,"two accepted buffers retain independent source contexts");++groups;
 CG_Cod1NativeSnapshotClear(1);check(CG_Cod1NativeSnapshotPrepared(s,MAX_CLIENTS,&q,&v)==-1&&C1SnapshotNextFixture(s)&&CG_Cod1NativeSnapshotPrepared(s,MAX_CLIENTS,&q,&v)==C1NF_NATIVE,"restart clear preserves only accepted raw identity and permits fresh preparation");++groups;
 CG_Cod1NativeSnapshotClear(0);check(CG_Cod1NativeSnapshotPrepared(s,MAX_CLIENTS,&q,&v)==-1&&C1SnapshotNextFixture(s)&&CG_Cod1NativeSnapshotPrepared(s,MAX_CLIENTS,&q,&v)==-1,"module clear requires a new actual accepted read");++groups;
 s=read_next(0,2);check(s&&C1SnapshotNextFixture(s),"mutation baseline");s->entities[0].time++;check(CG_Cod1NativeSnapshotPrepared(s,MAX_CLIENTS,&q,&v)==-1,"complete native raw record pinned in retained context");++groups;
 s=read_next(0,MAX_ENTITIES_IN_SNAPSHOT+1);check(!s&&!sourceCalls,"invalid raw snapshot count rejected at actual reader");++groups;
 printf("INTAKE cases=%d checks=%d failures=%d bank_bytes=%u\n",groups,checks,trapFailures,C1SnapshotBankBytes());return trapFailures?1:0;
}
