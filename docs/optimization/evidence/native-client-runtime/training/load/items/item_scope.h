/* Private CGAME startup observer, generated only into a diagnostic source overlay. */
#ifndef CG_ITEM_SCOPE_H
#define CG_ITEM_SCOPE_H
enum {
    I8_SCREEN, I8_ITEM, I8_DRAW, I8_VIEW, I8_ALIASES, I8_VARIANTS, I8_GRENADE,
    I8_MODEL_VIEW, I8_MODEL_WORLD, I8_MODEL_OTHER, I8_SHADER, I8_SOUND, I8_OPEN,
    I8_READ, I8_COUNT
};
void I8_Enter(int code);
void I8_Leave(int code, int failed, int requestedBytes);
int I8_ModelCode(const char *name);
#endif
