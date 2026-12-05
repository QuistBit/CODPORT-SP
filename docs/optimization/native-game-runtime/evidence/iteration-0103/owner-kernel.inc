/* Private owner of one actual R121 journal. Binding adds lifetime checks;
 * it does not manufacture registration/completion or remove profile admission.
 * Kind may change only once, PREPARED before any valid public Read receipt. */
enum { C1_ITEM_OWNER_LEGACY=0,C1_ITEM_OWNER_MAP=1 };
#if defined(COD1_GSC_R216_GAMEPLAY_WIP) && COD1_GSC_R216_GAMEPLAY_WIP
typedef struct {
 GscSession*session;uint64_t id,mapEpoch,journalEpoch,incarnation,serial;
 uint32_t moduleId,fingerprint,revision,metadata;int active;
} GscItemMapBinding;
static GscItemMapBinding gscItemMapBinding;
static uint64_t gscItemMapBindingSerial;
static int gscItemMapBindingBusy,gscItemMapBindingCancelled;
static int GscItemMapBindingMatches(const GscTestItemScene*l){
 const GscItemMapBinding*b=&gscItemMapBinding;
 return l&&l->owner_kind==C1_ITEM_OWNER_MAP&&l->owner_serial&&b->active&&l->owner_serial==b->serial&&
  l->session==b->session&&l->id==b->id&&l->map_epoch==b->mapEpoch&&
  l->epoch==b->journalEpoch&&l->incarnation==b->incarnation&&l->module_id==b->moduleId&&
  l->fingerprint==b->fingerprint&&l->registry_revision==b->revision;
}
static void GscItemMapBindingCancel(void){
 gscItemMapBinding.active=0;if(gscItemMapBindingBusy)gscItemMapBindingCancelled=1;
}
static int GscItemMapBindingCurrent(const GscTestItemScene*,int);
static int GscItemMapBindingAdopt(void);
#endif
static int GscItemRegistrationOwnerIdentity(const GscTestItemScene*l){
 if(!l||l->owner_kind!=gscTestItem.owner_kind||l->owner_serial!=gscTestItem.owner_serial)return 0;
 if(l->owner_kind==C1_ITEM_OWNER_LEGACY)return !l->owner_serial;
#if defined(COD1_GSC_R216_GAMEPLAY_WIP) && COD1_GSC_R216_GAMEPLAY_WIP
 if(l->owner_kind==C1_ITEM_OWNER_MAP)return GscItemMapBindingMatches(l);
#endif
 return 0;
}
