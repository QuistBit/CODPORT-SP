#ifndef BG_COD1_ENTITY_LIMITS_H
#define BG_COD1_ENTITY_LIMITS_H

/* Single-player maps can have over a thousand active BSP entities before
 * the first script thread starts. Keep packet, script and effect identities
 * in the same domain, including the two reserved world/none numbers. */
#define COD1_ENTITY_BITS 11
#define COD1_ENTITY_SLOTS (1 << COD1_ENTITY_BITS)

#endif
