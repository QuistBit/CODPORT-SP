/* Additional X87 case only. All owner fields in this mode are fixture values. */
int main(void){
 c1al14State_t look={0};C1FaceFrameCall*c=frames+1;C1GARecord*r=&c->stage,t;
 init();prepare(899,1);
 look.ready=look.active=1;look.yaw=10.f;
 look.nodes[0]=4;look.nodes[1]=2040;look.nodes[2]=2059;
 memcpy(r->lookCells,&look,sizeof look);
 nodes[2][4].currentWeight=.75f;nodes[2][2040].currentWeight=.25f;
 CHECK(!C1AGT14_Descendant(cod1GenericDefinitions,4,body));
 t=*r;t.nodes=nodes[2];t.names=names[2];t.notify=flags+2;
 CHECK(ActorGenericNameSet(&t,4,"outside",7));
 t.notify->flags[4].token=5;t.notify->generation[4]=++t.notify->serial;
 t.notify->ownerIdentity=7;r->revision=17;
 c->owner.epoch=cod1EntityEpoch;c->owner.slot=1;c->owner.generation=3;
 c->lease.entity=c->owner;r->lease=c->lease;ops[1].q.entity=c->owner;
 construct(1);
 CHECK(x92.seen&&x92.prepared&&x92Inner==1&&x92.oldOK&&x92.equalBeforeSet&&x92.registered);
 CHECK(r->notify->flags[4].token==5&&!strcmp(ActorGenericName(r,4),"outside"));
 CHECK(r->notify->generation[4]==flags[2].generation[4]&&X92Same(r));
 ++r->notify->generation[4];CHECK(!X92Same(r));--r->notify->generation[4];
 r->names[0].text[0]^=1;CHECK(!X92Same(r));r->names[0].text[0]^=1;
 CHECK(X92Same(r));
 checkLive(1);
 CHECK(!cod1NormalRecords[1]&&cod1GenericActors[1].revision==17);
 C1ASB14_Free(&cod1ScriptedResources.bank);
 puts("X92 fixture only: prepared=1 inner=1 preSET=1 outside=1 postSET=1 lostLease=1 commit=0");
 return 0;
}
