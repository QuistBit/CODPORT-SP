/* Sentient enemy is a live entity reference. An empty field is undefined
 * in GSC. In particular slot zero can hold the player, and a missing
 * observation is not proof of an empty field. */
static int ActorScriptEnemyReference(const GscEntityRef*receiver,GscEntityRef*out,
 char*error,size_t size){
 const cod1SentientRecord_t*s;
 GscEntityRef target;
 if(!receiver||!out||!ActorArguments(receiver,sizeof(*receiver),out,sizeof(*out),error,size)||
    ActorOverlap(receiver,sizeof(*receiver),out,sizeof(*out))||
    ScriptSentientProtected(out,sizeof(*out))||ScriptSentientProtected(error,size)||
    cod1ActorEngineSceneBusyEpoch==receiver->epoch)return 0;
 s=ScriptSentientOwner(receiver);
 if(!s||!s->enemyKnown){
  EntityError(error,size,"enemy field lacks a current sentient observation");
  return 0;
 }
 target=s->enemy;
 if(target.epoch||target.slot||target.generation){
  if(target.epoch!=receiver->epoch||!target.generation||!ScriptSentientOwner(&target)){
   EntityError(error,size,"enemy field refers to a retired sentient");
   return 0;
  }
 }
 *out=target;
 return 1;
}
