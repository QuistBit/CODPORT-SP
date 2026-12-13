/* Only for resolved native v59 player profiles. Preserve non-stock owner
 * bits. Legacy MASK_PLAYERSOLID and MASK_DEADSOLID are not this domain. */
#ifndef BG_COD1_STANCE_TRACE_H
#define BG_COD1_STANCE_TRACE_H
#define COD1_SUPPORT_MASK 0x00810011
#define COD1_PLAYER_MASK 0x0281c011
static int BG_Cod1HullMask(int playerMask) {
    return playerMask & ~0xc000;
}
#endif
