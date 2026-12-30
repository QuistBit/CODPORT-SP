/* Actual map binding/native alias bank/constructor. Metadata subset comes
 * from immutable original weapon archive witnesses, not a loaded retail CW
 * or sound decoder. No Quake/vehicle scene or sound playback is selected. */
#define main unused_factory_main
#include "factory_frame_test.c"
#undef main
#include "native_alias_metadata.inc"
static void fresh(void){initialized();gscSoundRandom=37;check(!gscSoundEpoch&&!gscItemMapBinding.active,"fresh fixture has no sound namespace or map binding grant");}
static void bank_empty(void){size_t i;const unsigned char*p=(const unsigned char*)gscSoundIndices;for(i=0;i<sizeof(gscSoundIndices);i++)check(!p[i],"fresh bank has no fabricated aliases");}
static void adopted(void){check(GscItemMapBindingAdopt()&&gscItemMapBinding.active&&gscSoundEpoch==17&&gscTestItem.owner_kind==C1_ITEM_OWNER_MAP,"actual PREPARED adoption initializes independent native namespace");bank_empty();}
static char savedBank[sizeof(gscSoundIndices)];
static void refused(void){memcpy(savedBank,gscSoundIndices,sizeof(savedBank));check(!GscItemMapBindingAdopt()&&!gscItemMapBinding.active&&gscTestItem.owner_kind==C1_ITEM_OWNER_LEGACY&&!memcmp(savedBank,gscSoundIndices,sizeof(savedBank)),"refused adoption neither publishes map authority nor erases a foreign namespace");cases++;}
int main(void){unsigned i;uint64_t before;
 fresh();adopted();check(gscSoundRandom==1,"virgin map retains legacy new-epoch RNG initialization");before=gscSoundEpoch;check(!GscItemMapBindingAdopt()&&gscSoundEpoch==before,"duplicate adoption cannot reset live namespace");cases++;
 fresh();gscSoundEpoch=16;strcpy(gscSoundIndices[1],"retired_map_alias");adopted();check(gscSoundRandom==1,"new map resets shared sound RNG as legacy epoch entry did");cases++;
 fresh();gscSoundEpoch=17;strcpy(gscSoundIndices[1],"current_foreign_alias");refused();check(gscSoundEpoch==17,"current populated namespace retained");
 fresh();strcpy(gscSoundIndices[1],"unowned_foreign_alias");refused();check(!gscSoundEpoch,"unowned populated namespace retained");
 fresh();gscSoundEpoch=17;adopted();check(gscSoundRandom==37,"same-map empty bank does not rewind RNG or erase owner state");cases++;
 fresh();gscSoundEpoch=17;gscSoundIndices[200][127]=1;refused();check(gscSoundEpoch==17,"hidden nonzero tail is not silently discarded");
 fresh();gscSoundEpoch=17;gscVehicleFramesSelected=1;strcpy(gscSoundIndices[1],"legacy_vehicle_alias");check(GscItemMapBindingAdopt()&&gscSoundEpoch==17&&!strcmp(gscSoundIndices[1],"legacy_vehicle_alias"),"vehicle route retains existing namespace behavior, no independent takeover");cases++;
 fresh();ownerFault=114;check(!GscItemMapBindingAdopt()&&!gscItemMapBinding.active&&!gscSoundEpoch&&!strcmp(gscSoundIndices[200],"changed_sound"),"callback-created foreign namespace is retained and cannot be adopted");cases++;
 fresh();gscSoundEpoch=16;strcpy(gscSoundIndices[1],"retired_map_alias");ownerFault=5;refused();check(gscSoundEpoch==16,"failed ownership/time proof cannot reset even a stale bank");
 for(i=0;i<nativeWeaponAliasCount;i++){
  setup(0);check(gscSoundEpoch==17,"real map binding supplied bank without fake vehicle/script sound bootstrap");bank_empty();
  weapon.value[14]=nativeWeaponAliases[i].loop;weapon.value[15]=nativeWeaponAliases[i].stop;
  accepted();check(gscFactoryTurrets[0].record.loopSound==(nativeWeaponAliases[i].loop[0]?1:0)&&gscFactoryTurrets[0].record.stopSound==(nativeWeaponAliases[i].stop[0]?2:0)&&!strcmp(gscSoundIndices[1],nativeWeaponAliases[i].loop)&&!strcmp(gscSoundIndices[2],nativeWeaponAliases[i].stop)&&!gscSoundIndices[3][0],"actual constructor/SoundIndex records original alias metadata in shared native bank");
  request.precache_operation++;memset(&ticket,0,sizeof(ticket));check(prepare()&&finish(1)&&gscFactoryTurrets[1].record.loopSound==(nativeWeaponAliases[i].loop[0]?1:0)&&gscFactoryTurrets[1].record.stopSound==(nativeWeaponAliases[i].stop[0]?2:0)&&!gscSoundIndices[3][0],"second genuine constructor path reuses exact shared aliases, no duplicate bank");cases++;
 }
 printf("MAP_SOUND_RESULT cases=%d passed original_weapons=%u actual_constructor=1 genuine_GAME=0\n",cases,nativeWeaponAliasCount);return 0;
}
