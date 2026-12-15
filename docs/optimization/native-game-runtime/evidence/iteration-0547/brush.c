#include "g_trigger.c"
#include <assert.h>
void birth(gentity_t *e){SP_trigger_damage(e);}
void revoke_record(unsigned slot){cod1DamageTriggerOwned[slot]=0;}
int admitted(const GscEntityRef*r){return Cod1DamageTriggerSame(r);}
