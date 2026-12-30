#include "../bg_cod1_path_follow.h"
/* The travel cursor stops on Begin. Points are stored in reverse
 * order. 69C80 reads the physical node of the preceding point, not
 * the projected point coordinates or the final script destination. */
static int ActorTraverseEdge(const cod1ActorRecord_t*a,const float origin[3],
 cod1NegotiationPair_t*out){
 const unsigned char*p=(const unsigned char*)a->defaults.pathWords;
 const int lower=C1PFShort(p,0x386);
 if(a->pathPlanning||!a->goal.assignment||!a->pathGraphReceipt||
    a->pathGraphReceipt!=a->goalGraphReceipt||lower<=0||!C1PFData(p,origin))return 0;
 return G_Cod1NodeGraphNegotiationPath(a->pathGraphReceipt,
    C1PFWord(p,28*lower+24),C1PFWord(p,28*(lower-1)+24),out);
}
/* Original GAME 68BD0 and 69C80. */
static int ActorTraverseMethod(C1ALCall*c,const GscActorLookRequest*q,GscActorLookReply*out,char*error,size_t cap){
 GscActorLookRequest canonical;cod1ActorRecord_t*a;cod1ActorLocalDefaults_t prior;
 float origin[3];uint32_t mode;int16_t count,cursor;unsigned i;
 cod1NegotiationPair_t edge;
 uint64_t assignment;
 memset(&canonical,0,sizeof(canonical));canonical.entity=q->entity;canonical.method=q->method;
 canonical.runtime_identity=q->runtime_identity;canonical.catalog_identity=q->catalog_identity;
 canonical.now_ms=q->now_ms;canonical.precision_bits=53;
 if(q->method==GSC_ACTOR_TRAVERSE_MODE){
  const char*end=memchr(q->tag,0,sizeof(q->tag));if(!end)return 0;
  memcpy(canonical.tag,q->tag,(size_t)(end-q->tag));
 }
 if(memcmp(q,&canonical,sizeof(canonical))||!ActorLookFence(c))return 0;
 a=cod1Actors+c->lease.actorIndex;prior=a->defaults;memcpy(origin,a->nativeData.entity.origin,12);
 if(memcmp(origin,g_entities[c->entity.slot].r.currentOrigin,12))return 0;
 if(q->method==GSC_ACTOR_TRAVERSE_MODE){
  mode=!strcmp(q->tag,"gravity")?1:!strcmp(q->tag,"nogravity")?2:!strcmp(q->tag,"noclip")?3:0;
  if(!mode){EntityError(error,cap,"traverseMode must be 'gravity', 'nogravity', or 'noclip'");return 0;}
  if(!ActorLookFence(c)||memcmp(&prior,&a->defaults,sizeof(prior)))return 0;
  a->defaults.allocation.cell024c=mode;out->kind=GSC_ACTOR_LOOK_RESULT_VOID;
  if(g_debugMove.integer)G_Printf("[467 traverse mode] owner=%u tick=%d mode=%u\n",c->entity.slot,c->now,mode);
  return 1;
 }
 if(q->method!=GSC_ACTOR_NEGOTIATION_END)return 0;
 count=(int16_t)prior.pathWords[(0x6f4-0x374)/4];cursor=(int16_t)(prior.pathWords[(0x6f8-0x374)/4]>>16);
 assignment=a->goal.assignment;
 if(count>0&&cursor&&!ActorTraverseEdge(a,origin,&edge)){
  EntityError(error,cap,"getNegotiationEndPos: path does not own an active negotiation edge");return 0;
 }
 for(i=0;i<3;i++)if(!isfinite(origin[i]))return 0;
 if(!ActorLookFence(c)||memcmp(&prior,&a->defaults,sizeof(prior))||
    memcmp(origin,a->nativeData.entity.origin,12)||memcmp(origin,g_entities[c->entity.slot].r.currentOrigin,12))return 0;
 /* A cleared path can retain its previous lower cursor. It no longer
  * owns any points. Only positive count and cursor select the edge. */
 if(count>0&&cursor){
  if(a->pathPlanning||a->goal.assignment!=assignment||a->pathGraphReceipt!=edge.receipt||
     a->goalGraphReceipt!=edge.receipt||!G_Cod1NodeGraphNegotiationCurrent(&edge))return 0;
  memcpy(origin,edge.finish,12);
 }
 out->kind=GSC_ACTOR_LOOK_RESULT_VECTOR;memcpy(out->vector_bits,origin,12);return 1;
}
