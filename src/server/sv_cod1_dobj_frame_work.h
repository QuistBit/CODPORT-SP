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

/* Physical collision alone also accepts the lifetime of an input command
 * reading the completed server pose. It may never transfer entity trees. */
svCod1DObjFrameWork_t SV_Cod1DObjPoseWorkCurrent(void);

#endif
