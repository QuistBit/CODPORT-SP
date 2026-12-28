/* Actual VM/Session, authored entity leaves. Not a real GAME/item bootstrap. */
#include "gsc_fixture.h"
#include "gsc_session.h"
static int ItemValidate(void *,const GscEntityRef *);
static int ItemSpawn(void *,const char *,const float[3],GscEntityRef *,char *,size_t);
static int ItemFlagSpawn(void *,const char *,const float[3],int32_t,GscEntityRef *,char *,size_t);
#define main namespace_unused_main
#include "gsc_declaration_namespace_test.c"
#undef main
static int itemFault,itemCalls,itemPlain,itemReads,itemWrites,itemCount,itemLive,itemNested;
static GscEntityRef itemRef={1,8,7};
static GscEntityFieldHost *itemSelecting;
static int ItemCertificate(uint64_t receipt){
 int ok=certificate(receipt);
 if(itemSelecting&&itemFault==20)itemSelecting->write=NULL;
 return ok;
}
static int ItemValidate(void*u,const GscEntityRef*r){
 return validate(u,r)||(itemLive&&r&&!memcmp(r,&itemRef,sizeof(*r)));
}
static int ItemSpawn(void*u,const char*n,const float p[3],GscEntityRef*out,char*e,size_t cap){
 (void)u;(void)n;(void)p;(void)out;(void)e;(void)cap;itemPlain++;return 0;
}
static int ItemFlagSpawn(void*u,const char*n,const float p[3],int32_t flags,GscEntityRef*out,char*e,size_t cap){
 Trial*t=u;char why[256];(void)e;(void)cap;itemCalls++;
 check(t==active&&!strcmp(n,itemFault==1?"item_ammo_stielhandgranate_closed":"item_ammo_stielhandgranate_open"),"copied item classname");
 check(p[0]==1&&p[1]==2&&p[2]==3&&flags==((itemFault==1||itemFault==2)?0:1),"vector/exact flags");
 itemLive=1;*out=itemRef;
 if(itemFault==8)t->live=0;
 if(itemFault==9)return 2;
 if(itemFault==10)((char*)n)[0]='X';
 if(itemFault==11)((float*)p)[0]=99;
 if(itemFault==12)itemRef.generation++;
 if(itemFault==13)itemNested=gsc_session_start(t->session,t->id,0,why,sizeof(why));
 return 1;
}
static int ItemClassify(void*u,const GscEntityRef*r,const char*n,char*e,size_t cap){
 (void)e;(void)cap;return strcmp(n,"count")?0:ItemValidate(u,r)?1:-1;
}
static int ItemRead(void*u,const GscEntityRef*r,const char*n,GscStringCastValue*out,char*e,size_t cap){
 Trial*t=u;(void)e;(void)cap;check(!strcmp(n,"count")&&ItemValidate(u,r),"owned count read");itemReads++;
 memset(out,0,sizeof(*out));out->type=5;out->integer=itemCount;
 if(itemFault==21)t->live=0;
 if(itemFault==24)((GscEntityRef*)r)->generation++;
 return 1;
}
static int ItemWrite(void*u,const GscEntityRef*r,const char*n,const GscStringCastValue*v,char*e,size_t cap){
 Trial*t=u;char why[256];(void)e;(void)cap;check(!strcmp(n,"count")&&ItemValidate(u,r),"owned count write");itemWrites++;
 check(v->type==5||v->type==4,"real typed field value");itemCount=v->type==5?v->integer:(int)v->number;
 if(itemFault==22)itemNested=gsc_session_unload(t->session,t->id,why,sizeof(why));
 if(itemFault==23)((GscStringCastValue*)v)->type=0;
 return 1;
}
static void ItemCase(int stack,int k){
 Trial t;GscEntityFieldHost fields={0};GscSessionActorProgramPlan plan;char body[512];int ok=0,selected=0,expect=1;
 init(&t,"item_calls",stack?"stack":"control","items");itemFault=0;itemSelecting=NULL;
 itemCalls=itemPlain=itemReads=itemWrites=0;itemCount=2;itemLive=0;itemRef.generation=7;itemNested=-1;
 check(execution(&t),"actual selected entity execution");t.input.map_certificate.current=ItemCertificate;
 if(k!=6)check(select_new(&t,&t.input,t.error,sizeof(t.error)),"independent declaration owner");
 fields.user=&t;fields.classify=ItemClassify;fields.read=ItemRead;fields.write=ItemWrite;
 if(k==17){plan=actor_plan(&t);check(gsc_session_select_actor_program(t.session,&plan,t.error,sizeof(t.error)),"Actor plan before independent items");}
 if(k==15){GscEntityFieldHost bad=fields;bad.write=NULL;check(!gsc_session_select_declaration_items(t.session,&bad,t.error,sizeof(t.error)),"incomplete fields refused without selection");}
 if(k==20){itemSelecting=&fields;itemFault=20;check(!gsc_session_select_declaration_items(t.session,&fields,t.error,sizeof(t.error)),"certificate mutation refuses provider publication");fields.write=ItemWrite;itemSelecting=NULL;itemFault=0;}
 selected=gsc_session_select_declaration_items(t.session,&fields,t.error,sizeof(t.error));
 check(selected==(k!=6),"declaration-only item selector admission");
 if(k==16)check(!gsc_session_select_declaration_items(t.session,&fields,t.error,sizeof(t.error)),"duplicate preserves copied provider");
 if(k==18){plan=actor_plan(&t);check(gsc_session_select_actor_program(t.session,&plan,t.error,sizeof(t.error)),"items before independent Actor plan");}
 if(k==19)check(!gsc_session_select_r216_items(t.session,&fields,t.error,sizeof(t.error))&&!gsc_session_select_r222_carbine_items(t.session,t.error,sizeof(t.error)),"legacy selectors cannot overwrite independent items");
 if(k==17||k==18){ok=1;goto done;}
 itemFault=k;
 strcpy(body,"main(){e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3),1);e.count=3;report(e.count);}");
 if(k==1)strcpy(body,"main(){e=spawn(\"item_ammo_stielhandgranate_closed\",(1,2,3),0);e.count=3;report(e.count);}");
 if(k==2)strcpy(body,"main(){e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3));e.count=3;report(e.count);}");
 if(k==3)strcpy(body,"main(){e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3),-1);}");
 if(k==4)strcpy(body,"main(){e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3),2);}");
 if(k==5)strcpy(body,"main(){e=spawn(\"__unqualified_item__\",(1,2,3),1);}");
 if(k==6)strcpy(body,"main(){report(3);}");
 if(k==14||k==27)strcpy(body,"main(){e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3),1);e.count=3;wait 0.05;report(e.count);}");
 if(k==25)strcpy(body,"main(){e=spawn(\"item_ammo_stielhandgranate_open\",(1,2,3),1);e.custom=3;report(e.custom);}");
 source(&t,body);
 if(k==7)t.live=0;
 if(prepare(&t,stack)){
  t.phase=3;ok=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));
  if((k==14||k==27)&&ok){t.phase=4;if(k==27)t.live=0;ok=gsc_session_advance(t.session,t.id,50,t.error,sizeof(t.error));}
  if(k==26&&ok){uint64_t old=t.id;check(gsc_session_unload(t.session,t.id,t.error,sizeof(t.error)),"unload independent item profile");check(!gsc_session_advance(t.session,old,50,t.error,sizeof(t.error)),"old Session id refuses after unload");check(prepare(&t,stack),"reload same copied item profile");t.phase=3;ok=gsc_session_start(t.session,t.id,0,t.error,sizeof(t.error));}
 }
 expect=!(k>=3&&k<=5)&&k!=7&&!(k>=8&&k<=13)&&k!=21&&k!=22&&k!=23&&k!=24&&k!=27;
 check(ok==expect,"item completion/refusal matches selected ownership");
 check(t.outputs==(expect?(k==26?2:1):0),"no retired/invalid reply publication");
 if(expect){int i;for(i=0;i<t.outputs;i++)check(t.values[i]==UINT32_C(0x40400000),"item/native or ordinary field value3");}
 if(k==13||k==22)check(itemNested==0,"busy Session reentry refused");
 check(itemPlain==0,"new profile uses guarded flags0 transport for two-arg spawn");
 check(t.reads==t.releases,"authored source leases balanced");
