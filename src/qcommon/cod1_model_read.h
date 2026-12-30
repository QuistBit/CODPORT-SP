/* Optional contract for the existing G_GET_CONFIGSTRING import.
 * Only for valid CS_MODELS indices, with private output large enough
 * to distinguish every representable path from a longer prefix.
 * Read the current registered value on EVERY call. No retained pointer,
 * GAME callbacks, or writes to callers' state except that output. */
#ifndef COD1_MODEL_READ_H
#define COD1_MODEL_READ_H
#define COD1_MODEL_READ_API 0x434d5201

int G_Cod1AcceptModelReads(int base, int count, int width);
int G_Cod1ModelReadsActive(void);
#endif
