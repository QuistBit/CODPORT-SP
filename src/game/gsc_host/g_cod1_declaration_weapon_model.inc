#include "../cod1_gsc/gsc_declaration_namespace.h"
/* Reuse the already loaded ordered CW registry and existing GAME query. */
static int GscTestSelectDeclarationWeaponModels(const GscDeclarationSelectionSeal*seal,char*error,size_t cap){
 GscMapExecutionCertificate map;char none[128];unsigned revision;int count;
 if(!GscDeclarationSelectionCurrent(seal))return 0;
 revision=CW_RegistryRevision();count=CW_Count();if(!revision||count<=0||count>CW_MAX_DEFS){GscTestError(error,cap,"weapon definitions are not loaded");return 0;}
 map.receipt=seal->epoch;map.current=GscCampaignProgramCurrent;
 if(!G_Cod1QueryWeaponModel("none",none,error,cap)){
  if(!GscDeclarationSelectionCurrent(seal)||!G_Cod1SelectCWWeaponModelsForProgram(&map,error,cap)||
     !GscDeclarationSelectionCurrent(seal)||!G_Cod1QueryWeaponModel("none",none,error,cap))return 0;
 }
 if(none[0]||revision!=CW_RegistryRevision()||count!=CW_Count()||!GscDeclarationSelectionCurrent(seal))return 0;
 if(!gsc_session_select_declaration_weapon_model(seal->session,G_Cod1WeaponModelHost(),error,cap)||!GscDeclarationSelectionCurrent(seal))return 0;
 if(error&&cap)error[0]=0;return 1;
}
