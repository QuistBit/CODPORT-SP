#ifndef CL_COD1_SNAPSHOT_SLICE_H
#define CL_COD1_SNAPSHOT_SLICE_H

#include "../qcommon/cod1_snapshot_draw.h"

/* Included after client.h by clients of the negotiated snapshot draw. */
int CL_SnapshotDrawMode(void);
void SCR_UpdateFrameScreen(int drawMode);
void CL_RenderCGameFrame(stereoFrame_t stereo, int drawMode);
qboolean Com_DeferLocalDrawPace(void);
void Com_FinishDeferredDrawPace(void);

#endif
