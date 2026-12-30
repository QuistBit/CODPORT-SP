/* Existing GAME Look64 followed by actual XAnim consumer. Metadata forwarding
 * is an explicitly experimental caller wrapper, never a production patch. */
#include <stdint.h>
#include <inttypes.h>
typedef struct {uint64_t acquires,attempts,rows,forwarded;} LMCounters;
static LMCounters lmCounts;
#ifdef ACTOR_FLOAT_QUERY_TIMING
#define LMCOUNT(field,n) ((void)0)
#else
#define LMCOUNT(field,n) (lmCounts.field+=(uint64_t)(n))
#endif
static void LMCallback(unsigned,unsigned);
static unsigned lmHook;
#include "look_candidate_build.inc"
#include "look_metadata_parent.inc"
#include "metadata_build.inc"
static void ActorFaceFrameRetire(unsigned index,const GscEntityRef*owner){(void)index;(void)owner;}
static void ActorFaceBonesRetire(unsigned index){(void)index;}
#include "metadata_retire.inc"
#include "metadata_notify.inc"

typedef struct {int valid;C1GARecord *record;uint64_t revision,identity;cod1ActorLease_t lease;
 c1atl14Node_t *nodes;C1GANotifyState *notify;C1GANameEntry *names;C1ActorXAnim owner;} LMCertificate;
typedef struct {C1ActorXAnim header;unsigned char present[C1GA_COUNT];c1XAnimRow_t rows[C1GA_COUNT];} LMSparse;
static LMSparse lmBefore[32];static unsigned lmCases,lmCurrents,lmDeliveries;static char lmTrace[16];static uint64_t lmPacketHash;
static unsigned lmCapture,lmForward,lmLook,lmAcquire,lmObserve=1;static int lmActive,lmPending,lmDrain;

