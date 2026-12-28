/* Optional, per-DLL synchronous read contract. The offer covers ONLY
 * completed weapon registration. Reads of enable/mode/save/ambient integer
 * controls, the item marker, the model slot search, valid CS_MODELS entries
 * and QUERY/VALIDATE of precached models have no GAME callbacks or writes
 * outside their private results. Each read still samples live server state.
 * This says nothing about caller-supplied current() or other imports. */
#ifndef COD1_REGISTRATION_READ_H
#define COD1_REGISTRATION_READ_H
#include "cod1_item_protocol.h"
#define COD1_REGISTRATION_READ_API 0x43575201
int G_Cod1AcceptRegistrationReads(int marker, int version, int bytes);
int G_Cod1RegistrationReadsActive(void);
#endif
