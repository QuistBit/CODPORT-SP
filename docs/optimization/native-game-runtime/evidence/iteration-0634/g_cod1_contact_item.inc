/* Internal structural proof for the NPC area, after immediate creation.
 * No acquisition, model sampling, trajectory write or external callback.
 * An attached item may still be stationary until its first parent visit. */
#include "../g_cod1_contact_world.h"
int G_Cod1ContactItemRead(const GscEntityRef*input,C1CWItem*out){
 C1CWItem v;
 const Cod1LiveItem*row;
 const C1EntityLink*link;
 const GscEntityRef*parent;
 const gitem_t*def;
 GscEntityRef ref;
 unsigned cursor,depth,found;
 if(!input||!out||cod1EntityLinkBusy||cod1LiveItemGuard.active||
    !LiveItemBuffers(input,sizeof(*input),out,sizeof(*out),NULL,0)||
    EntityLinkPrivate(out,sizeof(*out)))return 0;
 ref=*input;
 if(ref.slot<MAX_CLIENTS||ref.slot>=ENTITYNUM_MAX_NORMAL||!EntityLinkOwner(&ref)||
    !ScriptItemBody(&ref))return 0;
 row=cod1LiveItems.rows+ref.slot;
 if(!cod1LiveItems.serial||row->immediate!=1||row->descriptor.type!=1||!row->descriptor.dynamic||
    row->cap!=row->descriptor.index||row->cap!=row->descriptor.weapon_index+1||
    row->wp<=0||row->wp>=WP_NUM_WEAPONS||CW_WeaponRoot(row->wp)!=row->descriptor.weapon_index||
    bg_numItems<=0||bg_numItems>MAX_ITEMS||row->itemIndex>=bg_numItems||
    row->modelSlot<=0||row->modelSlot>=MAX_MODELS||(row->flags!=0&&row->flags!=1))return 0;
 def=bg_itemlist+row->itemIndex;
 if((uintptr_t)def!=row->itemRow||!def->classname||def->giType!=IT_WEAPON||def->giTag!=row->wp)return 0;
 link=cod1EntityLinks+ref.slot;
 parent=&link->parent;
 if(link->brushIndex||(link->named!=0&&link->named!=1))return 0;
 memset(&v,0,sizeof(v));
 v.selection=cod1LiveItems.serial;v.serial=row->serial;v.registry=cod1LiveItems.registry.registryRevision;
 v.index=row->cap;v.weapon=row->wp;
 if(!parent->epoch){
    if(parent->slot||parent->generation||link->named||link->next||memcmp(link->local,v.local,sizeof(v.local)))return 0;
 }else{
    if(parent->slot>=MAX_GENTITIES||parent->slot==ref.slot||parent->epoch!=ref.epoch||
       !G_Cod1EntitySameAllocation(parent)||!EntityLinkSame(parent,cod1EntityLinkParents+parent->slot)||
       !C1EL_Finite(link->local,12))return 0;
    v.parent=*parent;v.first=cod1EntityLinkHeads[parent->slot];v.next=link->next;
    memcpy(v.local,link->local,sizeof(v.local));
    for(cursor=v.first,found=depth=0;cursor;){
       const C1EntityLink*sibling;
       if(cursor>MAX_GENTITIES||++depth>MAX_GENTITIES)return 0;
       sibling=cod1EntityLinks+cursor-1;
       if(sibling->owner.slot!=cursor-1||!EntityLinkSame(parent,&sibling->parent)||
          !G_Cod1EntitySameAllocation(&sibling->owner))return 0;
       if(cursor==ref.slot+1)++found;
       cursor=sibling->next;
    }
    if(found!=1)return 0;
    if(link->named){
       const C1LinkTag*tag=cod1LinkTags+ref.slot;
       if(tag->index<0||!memchr(tag->name,0,sizeof(tag->name))||!EntityLinkModelCurrent(parent,tag))return 0;
       v.named=1;v.tag=tag->index;v.model=tag->model.key.lease;v.revision=tag->model.revision;
       memcpy(v.name,tag->name,sizeof(v.name));
    }
 }
 *out=v;
 return 1;
}