done:
 printf("ITEM_CASE {\"backend\":\"%s\",\"case\":%d,\"selected\":%s,\"success\":%s,\"outputs\":%d,\"spawn_calls\":%d}\n",stack?"stack":"control",k,selected?"true":"false",ok?"true":"false",t.outputs,itemCalls);
 check(gsc_session_destroy(t.session,t.error,sizeof(t.error)),"selected item Session destroy");active=NULL;
}
static void ItemSelectorOrders(void){
 GscProgram*g;Trial t;GscEntityFieldHost fields={0};
 g=gsc_program_create_with_modules();check(g&&gsc_program_select_r216_items(g)&&!gsc_program_select_declaration_items(g),"Program legacy item selection stays exclusive");gsc_program_free(g);
 g=gsc_program_create_with_modules();check(g&&gsc_program_select_r222_carbine_items(g)&&!gsc_program_select_declaration_items(g),"Program carbine-first selection stays exclusive");gsc_program_free(g);
 g=gsc_program_create_with_modules();check(g&&gsc_program_select_declaration_items(g)&&!gsc_program_select_r216_items(g)&&!gsc_program_select_r222_carbine_items(g),"Program independent-first cannot be overwritten");gsc_program_free(g);
 init(&t,"legacy_before_items","control","items");itemFault=0;itemSelecting=NULL;
 check(execution(&t)&&select_new(&t,&t.input,t.error,sizeof(t.error)),"legacy compatibility metadata/execution");
 fields.user=&t;fields.classify=ItemClassify;fields.read=ItemRead;fields.write=ItemWrite;
 check(gsc_session_select_r216_items(t.session,&fields,t.error,sizeof(t.error))&&!gsc_session_select_declaration_items(t.session,&fields,t.error,sizeof(t.error)),"legacy Session first preserves item provider");
 source(&t,"main(){report(3);}");check(run(&t,0)&&t.outputs==1&&t.values[0]==UINT32_C(0x40400000),"legacy profile still prepares and runs after refused selector");
 check(gsc_session_destroy(t.session,t.error,sizeof(t.error)),"legacy compatibility Session destroyed");active=NULL;
}
int main(void){int stack,k;ItemSelectorOrders();for(stack=0;stack<2;stack++)for(k=0;k<28;k++)ItemCase(stack,k);puts("ITEM_RESULT cases=56 passed genuine_GAME=0");return 0;}
