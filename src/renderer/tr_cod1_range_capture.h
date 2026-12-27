/* Private command for a named test frame. Finish the sprite batch and read
 * the completed back buffer before swap, even on SMP. Never read a desktop,
 * a compositor's front buffer or another window. All FS work stays on the
 * issuing thread, after the backend has relinquished the command. */
#ifndef TR_COD1_RANGE_CAPTURE_H
#define TR_COD1_RANGE_CAPTURE_H
#define RT_FRAME_COMMAND 0x52544331
typedef struct {
    int commandId;
    int width, height, copied;
    byte *rgba;
} rtFrameCommand_t;
void R_RangeCapture_f(void);
void R_RangeCancel(void);
const void *RB_RangeCapture(const void *data);
#endif
