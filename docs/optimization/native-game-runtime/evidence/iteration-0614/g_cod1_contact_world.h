#ifndef G_COD1_CONTACT_WORLD_H
#define G_COD1_CONTACT_WORLD_H
/* Private to GAME. The synchronous query grants only a completed empty
 * pair. A match needs the full touch path before this tail may publish. */
int G_Cod1MapEmptyContacts(const cod1ActorLease_t*,unsigned,int(*)(void*),void*);
#endif
