/* Private ENGINE context for a synchronous server GAME execution. An open
 * logical frame alone cannot authorize physical DObj pose preparation. */
#ifndef SV_COD1_DOBJ_FRAME_WORK_H
#define SV_COD1_DOBJ_FRAME_WORK_H

#include <stdint.h>

typedef struct {
    uint64_t generation;
    int serverId, gameTime, command;
} svCod1DObjFrameWork_t;

/* A zero generation is inactive. The context grants no entity ownership. */
svCod1DObjFrameWork_t SV_Cod1DObjFrameWorkCurrent(void);

#endif
