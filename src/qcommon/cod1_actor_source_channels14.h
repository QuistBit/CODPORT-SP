#ifndef COD1_ACTOR_SOURCE_CHANNELS14_H
#define COD1_ACTOR_SOURCE_CHANNELS14_H
#include "cod1_actor_dobj_pose14.h"
#include "cod1_actor_sparse_tree14.h"
#include "cod1_actor_source_pose_profile14.h"

/* ENGINE 478FC0. Unlike tag lookup, map the last matching clip channel
 * to the first physical occurrence across the ordered part list. A clip
 * may animate bones absent from this particular DObj. The sentinel means
 * no contribution to any lane, never a request to sample bone 127. */
enum { C1ASC14_FULL=1,C1ASC14_PARTIAL=2 };
/* A model normally uses a small working set, even when the map links
 * thousands of clips. Remember one byte per id plus up to 256 full maps.
 * Reusing a slot needs no walk over the catalog. A decoy index left by
 * eviction cannot match the new occupant's nonzero tag. A caller copies the
 * selected map into its private bank before looking up another channel. */
#define C1ASC14_SLOTS 256u
typedef struct {
 unsigned short tag[C1ASC14_SLOTS];
 unsigned char index[C1ASP14_RESOURCES],next;
 unsigned char binding[C1ASC14_SLOTS],map[C1ASC14_SLOTS][128];
} c1asc14Cache_t;
static void C1ASC14_Reset(c1asc14Cache_t*c){
 memset(c->index,0,sizeof(c->index));memset(c->tag,0,sizeof(c->tag));c->next=0;
}
static int C1ASC14_Find(const c1asc14Cache_t*c,unsigned id,unsigned char out[128]){
 unsigned slot;
 if(id>=C1ASP14_RESOURCES)return 0;
 slot=c->index[id];
 if(c->tag[slot]!=id+1)return 0;
 memcpy(out,c->map[slot],128);
 return c->binding[slot];
}
static void C1ASC14_Remember(c1asc14Cache_t*c,unsigned id,int mode,const unsigned char map[128]){
 unsigned slot;
 if(id>=C1ASP14_RESOURCES||(mode!=C1ASC14_FULL&&mode!=C1ASC14_PARTIAL))return;
 slot=c->index[id];
 if(c->tag[slot]!=id+1){
  slot=c->next;c->next=(unsigned char)(slot+1);c->index[id]=(unsigned char)slot;
 }
 memcpy(c->map[slot],map,128);c->binding[slot]=(unsigned char)mode;c->tag[slot]=(unsigned short)(id+1);
}
/* Route only validated names to collision chains. Bone names often
 * share a long prefix. Test the complete name on every candidate,
 * retaining the original physical order even if all keys coincide. */
static unsigned C1ASC14_Key(const char *name,unsigned n){
 const unsigned char*p=(const unsigned char*)name;
 unsigned a=n>=2?p[n-2]:0,b=n?p[n-1]:0;
 return ((a*31u+b)*7u+p[n>>1]+n*19u)&(C1DT_NAME_SLOTS-1);
}
/* Scratch for a single immutable model walk, never a resource cache.
 * Start with owner=NULL. Do not retain this object across an import,
 * provider or publication. Every clip and each output range is checked
 * independently, and a fresh walk always validates the entire topology. */
