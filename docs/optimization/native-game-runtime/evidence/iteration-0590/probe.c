/* Current GENERATION and parental transform. Script VM is outside this test. */
#include "gsc_host/g_cod1_entity_host.c"
#include <assert.h>
void beginEdge(GscEntityRef child,GscEntityRef parent,int mode){
 C1EntityLink *edge=cod1EntityLinks;C1LinkTag *tag=cod1LinkTags;
 ScriptModelThreadOwner *r=scriptModelThreads+parent.slot;
 cod1EntityEpoch=child.epoch;cod1EntityReady=cod1EntityActive=1;
 cod1EntityGeneration[0]=child.generation;cod1EntityGeneration[parent.slot]=parent.generation;
 memset(r,0,sizeof(*r));ScriptModelThreadBorn(&parent);
 assert(r->born&&ScriptTreeBeginLease(&parent,r));
 r->tree.revision=9;r->tree.topology=13;
 assert(G_Cod1ScriptTreeCurrent(&parent,&r->tree));
 memset(edge,0,sizeof(*edge));edge->owner=child;edge->parent=parent;
 edge->named=(mode!=21);edge->local[0]=edge->local[4]=edge->local[8]=1;
 tag->model=r->tree;tag->index=5;strcpy(tag->name,"tag_test");
 if(mode==11)cod1EntityGeneration[parent.slot]++;
 if(mode==12)tag->model.revision++;
}
void retireParent(void){cod1EntityGeneration[144]++;}
