/* CGAME 20535..2063A. CG_Argv shares one buffer. Consume each numeric
 * value before asking for the next argument and fetch the room last. */
#include "../game/bg_cod1_script_reverb.h"
extern void trap_Cod1SetReverb(const cod1ReverbRequest_t *request);

static int CG_Cod1ReverbDuration(float seconds) {
    float scale = 1000.f, stored;
    double bias = 1.0 / 1073741824.0;
    int milliseconds;
#if defined(_MSC_VER) && defined(_M_IX86)
    __asm {
        fld seconds
        fmul scale
        fstp stored
        fld stored
        fadd bias
        fistp milliseconds
    }
#else
    stored = seconds * scale;
    if (!isfinite(stored) || stored < 0 || stored >= 2147483648.f) return 0;
    milliseconds = (int)nearbyint((double)stored + bias);
#endif
    return milliseconds > 0 ? milliseconds : 0;
}

static void CG_Cod1ReverbCommand(void) {
    cod1ReverbRequest_t request = {0};
    uint64_t incarnation = cgCod1ScriptQuakeIncarnation;
    int sequence = cgs.serverCommandSequence;
    const char *text;
    float seconds;
    char *end;
    request.epoch = cgCod1ScriptQuakeEpoch;
    if (!cgs.cod1MapEntities || !request.epoch || !incarnation || trap_Argc() != 4) return;
    text = CG_Argv(2);
    request.wet = (float)strtod(text, &end);
    if (text == end || *end || !isfinite(request.wet)) return;
    text = CG_Argv(3);
    seconds = (float)strtod(text, &end);
    if (text == end || *end || !isfinite(seconds)) return;
    text = CG_Argv(1);
    if (strlen(text) >= sizeof(request.room)) return;
    memcpy(request.room, text, strlen(text) + 1);
    request.milliseconds = CG_Cod1ReverbDuration(seconds);
    if (cgs.cod1MapEntities && sequence == cgs.serverCommandSequence &&
        incarnation == cgCod1ScriptQuakeIncarnation && request.epoch == cgCod1ScriptQuakeEpoch)
        trap_Cod1SetReverb(&request);
}