typedef struct {
 const c1ad14Resource_t*owner;
 const c1dtTopology_t*top;
 int indexed;
 unsigned char head[C1DT_NAME_SLOTS],next[128],model[128];
} c1asc14Walk_t;
static int C1ASC14_MapVisit(const c1ad14Resource_t*r,const c1ab14Clip_t*c,unsigned char map[128],c1asc14Walk_t*walk){
 const c1dtTopology_t*top;
 unsigned char *head,*next,*owner;
 unsigned char staged[128],used[128]={0};
 unsigned i,j,k,offset=0,mode=C1ASC14_FULL;
 if(!r||!r->assembly||!r->assembly->count||r->assembly->count>8||!c||!map||
    c->magic!=C1AB14_MAGIC||!c->bones||c->bones>=128||
    C1AB14_Overlap(r,sizeof(*r),map,c->bones)||
    C1AB14_Overlap(r->assembly,sizeof(*r->assembly),map,c->bones)||
    C1AB14_Overlap(c,sizeof(*c),map,c->bones))return 0;
 top=&r->assembly->topology;
 if(!walk||C1AB14_Overlap(walk,sizeof(*walk),map,c->bones)||
    (walk->owner&&(walk->owner!=r||walk->top!=top)))return 0;
 head=walk->head;next=walk->next;owner=walk->model;
 if(top->modelCount!=r->assembly->count||!top->boneCount||top->boneCount>=128)return 0;
 for(i=0;i<top->modelCount;i++){
  const c1dtModel_t*m=top->models+i;
  if(m->resource!=r->assembly->part+i||(!walk->owner&&!C1DT_ResourceValid(m->resource))||
     m->firstBone!=offset||m->boneCount!=m->resource->skeleton.boneCount||
     m->boneCount>top->boneCount-offset||
     (r->raw[i]&&C1AB14_Overlap(r->raw[i],sizeof(*r->raw[i]),map,c->bones)))return 0;
  offset+=m->boneCount;
 }
 if(offset!=top->boneCount)return 0;
 if(!walk->owner){walk->owner=r;walk->top=top;walk->indexed=0;}
 /* The physical binding order differs from tag lookup. Prefer the
  * first bone in the first eligible model. The reverse channel walk
  * below retains the last matching clip channel. Keep the linear scan
  * for short clips and small models. No index survives this call. */
 const int indexed=c->bones>=16&&top->boneCount>=32;
 if(indexed&&!walk->indexed){
  /* Prepend in reverse physical order. A nonzero link is lane + 1 and
   * always points to a later lane. Compare names exactly on collisions. */
  memset(head,0,sizeof(walk->head));
  for(k=top->modelCount;k;k--){
   const c1dtModel_t*m=top->models+k-1;
   for(j=m->boneCount;j;j--){
    const char *name=m->resource->skeleton.boneName[j-1];
    unsigned lane=m->firstBone+j-1,at=C1ASC14_Key(name,(unsigned)strlen(name));
    next[lane]=head[at];owner[lane]=(unsigned char)(k-1);
    head[at]=(unsigned char)(lane+1);
   }
  }
  walk->indexed=1;
 }
 memset(staged,127,c->bones);
 for(i=c->bones;i>0;i--){
  const c1ab14Bone_t*t=c->bone+i-1;
  char lower[C1MR_NAME_MAX];
  if(C1AB14_Overlap(t->qi,t->nq*2,map,c->bones)||C1AB14_Overlap(t->q,t->nq*8,map,c->bones)||
     C1AB14_Overlap(t->ti,t->nt*2,map,c->bones)||C1AB14_Overlap(t->t,t->nt*12,map,c->bones))return 0;
  for(j=0;j<sizeof(t->name)&&j<sizeof(lower);j++){
   unsigned ch=(unsigned char)t->name[j];
   if(ch>=128)return 0;
   lower[j]=(char)(ch>='A'&&ch<='Z'?ch+32:ch);
   if(!ch)break;
  }
  if(!j||j==sizeof(t->name)||j==sizeof(lower))return 0;
  if(indexed){
   unsigned match;
   for(match=head[C1ASC14_Key(lower,j)];match;match=next[match-1]){
    const c1dtModel_t*m=top->models+owner[match-1];
    unsigned lane=match-1;
    if(!strcmp(m->resource->skeleton.boneName[lane-m->firstBone],lower)){
     if(!used[lane]){staged[i-1]=(unsigned char)lane;used[lane]=1;}
     break;
    }
   }
  }else for(k=0;k<top->modelCount;k++){
   const c1dtModel_t*m=top->models+k;
   for(j=0;j<m->boneCount;j++)if(!strcmp(m->resource->skeleton.boneName[j],lower)){
    unsigned index=m->firstBone+j;
    if(!used[index]){staged[i-1]=(unsigned char)index;used[index]=1;}
    break;
   }
   if(j<m->boneCount)break;
  }
  if(staged[i-1]==127)mode=C1ASC14_PARTIAL;
 }
 memcpy(map,staged,c->bones);
 return (int)mode;
}
static int C1ASC14_Map(const c1ad14Resource_t*r,const c1ab14Clip_t*c,unsigned char map[128]){
 c1asc14Walk_t local;
 local.owner=NULL;
 return C1ASC14_MapVisit(r,c,map,&local);
}
static int C1ASC14_Sample(const c1ast14Bank_t*b,const c1ast14Node_t*n,unsigned count,
 c1ab14Accumulator_t*out,unsigned capacity,int partial){
 unsigned char lanes[128]={0};
 unsigned i;
 if(!partial)return C1AST14_Sample(b,n,count,out,capacity);
 if(!b||!b->bones||b->bones>=128)return 0;
 for(i=0;i<b->bones;i++)lanes[i]=(unsigned char)(i+1);
 return C1AST14_SampleBonesMode(b,n,count,lanes,b->bones,out,capacity,1);
}
#endif
