#include "phase_retained.inc"
#include "pose_read_actual.inc"
#include "src/game/gsc_host/owner.inc"
#include "world.inc"
static int checks,deny;
static int Current56(void *unused){
 ++checks;
 return !(deny && writes==3);
}
static SASnapshot before56,expected56;
static void Case56(unsigned mode,int kind){
 GscActorAnimationRequest q;
 C1GARecord *row=cod1GenericActors,prior;
 cod1ActorRecord_t actor;
 C1FaceFrame frame;
 c1apr14State_t state={0};
 float f[3]={.7f,.1f,1},weights[3];
 int i,ok;
 ProneWorld(mode,kind==1);
 q=SARequest(0,282,.7f);q.method=GSC_ACTOR_ANIMATION_UPDATE_PRONE;
 q.animation[1]=SARequest(0,284,.7f).animation[0];memcpy(q.scalar_bits,f,12);
 CHECK(C1APR14_Nodes(&state,proneAssets,-45,45));
 state.start=950;state.duration=100;state.feetPitch=22.5f;
 ActorProneWrite(cod1Actors,&state,71,73,950);
 if(kind==2)row->notify->pending[282]=1;
 if(kind==4)q.animation[1].flags^=1;
 actor=cod1Actors[0];prior=*row;frame=cod1FaceFrames[0];
 SASave(&before56,0);expected56=before56;
 CHECK(C1APR14_Weights(&state,1,weights));
 for(i=0;i<2;++i)CHECK(C1AGT14_SetAnim(cod1GenericDefinitions,expected56.nodes,C1GA_COUNT,282+2*i,f[0],f[1],f[2],0));
 for(i=0;i<3;++i)CHECK(Oracle(cod1GenericDefinitions,expected56.nodes,C1GA_COUNT,proneAssets[i],weights[i],.05f,1));
 CHECK(memcmp(before56.nodes,expected56.nodes,sizeof(before56.nodes)));
 deny=kind==3;checks=writes=0;
 ok=ActorProneInvoke(&q,saError,sizeof(saError),Current56,NULL);
 printf("mode=%u test=%d return=%d writes=%d checks=%d error=%s\n",mode,kind,ok,writes,checks,saError);fflush(stdout);
 CHECK(ok==(kind==0)&&writes==((kind==0||kind==3)?3:0));
 CHECK(!cod1GenericOperation.busy&&!cod1ActorLookOperation.busy);
 CHECK(!memcmp(&frame,cod1FaceFrames,sizeof(frame)));
 CHECK(row->tick==prior.tick&&row->revision==prior.revision+ok);
 if(ok)ActorProneWrite(&actor,&state,71,73,1000);
 else CHECK(!memcmp(&prior,row,sizeof(prior)));
 CHECK(!memcmp(&actor,cod1Actors,sizeof(actor)));
 SAMatch(ok?&expected56:&before56,0);
 ++cases;
}
int main(void){
 int i,j;ProneAssets();
 for(i=1;i<=2;++i)for(j=0;j<5;++j)Case56(i,j);
 CHECK(cases==10&&getchar()==EOF);
 puts("A56 PASS");return 0;
}
