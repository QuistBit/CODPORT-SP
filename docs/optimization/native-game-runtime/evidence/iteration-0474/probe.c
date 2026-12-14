#include "shared.inc"
void G_Printf(const char *fmt,...){(void)fmt;abort();}
static void post(const char *event,int expected){
 int w=-1;
 CHECK(gsc_session_notify_entity(gscTestSession,gscTestId,&ref,event,&w,error,sizeof(error)));
 CHECK(w==expected);
 CHECK(field("order")==0);
}
static void check_case(int cancel,int change,int sliced){
 int rc,parts=0,expected=change?(cancel?413:4123):4;
 int answers=change?(cancel?3:4):1;
 scenario=cancel+2*change+4*sliced;
 snprintf(source,sizeof(source),
  "main(){t=getent(\"trigger\",\"targetname\");level.order=0;"
  "thread one(t);thread two(t);thread four(t);thread died(t);t waittill(\"hold\");}"
  "one(t){t waittill(\"groundEntChanged\");level.order=level.order*10+1;}"
  "two(t){%st waittill(\"groundEntChanged\");level.order=level.order*10+2;}"
  "four(t){t waittill(\"noenemy\");level.order=level.order*10+4;}"
  "died(t){t waittill(\"groundEntChanged\");level.order=level.order*10+3;level.done=1;}",
  cancel?"t endon(\"noenemy\");":"");
 setup();phase();begin();
 CHECK(field("order")==0&&detail(vm,NULL,11)==0);
 if(change)post("groundEntChanged",3);
 CHECK(detail(vm,NULL,11)==(change?3:0));
 post("noenemy",1);
 CHECK(detail(vm,NULL,11)==answers);
 do{
  rc=gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,0,sliced?expire:NULL,error,sizeof(error));
  if(rc==2){
   ++parts;CHECK(parts<=answers);
   CHECK(detail(vm,NULL,11)==answers-parts);
   int prefix=expected;
   for(int n=parts;n<answers;n++)prefix/=10;
   CHECK(field("order")==prefix);
  }
 }while(rc==2);
 CHECK(rc==1&&parts==(sliced?answers:0));
 CHECK(field("order")==expected&&field("done")== (change?1:-1));
 CHECK(gsc_session_r237_frame_phase_slice(gscTestSession,gscTestId,gen,1,NULL,error,sizeof(error))==1);
 CHECK(field("order")==expected&&!detail(vm,NULL,11));
 printf("mode=%d cancel=%d change=%d sliced=%d parts=%d order=%d\n",backend,cancel,change,sliced,parts,field("order"));
 finish();
}
#include "g_cod1_actor_outer_transform.h"
static void words(void *out,int n){
 for(int i=0;i<n;++i){
  unsigned v;
  CHECK(scanf("%u",&v)==1);
  memcpy((char*)out+4*i,&v,4);
 }
}
static void check_outer(void){
 int n,links=0;
 C1ActorTransform trajectory,current;
 C1ActorOuterTransform out,expected;
 _Static_assert(sizeof(trajectory)==24&&sizeof(out)==20,"transform layout");
 words(&n,1);
 for(int i=0;i<n;i++){
  words(&trajectory,6);words(&current,6);words(&expected,5);
  CHECK(C1ActorOuterTransformPrepare(&trajectory,&current,&out));
  CHECK(!memcmp(&expected,&out,sizeof(out)));
  links+=out.link;
 }
 memset(current.angles+2,0xff,4);
 CHECK(!C1ActorOuterTransformPrepare(&trajectory,&current,&out));
 CHECK(!memcmp(&expected,&out,sizeof(out)));
 printf("outer=%d links=%d\n",n,links);
}
int main(void){
 setvbuf(stdout,NULL,_IONBF,0);
 check_outer();
 for(backend=0;backend<3;backend++)
  for(int sliced=0;sliced<=1;sliced++){
   check_case(0,1,sliced);check_case(1,1,sliced);check_case(0,0,sliced);
  }
 puts("PASS ground");
 return 0;
}
#include "footer.inc"
