/* Private diagnostic, one synchronous normal constructor. Owner test is separate. */
static struct {
 c1atl14Node_t nodes[C1GA_COUNT];
 C1GANotifyState notify;
 C1GANameEntry names[C1GA_COUNT];
 C1GARecord ref;
 int prepared,equalBeforeSet,registered,oldOK,seen;
 uint64_t serial;
} x92;
static void X92Copy(const C1GARecord*r){
 x92.ref=*r;x92.ref.nodes=x92.nodes;x92.ref.notify=&x92.notify;x92.ref.names=x92.names;
 memcpy(x92.nodes,r->nodes,sizeof(x92.nodes));
 memcpy(&x92.notify,r->notify,sizeof(x92.notify));
 memcpy(x92.names,r->names,r->notify->nameCount*sizeof(*r->names));
}
static int X92Same(const C1GARecord*r){
 return r->nodes!=x92.nodes && r->notify!=&x92.notify && r->names!=x92.names &&
  r->notify->nameCount<=C1GA_COUNT &&
  !memcmp(r->nodes,x92.nodes,sizeof(x92.nodes)) &&
  !memcmp(r->notify,&x92.notify,sizeof(x92.notify)) &&
  !memcmp(r->names,x92.names,r->notify->nameCount*sizeof(*r->names));
}
static void X92Begin(const C1GARecord*r){
 x92.seen=1;x92.oldOK=x92.equalBeforeSet=x92.registered=x92Inner=0;
 x92.prepared=ActorCurrentRootPrepared()!=NULL;
 x92.serial=r->notify->serial;X92Copy(r);
}
static int X92Old(C1GARecord*r,unsigned root){
 unsigned i;
 /*OLD_LOOP*/
 return 1;
}
static void X92BeforeSet(const C1GARecord*r,unsigned root){
 x92.oldOK=X92Old(&x92.ref,root);
 x92.equalBeforeSet=x92.oldOK&&X92Same(r);
}
static void X92AfterSet(const C1GARecord*r,const GscActorScriptedPrefixRequest*q){
 unsigned n=q->animation.ordinal;
 x92.registered=r->notify->flags[n].token==n+1 && x92.serial!=UINT64_MAX &&
   r->notify->serial==x92.serial+1 && r->notify->generation[n]==r->notify->serial &&
   !r->notify->pending[n]&&!r->notify->pendingTick[n]&&
   !strncmp(ActorGenericName(r,n),q->notify,sizeof(q->notify));
 X92Copy(r); /* distinct post-SET witness for the publication check */
}
