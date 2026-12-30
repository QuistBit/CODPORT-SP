#ifndef BG_COD1_SCRIPT_REVERB_H
#define BG_COD1_SCRIPT_REVERB_H
#include <stdint.h>
/* Private copy for one append-only CGAME import. The map effects epoch
 * accompanies the original room, sample wet level and transition time. */
typedef struct cod1ReverbRequest_s {
    uint64_t epoch;
    char room[128];
    float wet;
    int milliseconds;
} cod1ReverbRequest_t;
#endif
