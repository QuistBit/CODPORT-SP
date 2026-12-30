/* GAME-internal, one synchronous SP drop. Nothing crosses the engine ABI.
 * A single active Spawn owns both. No heap object spans a GAME import.
 * 2001B980/2001B880 resolve an existing weapon into a dropped item.
 * CAR and the admission checks are port-side validation of that operation. */
#ifndef G_COD1_DROP_REGISTRATION_H
#define G_COD1_DROP_REGISTRATION_H
#include "../g_cod1_weapon_registration.h"
#include "../../qcommon/cod1_registration_read.h"
typedef struct {
    const cod1AmmoRegistryReceipt_t *table;
    uint64_t epoch,key,serial;
    int selected,typed;
} cod1DropPublication_t;
const cod1DropPublication_t *G_Cod1PendingDropPublication(void);
int G_Cod1DropPublicationFence(const cod1DropPublication_t *publication);
int G_Cod1ReadDropWeaponRegistration(cod1WeaponRegistrationRow_t *row,char *error,size_t size);
/* Only the actual private drop workspace can enter the full legacy
 * projection without supplying public input/output receipt storage. */
int G_Cod1OwnsDropRegistration(const cod1AmmoRegistryReceipt_t *table,int selected,
                              int (*current)(void *));
int G_Cod1ReadLegacyDropRegistration(const cod1AmmoRegistryReceipt_t *table,int selected,
    cod1WeaponRegistrationRow_t *row,char *error,size_t size,int (*current)(void *));
#endif
