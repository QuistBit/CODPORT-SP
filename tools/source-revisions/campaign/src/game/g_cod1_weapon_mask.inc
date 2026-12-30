/* Sole owner g_spawn.c. Initial authored weapon mask binding only.
 * Original A0C0 fills dynamic rows from WeaponDef; 4151F exact classname
 * lookup selects1C5A0. Native item row = CW definition index+1, NOT WPslot.
 * This receipt grants no weapon, registration completion or item geometry. */
#include "bg_cod1_inventory.h"
#include "bg_cod1_weapon_image.h"
typedef struct {unsigned revision;int count;const cwDef_t*owner;c1CWImage_t bytes;} C1WeaponDefinition;
typedef struct {unsigned revision;int cwIndex,nativeItemIndex;} C1WeaponMaskBinding;
static C1WeaponDefinition cod1WeaponMaskDefinitions[CW_MAX_DEFS];
static C1WeaponMaskBinding cod1WeaponMaskBindings[MAX_GENTITIES];
static int Cod1WeaponRegistrySnapshot(unsigned revision,int count){
 int i,j;const cwDef_t*d;uintptr_t begin,end,p;C1WeaponDefinition*c;
 for(i=0;i<count;i++){
  d=CW_Get(i);if(!d||!memchr(d->name,0,sizeof(d->name)))return 0;
  begin=(uintptr_t)d->text;end=begin+sizeof(d->text);
  for(j=0;j<CW_FIELD_COUNT;j++)if(d->value[j]){
   p=(uintptr_t)d->value[j];if(p<begin||p>=end||!memchr(d->value[j],0,(size_t)(end-p)))return 0;
  }
  c=cod1WeaponMaskDefinitions+i;
  if(c->revision==revision&&(c->owner!=d||c->count!=count||!C1CWI_Equal(&c->bytes,d)))return 0;
 }
 if(CW_RegistryRevision()!=revision||CW_Count()!=count)return 0;
 for(i=0;i<count;i++){c=cod1WeaponMaskDefinitions+i;d=CW_Get(i);c->owner=d;C1CWI_Capture(&c->bytes,d);c->count=count;c->revision=revision;}
 return 1;
}
static int Cod1WeaponMaskBindingCurrent(unsigned slot,int count){
 const C1WeaponMaskBinding*b=cod1WeaponMaskBindings+slot;
 if(!b->revision||CW_RegistryRevision()!=b->revision||b->cwIndex<0||b->cwIndex>=CW_MAX_DEFS||b->nativeItemIndex!=b->cwIndex+1)return 0;
 return count>=1&&count<=CW_MAX_DEFS&&b->cwIndex<count;
}
static int Cod1WeaponMaskCurrent(unsigned slot){
 const C1WeaponMaskBinding*b=cod1WeaponMaskBindings+slot;const C1WeaponDefinition*c;const cwDef_t*d;int i,count=CW_Count();
 if(!Cod1WeaponMaskBindingCurrent(slot,count))return 0;
 /* Earlier dynamic radiantName rows affect original first-match dispatch. */
 for(i=0;i<count;i++){c=cod1WeaponMaskDefinitions+i;d=CW_Get(i);
  if(c->revision!=b->revision||c->count!=count||!d||d!=c->owner||!C1CWI_Equal(&c->bytes,d))return 0;
 }
 return CW_RegistryRevision()==b->revision;
}
#if defined(COD1_MODEL_READ_API)
#define C1WM_NAVIGATION_READ 1
/* A nonzero value is produced only by a successful complete scan inside
 * this visit loop. Neither count nor revision alone proves byte equality.
 * The caller breaks the run before any untrusted import or other class. */
static int Cod1WeaponMaskInRun(unsigned slot,uint64_t*checked){
 int count=CW_Count();
 uint64_t stamp=((uint64_t)CW_RegistryRevision()<<32)|(uint32_t)count;
 if(stamp&&*checked==stamp){
  if(!Cod1WeaponMaskBindingCurrent(slot,count))return 0;
  /* Adjacent complete image already checked. */
  return 1;
 }
 if(!Cod1WeaponMaskCurrent(slot))return 0;
 *checked=stamp;
 return 1;
}
#endif
static int Cod1WeaponMaskCapture(const GscEntityRef*ref,const gentity_t*e,const gitem_t*item){
 const cwDef_t*d;unsigned revision=CW_RegistryRevision();
 int index,i,count=CW_Count(),radiant,model;char path[MAX_QPATH];const char*world;
 if(!e->classname||!revision||count<1||count>CW_MAX_DEFS||item->giType!=IT_WEAPON)return 0;
 if(!Cod1WeaponRegistrySnapshot(revision,count))return 0;
 /* Aliases retain the original BSP class. A port inventory slot resolves
  * the definition root independently of its position in the file list. */
 index=CW_WeaponRoot(item->giTag);
 if(index<0||index>=count)return 0;
 d=CW_Get(index);if(!d||!d->name[0])return 0;
 radiant=CW_FieldIndex("radiantName");model=CW_FieldIndex("worldModel");
 if(radiant<0||model<0||!d->value[radiant]||strcmp(d->value[radiant],e->classname)||!d->value[model])return 0;
 for(i=0;i<index;i++)if(CW_Get(i)->value[radiant]&&!strcmp(CW_Get(i)->value[radiant],e->classname))return 0;
 world=d->value[model];
 if(!strncmp(world,"xmodel/",7)){if(strlen(world)>=sizeof(path))return 0;strcpy(path,world);}
 else{if(strlen(world)+7>=sizeof(path))return 0;strcpy(path,"xmodel/");strcat(path,world);}
 /* Engine XModel/VFS paths are case insensitive; BSP's exact namespace
  * spelling is still checked by the shared resource stage/current reads. */
 if(!e->model||Q_stricmp(path,e->model)||CW_RegistryRevision()!=revision)return 0;
 cod1WeaponMaskBindings[ref->slot].revision=revision;
 cod1WeaponMaskBindings[ref->slot].cwIndex=index;cod1WeaponMaskBindings[ref->slot].nativeItemIndex=index+1;
 return Cod1WeaponMaskCurrent(ref->slot);
}