static uint64_t LMHash(const void*p,size_t n,uint64_t h){const unsigned char*b=p;while(n--){h^=*b++;h*=UINT64_C(1099511628211);}return h;}
static void LMBank(void){unsigned i;char path[32];size_t n;void*p;
 if(!C1AUT14_Ready(&cod1GenericUnmountedBank)){
  C1AUT14_Free(&cod1GenericUnmountedBank);for(i=0;i<42;++i){sprintf(path,"metadata-%u.clip",i);p=SAReadFile(path,&n);CHECK(C1AUT14_Add(&cod1GenericUnmountedBank,i,p,n));free(p);}
 }
 CHECK(C1AUT14_Ready(&cod1GenericUnmountedBank));cod1GenericLookEpoch=cod1EntityEpoch;
}
static void LMWorld(unsigned actors){LookWorld(actors);LMBank();lmHook=0;lmObserve=1;lmCapture=lmForward=lmLook=lmAcquire=0;lmCurrents=lmDeliveries=0;lmTrace[0]=0;lmPacketHash=UINT64_C(14695981039346656037);}
static void LMCallback(unsigned actor,unsigned callback){if(callback!=2)return;if(lmHook==1)G_Cod1ActorPublishAnimClocks();else if(lmHook==2)ActorGenericRetire(actor,&cod1Actors[actor].owner);}
static void LMTrace(char c){size_t n=strlen(lmTrace);CHECK(n+1<sizeof(lmTrace));lmTrace[n]=c;lmTrace[n+1]=0;}
static int LMCurrent(void*ctx){(void)ctx;++lmCurrents;LMTrace('C');return 1;}
static int LMDeliver(void*ctx,const cod1ActorAnimationNotify_t*packet){unsigned actor=*(unsigned*)ctx;CHECK(packet&&packet->entity.slot==cod1Actors[actor].owner.slot&&!strcmp(packet->payload,"end"));++lmDeliveries;LMTrace('D');lmPacketHash=LMHash(packet,sizeof(*packet),lmPacketHash);return 1;}
static void LMConsumers(unsigned actor){GscEntityRef ref=cod1Actors[actor].owner;lmCurrents=lmDeliveries=0;lmTrace[0]=0;lmPacketHash=UINT64_C(14695981039346656037);
 lmActive=ActorGenericNamedActive(cod1GenericActors+actor);lmPending=ActorGenericNamedPending(cod1GenericActors+actor);lmDrain=G_Cod1ActorGenericNotifyDrain(&ref,level.time,LMCurrent,LMDeliver,&actor);
}
static LMCertificate LMCapture(unsigned actor){LMCertificate c={0};C1GARecord*r=cod1GenericActors+actor;C1ActorXAnim*o=cod1ActorXAnim+actor;
 if(!cod1NativeAnimEnabled||!r->used||r->lease.actorIndex!=actor||!r->nodes||!r->notify||!r->names||r->tick!=level.time||r->detachedMG||r->revision==UINT64_MAX||!r->notify->ownerIdentity||!o->importChecked||!o->closureBaseValid||!o->commandBaseValid||o->identity!=r->notify->ownerIdentity||o->importedRevision!=r->revision||memcmp(&o->lease,&r->lease,sizeof(r->lease))||!o->tree.slots||o->tree.revision==UINT64_MAX||o->tree.defs!=cod1GenericDefinitions||o->tree.topology!=&cod1GenericTopology||o->tree.count!=C1GA_COUNT)return c;
 c.valid=1;c.record=r;c.revision=r->revision;c.identity=r->notify->ownerIdentity;c.lease=r->lease;c.nodes=r->nodes;c.notify=r->notify;c.names=r->names;c.owner=*o;return c;
}
static int LMForward(const LMCertificate*c,unsigned actor){C1GARecord*r=cod1GenericActors+actor;C1ActorXAnim*o=cod1ActorXAnim+actor;
 if(!c->valid||!cod1NativeAnimEnabled||r!=c->record||!r->used||!r->notify||r->nodes!=c->nodes||r->notify!=c->notify||r->names!=c->names||r->notify->ownerIdentity!=c->identity||memcmp(&r->lease,&c->lease,sizeof(c->lease))||r->revision!=c->revision+1||memcmp(o,&c->owner,sizeof(*o))||o->tree.revision==UINT64_MAX)return 0;
 ActorXAnimAcceptMetadata(r,c->revision);CHECK(o->importedRevision==r->revision);LMCOUNT(forwarded,1);return 1;
}
static int LMOnce(unsigned actor,float a,float b,int consumers){LMCertificate c={0};C1ActorXAnim*owner;int captured=0,forwarded=0,looked,acquired;
#if LM_EXPERIMENTAL
 c=LMCapture(actor);captured=c.valid;
#endif
 looked=LookInvoke(actor,a,b,0)==1;
#if LM_EXPERIMENTAL
 if(looked)forwarded=LMForward(&c,actor);
#endif
 if(consumers)LMConsumers(actor);
 owner=ActorXAnimAcquire(cod1GenericActors+actor);acquired=owner!=NULL;if(lmObserve){lmCapture=captured;lmForward=forwarded;lmLook=looked;lmAcquire=acquired;}return looked&&acquired;
}
static void LMSave(unsigned actor){LMSparse*s=lmBefore+actor;C1ActorXAnim*o=cod1ActorXAnim+actor;unsigned n;s->header=*o;
 for(n=0;n<C1GA_COUNT;++n){const c1XAnimRow_t*r=C1XAnimGet(&o->tree,n);s->present[n]=r!=NULL;if(r)s->rows[n]=*r;}
}
static void LMNoSparseChange(unsigned actor){LMSparse*s=lmBefore+actor;C1ActorXAnim now=cod1ActorXAnim[actor],prior=s->header;unsigned n;
 CHECK(now.importedRevision==cod1GenericActors[actor].revision);prior.importedRevision=now.importedRevision;CHECK(!memcmp(&now,&prior,sizeof(now)));
 for(n=0;n<C1GA_COUNT;++n){const c1XAnimRow_t*r=C1XAnimGet(&now.tree,n);CHECK((r!=NULL)==s->present[n]);if(r)CHECK(!memcmp(r,s->rows+n,sizeof(*r)));}
}
static void LMDenseSparse(unsigned actor){C1GARecord*r=cod1GenericActors+actor;C1ActorXAnim*o=cod1ActorXAnim+actor;unsigned n;
 CHECK(o->importChecked&&o->importedRevision==r->revision&&o->identity==r->notify->ownerIdentity&&!memcmp(&o->lease,&r->lease,sizeof(r->lease)));
 for(n=0;n<C1GA_COUNT;++n){const c1XAnimRow_t*row=C1XAnimGet(&o->tree,n);if(row){CHECK(!memcmp(&row->server,r->nodes+n,sizeof(row->server))&&!memcmp(&row->flag,r->notify->flags+n,sizeof(row->flag))&&row->registrationGeneration==r->notify->generation[n]);}else CHECK(!r->nodes[n].currentWeight&&!r->nodes[n].goalWeight&&!r->notify->flags[n].token);}
}
static uint64_t LMDigest(unsigned actor){C1GARecord r=cod1GenericActors[actor];C1ActorXAnim o=cod1ActorXAnim[actor];unsigned n;uint64_t h=UINT64_C(14695981039346656037);
 r.nodes=NULL;r.notify=NULL;r.names=NULL;h=LMHash(&r,sizeof(r),h);o.tree.defs=NULL;o.tree.topology=NULL;o.tree.slots=NULL;o.tree.rows=NULL;h=LMHash(&o,sizeof(o),h);
 if(cod1GenericActors[actor].used){C1GARecord*p=cod1GenericActors+actor;h=LMHash(p->nodes,C1GA_COUNT*sizeof(*p->nodes),h);h=LMHash(p->notify,sizeof(*p->notify),h);for(n=0;n<C1GA_COUNT;++n)h=LMHash(ActorGenericName(p,n),64,h);}
 for(n=0;n<C1GA_COUNT;++n){const c1XAnimRow_t*row=C1XAnimGet(&cod1ActorXAnim[actor].tree,n);unsigned present=row!=NULL;h=LMHash(&present,sizeof(present),h);if(row)h=LMHash(row,sizeof(*row),h);}return h;
}
static void LMCase(const char*name,const SACounters*before,const LMCounters*counts){CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.stage&&!cod1GenericOperation.proposalStage&&!lookBorrowed);
 printf("LOOK_METADATA_CASE {\"case\":%u,\"name\":\"%s\",\"look\":%s,\"acquired\":%s,\"capture\":%s,\"forwarded\":%s,\"digest\":\"%016" PRIx64 "\",\"import_attempts\":%" PRIu64 ",\"import_rows\":%" PRIu64 ",\"completed_imports\":%" PRIu64 ",\"active\":%d,\"pending\":%d,\"drain\":%d,\"current\":%u,\"deliver\":%u,\"trace\":\"%s\",\"packet_hash\":\"%016" PRIx64 "\",\"closure\":%s,\"command\":%s}\n",lmCases++,name,lmLook?"true":"false",lmAcquire?"true":"false",lmCapture?"true":"false",lmForward?"true":"false",LMDigest(0),lmCounts.attempts-counts->attempts,lmCounts.rows-counts->rows,saCounts.imports-before->imports,lmActive,lmPending,lmDrain,lmCurrents,lmDeliveries,lmTrace,lmPacketHash,cod1ActorXAnim[0].closureBaseValid?"true":"false",cod1ActorXAnim[0].commandBaseValid?"true":"false");
}
static void LMFunctional(void){unsigned k,i;SACounters before;LMCounters counts;uint32_t expected[16];static const char*names[]={"warm_ready0","warm_ready1","stale_revision","cold_owner","unchecked_owner","false_closure","false_command","wrong_lease","wrong_identity","callback1_revision","callback2_revision","callback2_reset","callback2_generation","callback2_publish","pending_drain","callback2_retire","all32","tree_revision_max"};
 for(k=0;k<18;++k){LMWorld(k==16?32:1);if(k==1){cod1GenericActors[0].lookCells[7]=1;cod1GenericActors[0].lookCells[10]=1;cod1GenericActors[0].lookCells[11]=2;cod1GenericActors[0].lookCells[12]=65535;}
  if(k==2)CHECK(LookInvoke(0,90,90,0));if(k==3)ActorXAnimRetire(0);if(k==4)cod1ActorXAnim[0].importChecked=0;
  /* Explicit initial archived-state defects establish genuine negative
   * certificates via the real importer; forwarding must not heal them. */
  if(k==5){C1GARecord*r=cod1GenericActors;unsigned n=saTargets[0];r->notify->pending[n]=r->notify->generation[n]+1;r->notify->pendingTick[n]=level.time;++r->revision;CHECK(ActorXAnimAcquire(r)&&!cod1ActorXAnim[0].closureBaseValid);}
  if(k==6){C1GARecord*r=cod1GenericActors;CHECK(ActorGenericNameSet(r,saTargets[0],NULL,0));++r->revision;CHECK(ActorXAnimAcquire(r)&&!cod1ActorXAnim[0].commandBaseValid);}
  if(k==7)++cod1ActorXAnim[0].lease.serial;if(k==8)++cod1ActorXAnim[0].identity;
  if(k==9){lookInject=1;lookFault=LF_REVISION;}if(k==10){lookInject=2;lookFault=LF_REVISION;}if(k==11){lookInject=2;lookFault=LF_RESET;}if(k==12){lookInject=2;lookFault=LF_LEASE;}if(k==13)lmHook=1;
  if(k==14){C1GARecord*r=cod1GenericActors;unsigned n=saTargets[0];r->notify->pending[n]=r->notify->generation[n];r->notify->pendingTick[n]=level.time;++r->revision;CHECK(ActorXAnimAcquire(r)&&!cod1ActorXAnim[0].closureBaseValid);}
  if(k==15)lmHook=2;if(k==17)cod1ActorXAnim[0].tree.revision=UINT64_MAX;
  for(i=0;i<(k==16?32u:1u);++i){LookSave(i);LMSave(i);}before=saCounts;counts=lmCounts;
  for(i=0;i<(k==16?32u:1u);++i){int ok=LMOnce(i,30,60,1);CHECK(ok==(k!=10&&k!=11&&k!=12&&k!=15&&k!=17));if(lmAcquire)LMDenseSparse(i);}
  if(k!=11&&k!=15){memcpy(expected,lookBefore[0].header.lookCells,64);if(lmLook){expected[8]=0x41f00000;expected[9]=0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;}
   if(k==14){lookBefore[0].notify.pending[saTargets[0]]=0;lookBefore[0].notify.pendingTick[saTargets[0]]=0;}
   if(k==12)LookRefused(0,0);else for(i=0;i<(k==16?32u:1u);++i)LookMatch(i,k==9||k==14?2:1,expected);
  }else CHECK(!cod1GenericActors[0].used&&!cod1GenericActors[0].nodes&&!cod1GenericActors[0].notify);
  if(k==5)CHECK(!cod1ActorXAnim[0].closureBaseValid);if(k==6)CHECK(!cod1ActorXAnim[0].commandBaseValid);
  if(k==0||k==1||k==2||k==4||k==5||k==6||k==9||k==10||k==16)for(i=0;i<(k==16?32u:1u);++i){if(k==4)lmBefore[i].header.importChecked=1;LMNoSparseChange(i);}
  LMCase(names[k],&before,&counts);if(k==17)cod1ActorXAnim[0].tree.revision=lmBefore[0].header.tree.revision-1;
 }
 CHECK(LookKernelFP());
}
static void LMPrintCounts(const SACounters*c,const LookCounters*l,const LMCounters*m){LookPrintCounters(c,l);
 printf("LOOK_METADATA_COUNTERS {\"acquires\":%" PRIu64 ",\"import_attempts\":%" PRIu64 ",\"import_rows\":%" PRIu64 ",\"forwarded\":%" PRIu64 "}\n",m->acquires,m->attempts,m->rows,m->forwarded);
}
static void LMBenchmark(unsigned queries,unsigned actors){unsigned i;uint64_t accepted=0,checksum=0;SACounters counters;LookCounters look;LMCounters metadata;int(*volatile invoke)(unsigned,float,float,int)=LMOnce;
 LMWorld(actors);for(i=0;i<actors;++i){CHECK(LookInvoke(i,90,90,0));CHECK(ActorXAnimAcquire(cod1GenericActors+i));LookSave(i);LMSave(i);}
 lookObserve=traceEnabled=saObserve=lmObserve=0;memset(&saCounts,0,sizeof(saCounts));memset(&lookCounts,0,sizeof(lookCounts));memset(&lmCounts,0,sizeof(lmCounts));
 for(i=0;i<queries;++i){unsigned actor=i%actors,turn=i/actors;accepted+=invoke(actor,turn&1?60:30,turn&1?30:60,0)==1;checksum+=(uint64_t)cod1GenericActors[actor].lookCells[8]*(actor+1);}
 counters=saCounts;look=lookCounts;metadata=lmCounts;CHECK(accepted==queries);
 for(i=0;i<actors;++i){uint32_t expected[16];unsigned turns=queries/actors+(i<queries%actors);memcpy(expected,lookBefore[i].header.lookCells,64);expected[8]=(turns-1)&1?0x42700000:0x41f00000;expected[9]=(turns-1)&1?0x41f00000:0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;LookMatch(i,turns,expected);LMNoSparseChange(i);LMDenseSparse(i);}
 printf("LOOK_METADATA_BENCHMARK {\"schema\":1,\"experimental\":%s,\"configuration\":\"%s\",\"build_id\":\"%s\",\"queries\":%u,\"actors\":%u,\"accepted\":%" PRIu64 ",\"checksum\":%" PRIu64 ",\"per_operation_acquire\":true,\"ordinals\":2078}\n",LM_EXPERIMENTAL?"true":"false",LOOK_CONFIGURATION,LM_BUILD_ID,queries,actors,accepted,checksum);LMPrintCounts(&counters,&look,&metadata);
}
int main(int argc,char**argv){unsigned q=0,actors=0,i;if(argc!=1&&(argc!=4||strcmp(argv[1],"benchmark")||!(q=Positive(argv[2],1000000))||!(actors=Positive(argv[3],32))||(actors!=1&&actors!=32)||q<actors))return 2;
 SAAssets();if(argc==1)LMFunctional();else LMBenchmark(q,actors);SACleanup();C1AUT14_Free(&cod1GenericUnmountedBank);C1AGO14_Retire(&cod1GenericSourceOrder);for(i=0;i<5;++i)C1AR14_Free(saRoots[i]);free(saATR);CHECK(!actorClonePool[0].nodes&&!actorClonePool[1].nodes&&!cod1GenericOperation.busy);
 for(i=0;i<COD1_ACTOR_CAPACITY;++i)CHECK(!cod1GenericActors[i].used&&!cod1GenericActors[i].nodes&&!cod1GenericActors[i].notify&&!cod1GenericActors[i].names&&!cod1ActorXAnim[i].identity);
 if(argc==1)printf("LOOK_METADATA_RESULT {\"schema\":1,\"experimental\":%s,\"configuration\":\"%s\",\"build_id\":\"%s\",\"cases\":%u,\"production_changed\":false,\"fp_modes\":4}\n",LM_EXPERIMENTAL?"true":"false",LOOK_CONFIGURATION,LM_BUILD_ID,lmCases);
 puts("LOOK_METADATA_CLEANUP PASS");return 0;
}
