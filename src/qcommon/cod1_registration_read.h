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

/* Independent V1 extension for an already registered SP drop. Only a
 * private VALIDATE request and a private read of a valid CS_MODELS slot
 * are covered. Both still read live state on every call. No GAME callbacks
 * or writes to other memory. This offer never covers Spawn, LinkEntity,
 * world setup, arbitrary callbacks or any other import. */
#define COD1_DROP_REGISTRATION_API 0x43445201
int G_Cod1AcceptDropRegistrationReads(int version,int bytes,int width);
int G_Cod1DropRegistrationReadsActive(void);
#endif
