/* Current GENERATION and parental transform. Script VM is outside this test. */
#include "gsc_host/g_cod1_entity_host.c"
#include <assert.h>
void beginEntities(GscEntityRef child,GscEntityRef parent){
 cod1EntityEpoch=child.epoch;cod1EntityReady=cod1EntityActive=1;
 cod1EntityGeneration[0]=child.generation;cod1EntityGeneration[parent.slot]=parent.generation;
 memset(cod1EntityLinks,0,sizeof(*cod1EntityLinks));cod1PlayerBinding[0]=0;
}
void beginEdge(GscEntityRef child,GscEntityRef parent){
 C1EntityLink *edge=cod1EntityLinks;C1LinkTag *tag=cod1LinkTags;
 ScriptModelThreadOwner *r=scriptModelThreads+parent.slot;
 assert(G_Cod1PlayerLinkReady(&child)&&EntityLinkOwner(&child));
 memset(r,0,sizeof(*r));ScriptModelThreadBorn(&parent);
 assert(r->born&&ScriptTreeBeginLease(&parent,r));
 r->tree.revision=9;r->tree.topology=13;
 assert(G_Cod1ScriptTreeCurrent(&parent,&r->tree));
 memset(edge,0,sizeof(*edge));edge->owner=child;edge->parent=parent;
 edge->named=1;edge->local[0]=edge->local[4]=edge->local[8]=1;
 tag->model=r->tree;tag->index=5;strcpy(tag->name,"tag_test");
 cod1EntityLinkParents[parent.slot]=parent;cod1PlayerBinding[0]=39;
 assert(G_Cod1EntityLinkPlayerBound(&child));
}
