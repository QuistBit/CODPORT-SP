/* Internal structural proof for the NPC area.
 * No acquisition, model sampling, trajectory write or external callback.
 * An attached item may still be stationary until its first parent visit. */
#include "../g_cod1_contact_world.h"
/* The static type-2 initializer writes native 407C0108 and handler 7
 * (CIS_PrepareAmmoSpawnNativeState). Unlike an immediate weapon it has
 * no structural link. Reuse the complete live body and current registry,
 * including its binding to the actual interaction item. No pickup, link
 * publication or resource query can run in a movement snapshot. */
static int ContactStaticAmmo(const GscEntityRef*ref,const Cod1LiveItem*row,C1CWItem*out,int checked){
 static const C1EntityLink noEdge={0};
 static const GscEntityRef noParent={0};
 static const C1LinkTag noTag={0};
 const unsigned s=ref->slot;
 const gentity_t*e=g_entities+s;
 const cod1AmmoRegistryReceipt_t*r=&cod1LiveItems.registry;
 const cod1AmmoRegistryBinding_t*b;
 const cod1ModelResourceReference_t*m=&row->resource;
 const ScriptModelThreadOwner*old=scriptModelThreads+s;
 C1CWItem v;
 int i;
 if(row->immediate||row->ordinary||row->descriptor.dynamic||row->descriptor.type!=2||
    (row->descriptor.index!=65&&row->descriptor.index!=66)||
    !cod1LiveItems.serial||row->serial<=cod1LiveItems.serial||row->serial>cod1LiveItemSerial||
    !(checked?LiveItemBodyWithCurrentRegistry(ref):LiveItemBody(ref))||
    row->wp!=WP_GRENADE_LAUNCHER||row->count<1||
    (row->flags!=0&&row->flags!=1)||row->ground<0||row->ground>=MAX_GENTITIES||
    (row->flags&&row->ground)||e->cod1DroppedAmmo||e->tagParent||e->tagName||
    e->teamchain||e->teammaster||(e->flags&FL_TEAMSLAVE))return 0;
 if(memcmp(cod1EntityLinks+s,&noEdge,sizeof(noEdge))||cod1EntityLinkHeads[s]||
    memcmp(cod1EntityLinkParents+s,&noParent,sizeof(noParent))||
    memcmp(cod1LinkTags+s,&noTag,sizeof(noTag))||EntityLinkSame(ref,&old->owner)||
    old->tree.key.lease||old->loading||old->editing||old->releasing)return 0;
 b=r->bindings+(row->descriptor.index-65);
 if(b->itemIndex!=row->descriptor.index||b->weaponIndex!=row->cap||!b->clipOnly||
    row->cap<1||row->cap>r->weaponCount||r->weapons[row->cap].familyRoot!=CW_WeaponRoot(row->wp)||
    bg_numItems<=0||bg_numItems>MAX_ITEMS||row->itemIndex>=bg_numItems||
    row->modelSlot<=0||row->modelSlot>=MAX_MODELS||!m->slot||!m->scene||m->reserved||
    m->version!=COD1_MODEL_RESOURCE_REFERENCE_VERSION||m->bytes!=sizeof(*m)||
    m->operation!=COD1_MODEL_RESOURCE_VALIDATE||!memchr(m->name,0,sizeof(m->name))||
    strcmp(m->name,row->descriptor.models[0]))return 0;
 /* GscMapItemInteraction selects the first matching weapon row. */
 for(i=1;i<bg_numItems;++i)
    if(bg_itemlist[i].classname&&bg_itemlist[i].giType==IT_WEAPON&&bg_itemlist[i].giTag==row->wp)break;
 if(i!=row->itemIndex||(uintptr_t)(bg_itemlist+i)!=row->itemRow)return 0;
 memset(&v,0,sizeof(v));
 v.selection=cod1LiveItems.serial;v.serial=row->serial;v.registry=r->registryRevision;
 v.index=row->descriptor.index;v.weapon=row->wp;v.model=m->slot;v.revision=m->scene;
 *out=v;
 return 1;
}
static int ContactItemBody(GscEntityRef ref,C1CWItem*out,int checked){
 C1CWItem v;
 const Cod1LiveItem*row;
 const C1EntityLink*link;
 const GscEntityRef*parent;
 const gitem_t*def;
 unsigned cursor,depth,found;
 if(ref.slot<MAX_CLIENTS||ref.slot>=ENTITYNUM_MAX_NORMAL)return 0;
 row=cod1LiveItems.rows+ref.slot;
 if(!row->immediate)return ContactStaticAmmo(&ref,row,out,checked);
 /* An adjacent static item never vouches for an immediate weapon. */
 if(!EntityLinkOwner(&ref)||!ScriptItemBodyChecked(&ref,checked==2))return 0;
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
int G_Cod1ContactItemRead(const GscEntityRef*input,C1CWItem*out){
 if(!input||!out||cod1EntityLinkBusy||cod1LiveItemGuard.active||
    !LiveItemBuffers(input,sizeof(*input),out,sizeof(*out),NULL,0)||
    EntityLinkPrivate(out,sizeof(*out)))return 0;
 return ContactItemBody(*input,out,0);
}
/* Navigation owns both values. No caller buffer is borrowed. Keep the
 * active pool and every CW row check before the registry or model lookup,
 * even for a rejected reference. The pointer API retains all alias checks. */
int G_Cod1NavigationFirstItemClaim(const GscEntityRef*,uint64_t,uint64_t,uint64_t,int,int);
int G_Cod1NavigationAmmoClaim(const GscEntityRef*,uint64_t,uint64_t);
C1CWItem G_Cod1ContactItemValue(GscEntityRef ref){
 C1CWItem item;
 if(!cod1EntityLinkBusy&&!cod1LiveItemGuard.active&&AmmoInventoryPoolSafe()&&
    CAR_Output(&item,sizeof(item),CW_Count())){
  int checked=G_Cod1NavigationAmmoClaim(&ref,cod1LiveItems.serial,cod1LiveItems.registry.registryRevision);
  if(!checked&&ref.slot<MAX_GENTITIES){
   const Cod1LiveItem*r=cod1LiveItems.rows+ref.slot;
   if(G_Cod1NavigationFirstItemClaim(&ref,cod1LiveItems.serial,r->serial,
      cod1LiveItems.registry.registryRevision,r->descriptor.index,r->immediate))checked=2;
  }
  /* A different installation cannot redeem a preceding row's check,
   * even when the live item still has its original receipt. */
  if(checked&&(cod1LiveItems.registry.registryRevision!=CW_RegistryRevision()||
     cod1LiveItems.registry.weaponCount!=CW_Count()))checked=0;
  if(ContactItemBody(ref,&item,checked))return item;
 }
 memset(&item,0,sizeof(item));
 return item;
}
