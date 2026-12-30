/* Four bounded edge cases over the unchanged E0027 component functions. */
#include "metadata_edges_base.inc"
#include "metadata_edges_build.inc"
static unsigned lmeCases;
static void LMECase(const char*name,const SACounters*before,const LMCounters*counts){
 CHECK(!cod1GenericOperation.busy&&!cod1GenericOperation.stage&&!cod1GenericOperation.proposalStage&&!lookBorrowed);
 printf("LOOK_METADATA_EDGE {\"case\":%u,\"name\":\"%s\",\"look\":%s,\"acquired\":%s,\"capture\":%s,\"forwarded\":%s,\"digest\":\"%016" PRIx64 "\",\"import_attempts\":%" PRIu64 ",\"import_rows\":%" PRIu64 ",\"completed_imports\":%" PRIu64 ",\"look_callbacks\":%u,\"fault_fired\":%u,\"drain\":%d,\"current\":%u,\"deliver\":%u,\"trace\":\"%s\",\"closure\":%s,\"command\":%s}\n",lmeCases++,name,lmLook?"true":"false",lmAcquire?"true":"false",lmCapture?"true":"false",lmForward?"true":"false",LMDigest(0),lmCounts.attempts-counts->attempts,lmCounts.rows-counts->rows,saCounts.imports-before->imports,lookCallback,lookFired,lmDrain,lmCurrents,lmDeliveries,lmTrace,cod1ActorXAnim[0].closureBaseValid?"true":"false",cod1ActorXAnim[0].commandBaseValid?"true":"false");
}
int main(int argc,char**argv){unsigned i;SACounters before;LMCounters counts;uint32_t expected[16]={0};(void)argv;if(argc!=1)return 2;
 SAAssets();LMWorld(1);cod1GenericActors[0].revision=UINT64_MAX-1;CHECK(ActorXAnimAcquire(cod1GenericActors));LookSave(0);LMSave(0);before=saCounts;counts=lmCounts;
 CHECK(LMOnce(0,30,60,1));CHECK(lmLook&&lmAcquire&&lmCapture==LM_EXPERIMENTAL&&lmForward==LM_EXPERIMENTAL);
 expected[8]=0x41f00000;expected[9]=0x42700000;expected[13]=1000;expected[14]=expected[15]=0x461c3c00;LookMatch(0,1,expected);LMNoSparseChange(0);LMDenseSparse(0);LMECase("generic_max_minus1",&before,&counts);
 /* The same published record now has MAX revision. The genuine Core refuses
  * the next mutation; Acquire still reads the previously current instance. */
 LookSave(0);LMSave(0);before=saCounts;counts=lmCounts;CHECK(!LMOnce(0,60,30,1));CHECK(!lmLook&&lmAcquire&&!lmCapture&&!lmForward);LookRefused(0,0);LMNoSparseChange(0);LMDenseSparse(0);LMECase("generic_max_refused",&before,&counts);
 for(i=1;i<=2;++i){LMWorld(1);LookSave(0);LMSave(0);lookInject=i;lookFault=LF_REFUSE;before=saCounts;counts=lmCounts;CHECK(!LMOnce(0,30,60,1));CHECK(!lmLook&&lmAcquire&&lmCapture==LM_EXPERIMENTAL&&!lmForward&&lookFired);LookRefused(0,0);LMNoSparseChange(0);LMDenseSparse(0);LMECase(i==1?"current_false1":"current_false2",&before,&counts);}
 SACleanup();C1AUT14_Free(&cod1GenericUnmountedBank);C1AGO14_Retire(&cod1GenericSourceOrder);for(i=0;i<5;++i)C1AR14_Free(saRoots[i]);free(saATR);CHECK(!actorClonePool[0].nodes&&!actorClonePool[1].nodes&&!cod1GenericOperation.busy);
 for(i=0;i<COD1_ACTOR_CAPACITY;++i)CHECK(!cod1GenericActors[i].used&&!cod1GenericActors[i].nodes&&!cod1GenericActors[i].notify&&!cod1GenericActors[i].names&&!cod1ActorXAnim[i].identity);
 printf("LOOK_METADATA_EDGES_RESULT {\"schema\":1,\"experimental\":%s,\"configuration\":\"%s\",\"build_id\":\"%s\",\"cases\":%u,\"production_changed\":false}\n",LM_EXPERIMENTAL?"true":"false",LOOK_CONFIGURATION,LME_BUILD_ID,lmeCases);puts("LOOK_METADATA_EDGES_CLEANUP PASS");return 0;
}
