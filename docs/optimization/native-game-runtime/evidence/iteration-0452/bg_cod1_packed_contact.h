/* Input is an original packed entity class, never an RTCW eType.
 * Reject missing provenance. Inline models retain their own path. */
#ifndef BG_COD1_PACKED_CONTACT_H
#define BG_COD1_PACKED_CONTACT_H
static int BG_Cod1PackedContact(const entityState_t *ent,unsigned mask,
        int (*resolveClass)(const entityState_t *)){
    int kind;
    unsigned contents;
    if(!ent || !resolveClass || ent->solid==SOLID_BMODEL)return -1;
    kind=resolveClass(ent);
    if(kind<0 || kind>255)return -1;
    switch(kind){
    case 1:contents=0x02000000u;break;
    case 11:contents=COD1_SPATIAL_ACTOR_CONTENTS;break;
    case 13:contents=0x04000000u;break;
    default:contents=1u;break;
    }
    return !!(mask&contents);
}
#endif
