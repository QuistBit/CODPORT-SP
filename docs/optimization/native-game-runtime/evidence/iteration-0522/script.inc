/* ENGINE 45F8F0 removes the class key while GAME can keep its physical
 * allocation. Reserve an independent script generation until the next birth.
 * Native DObj, world and link ownership always use the physical generation. */
static uint32_t EntityScriptGeneration(unsigned slot){
    return cod1ScriptReservation[slot]?cod1ScriptReservation[slot]:cod1EntityGeneration[slot];
}
int G_Cod1VehicleEntityHandoff(const GscEntityRef *owner){
    if(!cod1EntityReady||!G_Cod1EntitySameAllocation(owner)||owner->generation==UINT32_MAX||
       cod1ScriptReservation[owner->slot]||!G_Cod1VehicleHandoffCurrent(owner))return 0;
    cod1ScriptReservation[owner->slot]=owner->generation+1;
    return 1;
}
static int EntityValidate( void *user, const GscEntityRef *ref ) {
    GscEntityRef allocation;
    (void)user;
    if(!cod1EntityReady||!ref||ref->slot>=MAX_GENTITIES)return 0;
    if(!cod1ScriptReservation[ref->slot])return G_Cod1EntitySameAllocation(ref);
    if(ref->generation!=cod1ScriptReservation[ref->slot])return 0;
    allocation=*ref;allocation.generation=cod1EntityGeneration[ref->slot];
    return G_Cod1EntitySameAllocation(&allocation)&&G_Cod1VehicleBodyPublished(&allocation);
}
