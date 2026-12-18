/* Script-only receipt. m->w is zeroed with the enclosing private mutation. */
static void A63Rows(unsigned *p,const C1GARecord *r,const C1ProneMutation *m){
 unsigned i,n;
 for(i=0;i<5;i++){
  n=i<3?m->state.nodes[i]:m->q.animation[i-3].ordinal;
  memcpy(p,&r->nodes[n].currentWeight,4);
  memcpy(p+1,&r->nodes[n].goalWeight,4);
  memcpy(p+2,&r->nodes[n].phase,4);
  p[3]=r->nodes[n].cycle;p+=4;
 }
}
static void A63Pair(unsigned *p,uint64_t x){p[0]=(unsigned)x;p[1]=(unsigned)(x>>32);}
static void A63Report(char *text,C1ProneMutation *v,const C1GARecord *old,const cod1ActorLease_t *lease,
                      int previousPose,int now){
 static unsigned seq;
 const C1GARecord *r=cod1GenericActors+lease->actorIndex;
 unsigned *p=v->w,i,j,h=2166136261u;
 if(!v->update||!v->weightsChanged||p[31]!=3||p[32]!=2)return;
 p[0]=++seq;p[1]=lease->entity.slot;p[2]=lease->entity.generation;
 A63Pair(p+3,lease->entity.epoch);A63Pair(p+5,lease->serial);
 p[9]=now;p[10]=level.previousTime;p[11]=old->tick;p[12]=r->tick;
 A63Pair(p+14,old->revision);A63Pair(p+16,r->revision);
 p[18]=previousPose;p[19]=cod1Actors[lease->actorIndex].nativeData.actor.proneTick;
 p[20]=v->q.animation[0].ordinal;p[21]=v->q.animation[1].ordinal;
 memcpy(p+22,v->state.nodes,12);memcpy(p+25,v->weights,12);memcpy(p+28,v->q.scalar_bits,12);
 p[33]=(!memcmp(&r->lease,lease,sizeof(*lease))&&r->runtime==v->q.runtime_identity&&
        r->catalog==v->q.catalog_identity&&r->notify->ownerIdentity==(((uint64_t)p[8]<<32)|p[7]));
 p[34]=lease->actorIndex;
 A63Rows(p+75,r,v);
 for(i=0;i<95;i++)h=(h^p[i])*16777619u;
 p[95]=h;
 memcpy(text,"[A63] ",6);text+=6;
 for(i=0;i<96;i++)for(j=8;j;j--)*text++="0123456789abcdef"[(p[i]>>(4*(j-1)))&15];
 *text++='\n';*text=0;
}
