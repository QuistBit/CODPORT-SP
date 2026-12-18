#include "eye_head_face_fixture.inc"
#include "world.inc"
#define ActorControllerLookSourceMatch(...) (abort(),0)
#define ActorControllerLookSourceEnter(...) 0
#define ActorControllerLookSourceCurrent ActorControllerGenericSourceCurrent
#define ActorControllerLookSourceContext ActorControllerGenericSourceContext
#define ActorControllerLookSourceFinish ActorControllerGenericSourceFinish
#define ActorControllerLookSourcePure() (abort(),0)
#define ActorProneInvoke(...) (abort(),0)
#define ActorTraverseMethod(...) (abort(),0)
#define ActorShoot(...) (abort(),0)
#define ActorCanShoot(...) (abort(),0)
#define ActorScriptedInvoke(...) (abort(),0)
#define ActorCheckProne(...) (abort(),0)
#define ActorMayMoveToPoint(...) (abort(),0)
#define ActorAnimationMotionInvoke(...) (abort(),0)
#define MoveDeltaGamePrivate(...) 0
#define ActorOrientationPrivate(...) 0
#define ActorAnimationMotionPrivate(...) 0
#define ActorStancePrivate(...) 0
static struct {int busy;} cod1ControllerAnimation;
#include "src/game/gsc_host/owner.inc"

static unsigned leaves[]={40,41,42,15,16,17};
static c1ar14Root_t *roots[6];
static c1ab14Clip_t *bodies[6];
static c1anm14Metadata_t meta[6];
static int deny57;
static int Current57(void *ctx){
 return !(deny57&&writes==3)&&EFCurrent(ctx);
}
static void Attach57(void){
 for(int i=0;i<6;i++){
  unsigned n=leaves[i];char path[40];size_t bytes;void*b;
  if(!roots[i]){
   sprintf(path,"aim-%u.clip",n);b=SAReadFile(path,&bytes);
   CHECK(C1AB14_DecodePair(b,bytes,roots+i,bodies+i));free(b);
   CHECK(C1AGM14_Build(roots[i],meta+i));
  }
  cod1LocoResources.leaf[n].root=roots[i];cod1LocoResources.leaf[n].body=bodies[i];
  cod1LocoResources.leaf[n].metadata=meta+i;cod1LocoResources.metadata[n]=meta+i;
 }
}
static SASnapshot before57,expected57;
static void Case57(unsigned native,int fault57){
 C1GARecord *row=cod1GenericActors,prior;GscActorAnimationRequest set={0};
 GscActorLookRequest q={0};GscActorLookReply reply,old;
 cod1ActorRecord_t actor;float point[3]={220,60,130},eye[3],angles[3],weights[3];
 int ok;
 SourceWorld(1,native);Attach57();writes=0;deny57=0;
 set.entity=cod1Actors[0].owner;set.runtime_identity=71;set.catalog_identity=73;
 set.precision_bits=53;set.method=GSC_ACTOR_ANIMATION_AIM_NODES;set.now_ms=level.time;
 for(int i=0;i<6;i++)set.animation[i]=SARequest(0,leaves[i],1).animation[0];
 CHECK(ActorImmediateInvoke(NULL,&set,saError,sizeof(saError),Current57,NULL));
 CHECK(cod1Actors[0].aimNodesSet);
 q.entity=set.entity;q.runtime_identity=71;q.catalog_identity=73;q.precision_bits=53;
 q.now_ms=level.time;q.method=GSC_ACTOR_LOOK_AIM_AT_POS;memcpy(q.vector_bits,point,12);
 efRequest.receiver=q.entity;
 CHECK(G_Cod1ActorFaceTagWorld(&q.entity,"TAG_EYE",q.now_ms,eye,angles,Current57,NULL));
 CHECK(C1AAM14_Weights(point,eye,weights));
 ActorFaceTagReset();
 if(fault57==1)row->tick-=50;
 if(fault57==2)cod1LocoResources.leaf[17].body=NULL;
 if(fault57==3)deny57=1;
 if(fault57==4)cod1Actors[0].aimNodesCatalog++;
 if(fault57==5)cod1Actors[0].modelComposition.descriptorCount=0;
 actor=cod1Actors[0];prior=*row;SASave(&before57,0);expected57=before57;
 for(int i=0;i<3;i++)CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,expected57.nodes,C1GA_COUNT,leaves[i],weights[i],.1f,1,0));
 for(int i=0;i<3;i++)CHECK(Oracle(cod1GenericDefinitions,expected57.nodes,C1GA_COUNT,leaves[i+3],weights[i],.1f,1));
 CHECK(memcmp(before57.nodes,expected57.nodes,sizeof(before57.nodes)));
 memset(&reply,0xad,sizeof(reply));old=reply;
 efMatrixValid=0;saError[0]=0;
 ok=ActorLookInvoke(NULL,&q,&reply,saError,sizeof(saError),Current57,NULL);
 printf("native=%u fault=%d result=%d writes=%d error=%s\n",native,fault57,ok,writes,saError);fflush(stdout);
 CHECK(ok==(fault57==0));
 CHECK(writes==(fault57==0||fault57==3?3:fault57==2?2:0));
 if(ok)CHECK(reply.kind==GSC_ACTOR_LOOK_RESULT_FLOAT&&reply.vector_bits[0]==0x3dcccccdu);
 else CHECK(!memcmp(&reply,&old,sizeof(old))&&!memcmp(row,&prior,sizeof(prior)));
 CHECK(!memcmp(&actor,cod1Actors,sizeof(actor)));
 CHECK(row->tick==prior.tick&&row->revision==prior.revision+ok);
 SAMatch(ok?&expected57:&before57,0);
 CHECK(!cod1GenericOperation.busy&&!cod1ActorLookOperation.busy&&!cod1FaceTagBusy&&!efFile);
}
int main(void){
 SourceAssets();
 for(unsigned native=0;native<=1;native++)for(int k=0;k<=5;k++)Case57(native,k);
 puts("A57 PASS");return 0;
}
